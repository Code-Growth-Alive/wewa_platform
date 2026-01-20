from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import timedelta
from decimal import Decimal

from .models import Payment, Revenue, PricingConfig
from .serializers import (
    PaymentSerializer, PaymentCreateSerializer, RevenueSerializer,
    RevenueStatsSerializer, PricingConfigSerializer,
    PriceCalculationRequestSerializer, PriceCalculationResponseSerializer
)
from .pricing_engine import DynamicPricingEngine


class PricingConfigViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les configurations de tarification.
    Seuls les administrateurs peuvent modifier.
    """
    queryset = PricingConfig.objects.all()
    serializer_class = PricingConfigSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """Seuls les admins peuvent créer/modifier/supprimer"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]
    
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
            "demand_level": "normal",  // low, normal, medium, high, surge
            "ensure_beat_yango": true,
            "target_discount_pct": 3.0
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
            demand_level=data['demand_level'],
            ensure_beat_yango=data['ensure_beat_yango'],
            target_discount_pct=data['target_discount_pct']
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
            demand_level=demand_level,
            ensure_beat_yango=True,
            target_discount_pct=3.0
        )
        
        response_serializer = PriceCalculationResponseSerializer(result)
        return Response(response_serializer.data)
    
    @action(detail=False, methods=['get'])
    def yango_comparison(self, request):
        """
        Compare nos prix avec Yango pour différentes distances.
        
        GET /api/payments/pricing/yango_comparison/?max_distance=25
        """
        max_distance = int(request.query_params.get('max_distance', 25))
        
        config = self.get_active_config()
        engine = DynamicPricingEngine(config)
        
        comparison_data = []
        
        for distance in range(1, max_distance + 1):
            # Prix normal
            normal = engine.calculate_our_price(
                distance_km=distance,
                traffic_condition='normal',
                demand_level='normal'
            )
            
            # Prix heures de pointe
            peak = engine.calculate_our_price(
                distance_km=distance,
                traffic_condition='peak',
                demand_level='medium'
            )
            
            comparison_data.append({
                'distance_km': distance,
                'duration_min': normal['duration_min'],
                'yango_price': normal['yango_price'],
                'our_price_normal': normal['our_price'],
                'our_price_peak': peak['our_price'],
                'savings_normal': normal['savings_cdf'],
                'savings_pct_normal': normal['savings_pct'],
                'beats_yango_normal': normal['beats_yango'],
                'beats_yango_peak': peak['beats_yango'],
                'surge_applied_peak': peak['surge_applied']
            })
        
        return Response(comparison_data)


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les paiements.
    """
    queryset = Payment.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        return PaymentSerializer
    
    def get_queryset(self):
        """Filtrer les paiements selon l'utilisateur"""
        user = self.request.user
        
        # Les admins voient tout
        if user.is_staff:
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
    
    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """Traiter un paiement"""
        payment = self.get_object()
        
        if payment.process_payment():
            serializer = self.get_serializer(payment)
            return Response(serializer.data)
        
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
        if hasattr(user, 'driver'):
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
            query,
            status='COMPLETED',
            payment_date__year=today.year,
            payment_date__month=today.month
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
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
        """Filtrer les revenus selon l'utilisateur"""
        user = self.request.user
        
        if user.is_staff:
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
        
        if hasattr(user, 'driver'):
            daily = Revenue.calculate_daily(driver=user.driver, date=today)
            weekly = Revenue.calculate_weekly(driver=user.driver, start_date=today)
            monthly = Revenue.calculate_monthly(driver=user.driver)
        elif hasattr(user, 'owner'):
            daily = Revenue.calculate_daily(owner=user.owner, date=today)
            weekly = Revenue.calculate_weekly(owner=user.owner, start_date=today)
            monthly = Revenue.calculate_monthly(owner=user.owner)
        else:
            return Response(
                {'error': 'Utilisateur non autorisé'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        return Response({
            'daily_total': daily,
            'weekly_total': weekly,
            'monthly_total': monthly,
            'period_start': today,
            'period_end': today
        })
