from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, OpenApiExample
from .models import Ride, Delivery
from .serializers import RideSerializer, DeliverySerializer
from users.models import Customer, Driver
from notifications.tasks import send_ride_notifications, send_delivery_notifications
import logging

logger = logging.getLogger(__name__)


class StandardResultsPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class RideViewSet(viewsets.ModelViewSet):
    """
    Gestion complète des courses
    
    Permet aux clients, chauffeurs et admins de gérer les courses avec:
    - Création de demandes de course
    - Acceptation/Rejet par les chauffeurs
    - Suivi en temps réel
    - Historique des courses
    """
    serializer_class = RideSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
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
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ride = serializer.save(customer=customer)
        
        # Notify available drivers ASYNCHRONOUSLY
        send_ride_notifications.delay(ride.id, 'requested')
        
        logger.info(f"Ride {ride.id} created by user {request.user.id} (any role allowed)")
        
        return Response(
            RideSerializer(ride).data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        tags=['Rides - Management (Web/Admin)'],
        summary='Créer une nouvelle course',
        description='Crée une nouvelle demande de course (accessible à tous les utilisateurs authentifiés)',
        examples=[
            OpenApiExample(
                'Create Ride Request',
                value={
                    "pickup_address": "Kinshasa, DRC",
                    "destination_address": "Gombe, Kinshasa",
                    "pickup_lat": -4.321,
                    "pickup_lng": 15.307,
                    "dest_lat": -4.331,
                    "dest_lng": 15.317,
                    "notes": "Please honk when you arrive"
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Course créée avec succès'),
            400: OpenApiResponse(description='Erreur de validation')
        }
    )
    @extend_schema(
        tags=['Rides - Mobile Operations'],
        summary='Créer une course (Mobile)',
        description='Crée une nouvelle course depuis l\'app mobile'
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
        send_ride_notifications.delay(ride.id, 'accepted')
        
        logger.info(f"Ride {ride.id} accepted by driver {driver.id}")
        
        return Response({
            "message": "Course acceptée",
            "ride": RideSerializer(ride).data
        })

    @extend_schema(
        tags=['Rides - Mobile Operations'],
        summary='Accepter une course',
        description='Chauffeur accepte une demande de course en attente',
        examples=[
            OpenApiExample(
                'Accept Ride',
                value={"driver_id": 1}
            )
        ],
        responses={
            200: OpenApiResponse(description='Course acceptée'),
            403: OpenApiResponse(description='Non autorisé'),
            400: OpenApiResponse(description='Course indisponible')
        }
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
     extend_schema(
        tags=['Rides - Mobile Operations'],
        summary='Démarrer une course',
        description='Chauffeur démarre une course acceptée',
        responses={
            200: OpenApiResponse(description='Course démarrée'),
            403: OpenApiResponse(description='Vous n\'êtes pas le chauffeur assigné'),
            400: OpenApiResponse(description='Course indisponible')
        }
    )
    @           {"error": "Cette course doit être acceptée d'abord"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'IN_PROGRESS'
        ride.start_time = timezone.now()
        ride.save()
        
        # Notifier le client de manière ASYNCHRONE
        send_ride_notifications.delay(ride.id, 'started')
        
        return Response({
            "message": "Course démarrée",
            "ride": RideSerializer(ride).data
        })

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
     extend_schema(
        tags=['Rides - Mobile Operations'],
        summary='Terminer une course',
        description='Chauffeur marque la course comme complétée et génère le paiement',
        responses={
            200: OpenApiResponse(description='Course terminée'),
            403: OpenApiResponse(description='Non autorisé'),
            400: OpenApiResponse(description='Course non en cours')
        }
    )
    @   payment = Payment.objects.create(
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
        send_ride_notifications.delay(ride.id, 'completed')
        
        logger.info(f"Ride {ride.id} completed")
        
        return Response({
            "message": "Course terminée",
            "ride": RideSerializer(ride).data,
            "payment_id": payment.id,
            "amount": str(payment.amount)
        })
    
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
     extend_schema(
        tags=['Rides - Mobile Operations'],
        summary='Courses disponibles pour chauffeurs',
        description='Liste toutes les courses en attente (status=PENDING) visible uniquement aux chauffeurs',
        responses={
            200: OpenApiResponse(description='Liste des courses disponibles'),
            403: OpenApiResponse(description='Seuls les chauffeurs peuvent accéder')
        }
    )
    @   ).select_related(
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

    @action(detail=True, methods=['post'])
    dextend_schema(
        tags=['Rides - Management (Web/Admin)'],
        summary='Annuler une course',
        description='Annule une course (client ou chauffeur peut annuler)',
        request={'reason': {'type': 'string'}},
        responses={
            200: OpenApiResponse(description='Course annulée'),
            403: OpenApiResponse(description='Non autorisé'),
            400: OpenApiResponse(description='Course non annulable')
        }
    )
    @ef cancel(self, request, pk=None):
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
        send_ride_notifications.delay(ride.id, 'cancelled')
        
        return Response({
            "message": "Course annulée",
            "ride": RideSerializer(ride).data
        })
    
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
    """
    Gestion des livraisons
    
    Permet de:
    - Créer des demandes de livraison
    - Chauffeurs acceptent les livraisons
    - Suivi du statut (pickup, en cours, livré)
    - Historique des livraisons
    """
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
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
        tags=['Deliveries - Management'],
        summary='Créer une demande de livraison',
        description='Crée une nouvelle demande de livraison (client)',
        examples=[
            OpenApiExample(
                'Create Delivery',
                value={
                    "recipient_name": "John Doe",
                    "recipient_phone": "+243123456789",
                    "pickup_address": "Shop, Kinshasa",
                    "delivery_address": "Home, Gombe",
                    "package_description": "Food package",
                    "estimated_weight": 2.5
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Livraison créée'),
            403: OpenApiResponse(description='Seuls les clients peuvent créer')
        }
    )extend_schema(
        tags=['Deliveries - Management'],
        summary='Accepter une livraison',
        description='Chauffeur accepte une demande de livraison en attente',
        responses={
            200: OpenApiResponse(description='Livraison acceptée'),
            400: OpenApiResponse(description='Livraison indisponible'),
            403: OpenApiResponse(description='Seuls les chauffeurs')
        }
    )
    @
    def create(self, request, *args, **kwargs):
        """Commander une livraison (US-09)"""
        if request.user.role != 'CUSTOMER':
            return Response(
                {"error": "Seuls les clients peuvent commander une livraison"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        customer = Customer.objects.get(user=request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        delivery = serializer.save(customer=customer)
        
        # Notifier les chauffeurs disponibles de manière ASYNCHRONE
        send_delivery_notifications.delay(delivery.id, 'requested')
        
        return Response(
            DeliverySerializer(delivery).data,
            status=status.HTTP_201_CREATED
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
     extend_schema(
        tags=['Deliveries - Management'],
        summary='Marquer comme récupérée',
        description='Chauffeur marque package comme récupéré au point de départ',
        responses={
            200: OpenApiResponse(description='Package récupéré'),
            403: OpenApiResponse(description='Non assigné'),
            400: OpenApiResponse(description='Livraison indisponible')
        }
    )
    @   delivery.save()
        
        # Notifier le client de manière ASYNCHRONE
        send_delivery_notifications.delay(delivery.id, 'accepted')
        
        return Response({
            "message": "Livraison acceptée",
            "delivery": DeliverySerializer(delivery).data
        })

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
        send_delivery_notifications.delay(delivery.id, 'picked_up')
        
        return Response({
            "message": "Colis récupéré",
            "delivery": DeliverySerializer(delivery).data
        })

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
        send_delivery_notifications.delay(delivery.id, 'delivered')
        
        return Response({
            "message": "Livraison terminée",
            "delivery": DeliverySerializer(delivery).data
        })
