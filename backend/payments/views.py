from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import timedelta
from decimal import Decimal
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, OpenApiExample

from .models import Payment, Revenue, PricingConfig
from .serializers import (
    PaymentSerializer, PaymentCreateSerializer, RevenueSerializer,
    RevenueStatsSerializer, PricingConfigSerializer,
    PriceCalculationRequestSerializer, PriceCalculationResponseSerializer,
    PriceEstimateRequestSerializer, PriceEstimateResponseSerializer
)
from .pricing_engine import DynamicPricingEngine
from notifications.tasks import notify_payment_received
import logging

logger = logging.getLogger(__name__)


class StandardResultsPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class PricingConfigViewSet(viewsets.ModelViewSet):
    """
    Cextend_schema(
        tags=['Payments - Configuration'],
        summary='Configuration active de tarification',
        description='Récupère la configuration de prix active (ou crée une par défaut)',
        responses={
            200: OpenApiResponse(description='Configuration active')
        }
    )
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Récupère la configuration active"""
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            # Créer une configuration par défaut si aucune n'existe
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        serializer = self.get_serializer(config)
        return Response(serializer.data)


class PricingViewSet(viewsets.ViewSet):
    """
    Calcul de prix dynamique
    
    Tous les paramètres sont configurables (aucun paramètre statique).
    Supporte trafic, demande, distance, durée
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            # Créer une configuration par défaut si aucune n'existe
     extend_schema(
        tags=['Pricing & Estimates'],
        summary='Calculer le prix dynamique',
        description='''
        Calcule le prix pour une course avec tous les paramètres.
        
        Conditions de trafic: light, normal, moderate, heavy, peak
        Niveaux de demande: low, normal, medium, high, surge
        ''',
        request=PriceCalculationRequestSerializer,
        examples=[
            OpenApiExample(
                'Calculate Price',
                value={
                    "distance_km": 10.5,
                    "duration_min": 25,
                    "traffic_condition": "normal",
                    "demand_level": "normal"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Prix calculé'),
            400: OpenApiResponse(description='Paramètres invalides')
        }
    )
    @       config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        serializer = self.get_serializer(config)
        return Response(serializer.data)


class PricingViewSet(viewsets.ViewSet):
    """
    ViewSet pour les calculs de prix dynamiques.
    Tous les paramètres sont configurables (aucun paramètre statique).
    """
    permission_classes = [IsAuthenticated]
    
    def get_active_config(self):
        """Récupère la configuration active"""
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        return config
    
    @extend_schema(
        tags=['Pricing & Estimates'],
        summary='Calculer prix automatique',
        description='Détecte automatiquement les conditions de trafic (demande = normal)',
        request={'distance_km': {'type': 'number'}, 'duration_min': {'type': 'number'}},
        responses={
            200: OpenApiResponse(description='Prix calculé avec conditions détectées'),
            400: OpenApiResponse(description='Erreur de calcul')
        }
    )
    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """
        Calcule le prix pour une course.
        Tous les paramètres sont requis ou utilisent les valeurs par défaut.
        
        POST /api/payments/pricing/calculate/
        {
            "distance_km": 10.5,
            "duration_min": 25,  // optionnel
            "traffic_condition": "normal",  // light, normal, moderate, heavy, peak
            "demand_level": "normal"  // low, normal, medium, high, surge
        }
        """
        serializer = PriceCalculationRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Récupérer la configuration active
        config = self.get_active_config()
        
        # Créer le moteur de pricing
        engine = DynamicPricingEngine(config)
        
        # Calculer le prix
        data = serializer.validated_data
        result = engine.calculate_our_price(
            distance_km=data['distance_km'],
            duration_min=data.get('duration_min'),
            traffic_condition=data['traffic_condition'],
            demand_level=data['demand_level']
        )
        
        response_serializer = PriceCalculationResponseSerializer(result)
        return Response(response_serializer.data)
    
    @action(detail=False, methods=['post'])
    def calculate_auto(self, request):
        """
        Calcule le prix automatiquement en détectant les conditions actuelles.
        
        POST /api/payments/pricing/calculate_auto/
        {
            "distance_km": 10.5,
            "duration_min": 25  // optionnel
        }
        """
        distance_km = request.data.get('distance_km')
        duration_min = request.data.get('duration_min')
        
        if not distance_km:
            return Response(
                {'error': 'distance_km est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            distance_km = float(distance_km)
            if distance_km <= 0:
                raise ValueError("Distance doit être positive")
        except (ValueError, TypeError):
            return Response(
                {'error': 'distance_km doit être un nombre positif'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Récupérer la configuration active
        config = self.get_active_config()
        
        # Créer le moteur de pricing
        engine = DynamicPricingEngine(config)
        
        # Détecter les conditions de trafic actuelles
        traffic_condition = engine.get_current_traffic_condition()
        
        # Pour la demande, on utilise 'normal' par défaut
        # Dans une vraie application, cela pourrait être basé sur des données en temps réel
        demand_level = 'normal'
        
        # Calculer le prix
        result = engine.calculate_our_price(
            distance_km=distance_km,
            duration_min=float(duration_min) if duration_min else None,
            traffic_condition=traffic_condition,
            demand_level=demand_level
        )
        
        response_serializer = PriceCalculationResponseSerializer(result)
        return Response(response_serializer.data)


class PriceEstimateViewSet(viewsets.ViewSet):
    """
    ViewSet simple pour l'estimation de prix (compatible Flutter).
    Endpoint: POST /api/pricing/estimate
    """
    permission_classes = [IsAuthenticated]
    
    def get_active_config(self):
        """Récupère la configuration active"""
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        return config
    
    def create(self, request):
        """
        Estimation simple de prix pour Flutter.
        
        POST /api/pricing/estimate
        {
            "distance_km": 10.5,
            "duration_min": 25,
            "service_type": "standard"
        }
        
        Response:
        {
            "estimated_price": "7500.00",
            "currency": "CDF",
            "breakdown": {
                "base_fare": "2000.00",
                "distance_cost": "5250.00",
                "time_cost": "250.00"
            }
        }
        """
        serializer = PriceEstimateRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Récupérer la configuration active
        config = self.get_active_config()
        
        # Créer le moteur de pricing
        engine = DynamicPricingEngine(config)
        
        # Extraire les données
        data = serializer.validated_data
        distance_km = data['distance_km']
        duration_min = data.get('duration_min')
        service_type = data.get('service_type', 'standard')
        
        # Détecter automatiquement les conditions de trafic
        traffic_condition = engine.get_current_traffic_condition()
        demand_level = 'normal'  # Par défaut
        
        # Calculer le prix
        result = engine.calculate_our_price(
            distance_km=distance_km,
            duration_min=duration_min,
            traffic_condition=traffic_condition,
            demand_level=demand_level
        )
        
        # Ajustement selon le type de service (optionnel)
        price = Decimal(str(result['our_price']))
        if service_type == 'premium':
            price = price * Decimal('1.3')  # +30% pour premium
        elif service_type == 'economique':
            price = price * Decimal('0.85')  # -15% pour économique
        
        # Arrondir au 10 le plus proche
        price = (price / 10).quantize(Decimal('1')) * 10
        
        # Construire la réponse détaillée
        base_fare = Decimal(str(config.base_fare))
        distance_cost = Decimal(str(distance_km)) * config.price_per_km
        time_cost = Decimal('0')
        
        if duration_min:
            time_cost = Decimal(str(duration_min)) * config.price_per_min
        
        response_data = {
            'estimated_price': price,
            'currency': 'CDF',
            'breakdown': {
                'base_fare': base_fare,
                'distance_cost': distance_cost,
                'time_cost': time_cost,
            }
        }
        
        response_serializer = PriceEstimateResponseSerializer(response_data)
        return Response(response_serializer.data)


class PaymentViewSet(viewsets.ModelViewSet):
    """
    Gestion des paiements
    
    CRUD complet pour les paiements avec:
    - Création de paiements
    - Traitement (validation, confirmation)
    - Statistiques par période
    """
    queryset = Payment.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        return PaymentSerializer
    
    def get_queryset(self):
        """Filtrer les paiements selon l'utilisateur"""
        user = self.request.user
        
        # Les admins voient tout
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            return Payment.objects.all()
        
        # Les chauffeurs voient leurs paiements
        if hasattr(user, 'driver'):
            return Payment.objects.filter(
                Q(ride__driver=user.driver) | Q(delivery__driver=user.driver)
            )
        
        # Les clients voient leurs paiements
        if hasattr(user, 'customer'):
            return Payment.objects.filter(
                Q(ride__customer=user.customer) | Q(delivery__customer=user.customer)
            )
        
        return Payment.objects.none()
    
    @extend_schema(
        tags=['Payments - Transactions'],
        summary='Traiter un paiement',
        description='Processe un paiement en attente',
        responses={
            200: OpenApiResponse(description='Paiement traité avec succès'),
            400: OpenApiResponse(description='Paiement ne peut pas être traité')
        }
    )
    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Traiter un paiement"""
        payment = self.get_object()
        
        if payment.process_payment():
            # Notifier les utilisateurs concernés de manière ASYNCHRONE
            notify_payment_received.delay(payment.id)
            
            # Refresh from DB to get the related revenue if created by signal
            payment.refresh_from_db()
            
            serializer = self.get_serializer(payment)
            response_data = serializer.data
            
            # Add revenue creation status
            try:
                revenue = payment.revenue
                response_data['revenue_created'] = True
                response_data['revenue_id'] = revenue.id
            except Revenue.DoesNotExist:
                response_data['revenue_created'] = False
     extend_schema(
        tags=['Payments - Transactions'],
        summary='Statistiques des paiements',
        description='Statistiques aggregées des paiements (jour, semaine, mois)',
        responses={
            200: OpenApiResponse(description='Statistiques calculées')
        }
    )
    @           response_data['revenue_id'] = None
            
            return Response(response_data)
        
        return Response(
            {'error': 'Le paiement ne peut pas être traité'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des paiements"""
        user = request.user
        today = timezone.now().date()
        
        # Filtrer selon l'utilisateur
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            # Admin voit toutes les statistiques
            query = Q()
        elif hasattr(user, 'driver'):
            query = Q(ride__driver=user.driver) | Q(delivery__driver=user.driver)
        elif hasattr(user, 'customer'):
            query = Q(ride__customer=user.customer) | Q(delivery__customer=user.customer)
        else:
            query = Q()
        
        # Total du jour
        daily_total = Payment.objects.filter(
            query,
            status='COMPLETED',
            payment_date__date=today
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Total de la semaine
        week_start = today - timedelta(days=today.weekday())
        weekly_total = Payment.objects.filter(
            query,
            status='COMPLETED',
            payment_date__date__gte=week_start
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Total du mois
        monthly_total = Payment.objects.filter(
    Gestion des revenus
    
    Revenus pour chauffeurs, propriétaires et plateform avec:
    - Statistiques par rôle
    - Calculs de commission
    - Rapports détaillés
    """
    queryset = Revenue.objects.all()
    serializer_class = RevenueSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPaginationtotal'] or Decimal('0')
        
        return Response({
            'daily_total': daily_total,
            'weekly_total': weekly_total,
            'monthly_total': monthly_total,
            'period_start': today,
            'period_end': today
        })


class RevenueViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les revenus.
    """
    queryset = Revenue.objects.all()
    serializer_class = RevenueSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
     extend_schema(
        tags=['Payments - Revenue & Earnings'],
        summary='Statistiques des revenus',
        description='Revenus agrégés par période (jour, semaine, mois)',
        responses={
            200: OpenApiResponse(description='Statistiques de revenus'),
            403: OpenApiResponse(description='Permissions insuffisantes')
        }
    )
    @   """Filtrer les revenus selon l'utilisateur"""
        user = self.request.user
        
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            return Revenue.objects.all()
        
        if hasattr(user, 'driver'):
            return Revenue.objects.filter(driver=user.driver)
        
        if hasattr(user, 'owner'):
            return Revenue.objects.filter(owner=user.owner)
        
        return Revenue.objects.none()
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des revenus"""
        user = request.user
        today = timezone.now().date()
        
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            # Admin voit toutes les statistiques
            daily = Revenue.calculate_daily(date=today)
            weekly = Revenue.calculate_weekly(start_date=today)
            monthly = Revenue.calculate_monthly()
        elif hasattr(user, 'driver'):
            daily = Revenue.calculate_daily(driver=user.driver, date=today)
            weekly = Revenue.calculate_weekly(driver=user.driver, start_date=today)
            monthly = Revenue.calculate_monthly(driver=user.driver)
        elif hasattr(user, 'owner'):
            daily = Revenue.calculate_daily(owner=user.owner, date=today)
            weekly = Revenue.calculate_weekly(owner=user.owner, start_date=today)
            monthly = Revenue.calculate_monthly(owner=user.owner)
        else:
            return Response(
                {
                    "error": "Unauthorized access",
                    "detail": "You must be a driver, owner, or admin to view revenue statistics",
                    "code": "INSUFFICIENT_PERMISSIONS"
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        return Response({
            'daily_total': daily,
            'weekly_total': weekly,
            'monthly_total': monthly,
            'period_start': today,
            'period_end': today
        })
