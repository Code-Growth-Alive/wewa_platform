from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal
from django_q.tasks import async_task
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import Ride, Delivery
from .serializers import RideSerializer, DeliverySerializer
from users.models import Customer, Driver
from notifications.tasks import send_ride_notifications, send_delivery_notifications
import logging

logger = logging.getLogger(__name__)


class RideViewSet(viewsets.ModelViewSet):
    serializer_class = RideSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Guard for drf-spectacular schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Ride.objects.none()
        user = self.request.user
        
        # Allow all authenticated users to see rides
        if user.role == 'CUSTOMER':
            return Ride.objects.filter(customer__user=user).select_related(
                'customer__user', 'driver__user', 'pickup_location', 'destination'
            )
        elif user.role == 'DRIVER':
            # Driver voit ses courses acceptées + courses disponibles
            return Ride.objects.filter(
                Q(driver__user=user) | Q(status='PENDING')
            ).select_related('customer__user', 'driver__user', 'pickup_location', 'destination')
        elif user.role == 'ADMIN' or user.is_superuser:
            return Ride.objects.all().select_related(
                'customer__user', 'driver__user', 'pickup_location', 'destination'
            )
        
        # For any other authenticated user, allow them to see their rides
        # This enables any user type to request rides
        try:
            customer = Customer.objects.get(user=user)
            return Ride.objects.filter(customer=customer).select_related(
                'customer__user', 'driver__user', 'pickup_location', 'destination'
            )
        except Customer.DoesNotExist:
            return Ride.objects.none()

    @extend_schema(
        tags=['Rides'],
        summary='Create a ride request',
        description='Any authenticated user can request a ride. Creates a customer profile automatically if needed.',
        request=RideSerializer,
        responses={201: RideSerializer, 400: OpenApiResponse(description='Customer already has an active ride')}
    )
    def create(self, request, *args, **kwargs):
        """Demander une course - Available to ALL authenticated users without restrictions"""
        # Any authenticated user can request a ride
        # Auto-create Customer profile if needed
        
        try:
            customer = Customer.objects.get(user=request.user)
        except Customer.DoesNotExist:
            # Automatically create customer profile for any user
            customer = Customer.objects.create(
                user=request.user,
                national_id=f"AUTO-{request.user.id}",
                phone_verified=True  # Auto-verify for ease of use
            )
            logger.info(f"Auto-created customer profile for user {request.user.id}")
        
        # Check if customer already has an active ride
        # Active statuses: PENDING, ACCEPTED, IN_PROGRESS
        active_ride = Ride.objects.filter(
            customer=customer,
            status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
        ).first()
        
        if active_ride:
            return Response({
                'error': 'Customer already has an active ride',
                'details': 'Complete or cancel your current ride before requesting a new one',
                'active_ride_id': active_ride.id,
                'active_ride_status': active_ride.status
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ride = serializer.save(customer=customer)
        
        radius_meters = request.query_params.get('radius', request.data.get('radius', 500))

        # Notify available drivers ASYNCHRONOUSLY
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'requested', radius_meters=radius_meters)
        
        logger.info(f"Ride {ride.id} created by user {request.user.id} (any role allowed)")
        
        return Response(
            RideSerializer(ride).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Rides'],
        summary='Accept a ride (Driver)',
        description='Driver accepts a pending ride request and becomes the assigned driver.',
        responses={200: OpenApiResponse(description='Ride accepted'), 400: OpenApiResponse(description='Ride not available or driver unavailable')}
    )
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Accepter une course (US-02 - Driver)"""
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Seuls les chauffeurs peuvent accepter une course"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        ride = self.get_object()
        
        if ride.status != 'PENDING':
            return Response(
                {"error": "Cette course n'est plus disponible"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        driver = Driver.objects.get(user=request.user)
        
        if not driver.is_available:
            return Response(
                {"error": "Vous n'êtes pas disponible"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.driver = driver
        ride.status = 'ACCEPTED'
        ride.accepted_time = timezone.now()
        ride.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'accepted')
        
        logger.info(f"Ride {ride.id} accepted by driver {driver.id}")
        
        return Response({
            "message": "Course acceptée",
            "ride": RideSerializer(ride).data
        })

    @extend_schema(
        tags=['Rides'],
        summary='Start a ride (Driver)',
        description='Driver starts an accepted ride, transitioning status to IN_PROGRESS.',
        responses={200: OpenApiResponse(description='Ride started')}
    )
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Démarrer une course (US-03 - Driver)"""
        ride = self.get_object()
        
        if ride.driver.user != request.user:
            return Response(
                {"error": "Cette course ne vous est pas assignée"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if ride.status != 'ACCEPTED':
            return Response(
                {"error": "Cette course doit être acceptée d'abord"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'IN_PROGRESS'
        ride.start_time = timezone.now()
        ride.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'started')
        
        return Response({
            "message": "Course démarrée",
            "ride": RideSerializer(ride).data
        })

    @extend_schema(
        tags=['Rides'],
        summary='Complete a ride (Driver)',
        description='Driver completes an in-progress ride. Calculates final price and creates payment record.',
        responses={200: OpenApiResponse(description='Ride completed with payment created')}
    )
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Terminer une course (US-04 - Driver)"""
        ride = self.get_object()
        
        if ride.driver.user != request.user:
            return Response(
                {"error": "Cette course ne vous est pas assignée"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if ride.status != 'IN_PROGRESS':
            return Response(
                {"error": "Cette course doit être en cours"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'COMPLETED'
        ride.end_time = timezone.now()
        
        # Recalculer le prix final avec le pricing engine en fonction de la durée réelle
        ride.final_price = ride.calculate_price()
        ride.save()
        
        # Créer le paiement automatiquement
        from payments.models import Payment
        payment = Payment.objects.create(
            ride=ride,
            amount=ride.final_price,
            method='PENDING',  # Le client choisira la méthode
            status='PENDING'
        )
        
        # Mettre à jour statistiques
        ride.driver.total_rides += 1
        ride.driver.save()
        
        ride.customer.total_rides += 1
        ride.customer.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'completed')
        
        logger.info(f"Ride {ride.id} completed")
        
        return Response({
            "message": "Course terminée",
            "ride": RideSerializer(ride).data,
            "payment_id": payment.id,
            "amount": str(payment.amount)
        })
    
    @extend_schema(
        tags=['Rides'],
        summary='List available rides (Driver)',
        description='Returns all pending rides available for drivers to accept. Only accessible to DRIVER role users.',
        responses={200: OpenApiResponse(description='List of available pending rides')}
    )
    @action(detail=False, methods=['get'])
    def available(self, request):
        """
        Liste des courses disponibles pour les chauffeurs.
        
        GET /api/rides/available/
        
        Retourne toutes les courses avec status='PENDING' (en attente).
        Accessible uniquement aux chauffeurs.
        """
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Seuls les chauffeurs peuvent voir les courses disponibles"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer toutes les courses en attente
        available_rides = Ride.objects.filter(
            status='PENDING'
        ).select_related(
            'customer__user', 'pickup_location', 'destination'
        ).order_by('-created_at')
        
        # Optionnel : Filtrer par proximité si le chauffeur a une position
        try:
            driver = Driver.objects.get(user=request.user)
            if driver.current_latitude and driver.current_longitude:
                # TODO: Implémenter filtre de proximité si nécessaire
                pass
        except Driver.DoesNotExist:
            pass
        
        serializer = RideSerializer(available_rides, many=True, context={'request': request})
        
        return Response({
            "count": available_rides.count(),
            "results": serializer.data
        })

    @extend_schema(
        tags=['Rides'],
        summary='Cancel a ride',
        description='Cancel a ride by its ID. Allowed for the customer, assigned driver, or admin.',
        responses={200: OpenApiResponse(description='Ride cancelled')}
    )
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Annuler une course"""
        ride = self.get_object()
        
        # Seul le client ou le chauffeur assigné peut annuler
        if request.user != ride.customer.user and (not ride.driver or request.user != ride.driver.user):
            return Response(
                {"error": "Vous ne pouvez pas annuler cette course"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if ride.status in ['COMPLETED', 'CANCELLED']:
            return Response(
                {"error": "Cette course ne peut plus être annulée"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'CANCELLED'
        ride.cancellation_reason = request.data.get('reason', '')
        ride.save()
        
        # Notifier les parties concernées de manière ASYNCHRONE
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
        
        return Response({
            "message": "Course annulée",
            "ride": RideSerializer(ride).data
        })
    
    @extend_schema(
        tags=['Rides'],
        summary='Cancel all pending rides (Admin)',
        description='Admin-only action to cancel all pending rides with a reason.',
        responses={200: OpenApiResponse(description='All pending rides cancelled')}
    )
    @action(detail=False, methods=['post'])
    def cancel_all_pending(self, request):
        """
        Annuler toutes les courses en attente (statut PENDING).
        
        POST /api/mobile/rides/cancel_all_pending/
        {
            "reason": "Raison de l'annulation massive"
        }
        
        Accessible uniquement aux administrateurs et superutilisateurs.
        """
        # Vérifier l'autorisation
        if not (request.user.role == 'ADMIN' or request.user.is_superuser):
            return Response(
                {"error": "Seuls les administrateurs peuvent annuler toutes les courses en attente"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer la raison d'annulation
        reason = request.data.get('reason', 'Annulation massive administrative')
        
        # Récupérer toutes les courses en attente (PENDING)
        pending_rides = Ride.objects.filter(status='PENDING')
        count = pending_rides.count()
        
        if count == 0:
            return Response({
                "message": "Aucune course en attente à annuler",
                "cancelled_count": 0,
                "reason": reason
            }, status=status.HTTP_200_OK)
        
        # Mettre à jour le statut de toutes les courses et la raison d'annulation
        updated_rides = []
        for ride in pending_rides:
            ride.status = 'CANCELLED'
            ride.cancellation_reason = reason
            ride.save()
            updated_rides.append(ride)
            
            # Notifier les parties concernées de manière ASYNCHRONE
            async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
        
        logger.info(f"Admin {request.user.id} cancelled {count} pending rides with reason: {reason}")
        
        return Response({
            "message": f"{count} course(s) en attente annulée(s) avec succès",
            "cancelled_count": count,
            "reason": reason,
            "cancelled_rides": RideSerializer(updated_rides, many=True).data
        }, status=status.HTTP_200_OK)
    
    @extend_schema(
        tags=['Rides'],
        summary='Cancel my pending rides (Customer)',
        description='Customer cancels all their own pending rides with an optional reason.',
        responses={200: OpenApiResponse(description='Customer pending rides cancelled')}
    )
    @action(detail=False, methods=['post'])
    def cancel_my_pending(self, request):
        """
        Annuler toutes les courses en attente du client (statut PENDING).
        
        POST /api/mobile/rides/cancel_my_pending/
        {
            "reason": "Raison personnelle de l'annulation"
        }
        
        Accessible uniquement aux clients/customers pour annuler leurs propres courses.
        """
        # Vérifier que c'est un client
        if request.user.role != 'CUSTOMER':
            return Response(
                {"error": "Seuls les clients peuvent annuler leurs courses"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer le profil client
        try:
            customer = Customer.objects.get(user=request.user)
        except Customer.DoesNotExist:
            return Response(
                {"error": "Profil client non trouvé"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Récupérer la raison d'annulation
        reason = request.data.get('reason', 'Annulation client')
        
        # Récupérer toutes les courses en attente du client
        pending_rides = Ride.objects.filter(
            customer=customer,
            status='PENDING'
        ).select_related('customer__user', 'driver__user', 'pickup_location', 'destination')
        
        count = pending_rides.count()
        
        if count == 0:
            return Response({
                "message": "Vous n'avez aucune course en attente à annuler",
                "cancelled_count": 0,
                "reason": reason
            }, status=status.HTTP_200_OK)
        
        # Mettre à jour le statut de toutes les courses du client et la raison d'annulation
        updated_rides = []
        for ride in pending_rides:
            ride.status = 'CANCELLED'
            ride.cancellation_reason = reason
            ride.save()
            updated_rides.append(ride)
            
            # Notifier les parties concernées de manière ASYNCHRONE
            async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
        
        logger.info(f"Customer {request.user.id} cancelled {count} of their pending rides with reason: {reason}")
        
        return Response({
            "message": f"{count} de vos course(s) en attente annulée(s) avec succès",
            "cancelled_count": count,
            "reason": reason,
            "cancelled_rides": RideSerializer(updated_rides, many=True).data
        }, status=status.HTTP_200_OK)
    
    @extend_schema(
        tags=['Rides'],
        summary='Estimate ride price',
        description='Calculate an estimated price for a ride based on pickup/destination coordinates.',
        responses={200: OpenApiResponse(description='Price estimation with distance and duration')}
    )
    @action(detail=False, methods=['post'])
    def estimate_price(self, request):
        """
        Estimer le prix d'une course avant de la créer.
        
        POST /api/rides/estimate_price/
        {
            "pickup_lat": -4.321,
            "pickup_lng": 15.307,
            "dest_lat": -4.331,
            "dest_lng": 15.317
        }
        """
        import math
        
        pickup_lat = request.data.get('pickup_lat')
        pickup_lng = request.data.get('pickup_lng')
        dest_lat = request.data.get('dest_lat')
        dest_lng = request.data.get('dest_lng')
        
        if not all([pickup_lat, pickup_lng, dest_lat, dest_lng]):
            return Response(
                {"error": "Toutes les coordonnées sont requises"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Calculer la distance
            lat1, lon1 = float(pickup_lat), float(pickup_lng)
            lat2, lon2 = float(dest_lat), float(dest_lng)
            
            R = 6371
            dlat = math.radians(lat2 - lat1)
            dlon = math.radians(lon2 - lon1)
            
            a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
                math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
            c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
            
            distance_km = R * c
            
            # Utiliser le pricing engine
            from payments.models import PricingConfig
            from payments.pricing_engine import DynamicPricingEngine
            
            config = PricingConfig.objects.filter(is_active=True).first()
            if not config:
                config = PricingConfig.objects.create(
                    name="Configuration par défaut",
                    is_active=True
                )
            
            engine = DynamicPricingEngine(config)
            
            result = engine.calculate_our_price(
                distance_km=distance_km,
                traffic_condition=engine.get_current_traffic_condition(),
                demand_level='normal'
            )
            
            return Response({
                "distance_km": round(distance_km, 2),
                "estimated_price": result['our_price'],
                "estimated_duration_min": result['duration_min'],
                "surge_applied": result['surge_applied'],
                "traffic_condition": result['traffic_condition']
            })
        
        except (ValueError, TypeError) as e:
            return Response(
                {"error": f"Erreur de calcul: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST
            )


class DeliveryViewSet(viewsets.ModelViewSet):
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Guard for drf-spectacular schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Delivery.objects.none()
        user = self.request.user
        
        if user.role == 'CUSTOMER':
            return Delivery.objects.filter(customer__user=user)
        elif user.role == 'DRIVER':
            return Delivery.objects.filter(
                Q(driver__user=user) | Q(status='PENDING')
            )
        elif user.role == 'ADMIN':
            return Delivery.objects.all()
        
        return Delivery.objects.none()

    @extend_schema(
        tags=['Deliveries'],
        summary='Create a delivery request',
        description='Customer creates a new delivery request. Driver must be DRIVER role.',
        request=DeliverySerializer,
        responses={201: DeliverySerializer, 400: OpenApiResponse(description='Customer already has active delivery')}
    )
    def create(self, request, *args, **kwargs):
        """Commander une livraison (US-09)"""
        if request.user.role != 'CUSTOMER':
            return Response(
                {"error": "Seuls les clients peuvent commander une livraison"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        customer = Customer.objects.get(user=request.user)
        
        # Check if customer already has an active delivery
        # Active statuses: PENDING, ACCEPTED, IN_PROGRESS
        active_delivery = Delivery.objects.filter(
            customer=customer,
            status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
        ).first()
        
        if active_delivery:
            return Response({
                'error': 'Customer already has an active delivery',
                'details': 'Complete or cancel your current delivery before requesting a new one',
                'active_delivery_id': active_delivery.id,
                'active_delivery_status': active_delivery.status
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        delivery = serializer.save(customer=customer)
        
        # Notifier les chauffeurs disponibles de manière ASYNCHRONE
        async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'requested')
        
        return Response(
            DeliverySerializer(delivery).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Deliveries'],
        summary='Accept a delivery (Driver)',
        description='Driver accepts a pending delivery assignment.',
        responses={200: OpenApiResponse(description='Delivery accepted')}
    )
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Accepter une livraison"""
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Seuls les chauffeurs peuvent accepter"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        delivery = self.get_object()
        
        if delivery.status != 'PENDING':
            return Response(
                {"error": "Cette livraison n'est plus disponible"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        driver = Driver.objects.get(user=request.user)
        delivery.driver = driver
        delivery.status = 'ACCEPTED'
        delivery.accepted_time = timezone.now()
        delivery.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'accepted')
        
        return Response({
            "message": "Livraison acceptée",
            "delivery": DeliverySerializer(delivery).data
        })

    @extend_schema(
        tags=['Deliveries'],
        summary='Mark delivery as picked up (Driver)',
        description='Driver marks the delivery as picked up from the sender.',
        responses={200: OpenApiResponse(description='Delivery marked as picked up')}
    )
    @action(detail=True, methods=['post'])
    def pickup(self, request, pk=None):
        """Marquer comme récupérée"""
        delivery = self.get_object()
        
        if delivery.driver.user != request.user:
            return Response(
                {"error": "Cette livraison ne vous est pas assignée"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        delivery.status = 'PICKED_UP'
        delivery.pickup_time = timezone.now()
        delivery.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'picked_up')
        
        return Response({
            "message": "Colis récupéré",
            "delivery": DeliverySerializer(delivery).data
        })

    @extend_schema(
        tags=['Deliveries'],
        summary='Mark delivery as delivered (Driver)',
        description='Driver marks the delivery as completed/delivered to the recipient.',
        responses={200: OpenApiResponse(description='Delivery completed')}
    )
    @action(detail=True, methods=['post'])
    def deliver(self, request, pk=None):
        """Marquer comme livrée"""
        delivery = self.get_object()
        
        if delivery.driver.user != request.user:
            return Response(
                {"error": "Cette livraison ne vous est pas assignée"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        delivery.status = 'DELIVERED'
        delivery.delivery_time = timezone.now()
        delivery.save()
        
        # Notifier le client de manière ASYNCHRONE
        async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'delivered')
        
        return Response({
            "message": "Livraison terminée",
            "delivery": DeliverySerializer(delivery).data
        })
