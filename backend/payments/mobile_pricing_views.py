"""
Mobile Pricing API Views for WEWA Platform
Price estimation for rides
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from decimal import Decimal
import logging

from payments.models import PricingConfig
from payments.pricing_engine import DynamicPricingEngine
from payments.serializers import PriceEstimateRequestSerializer, PriceEstimateResponseSerializer

logger = logging.getLogger(__name__)


class MobilePriceEstimateView(APIView):
    """
    Mobile endpoint for price estimation
    Simplified version for Flutter/React Native apps
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        tags=['Mobile Pricing'],
        summary='Estimate ride price',
        description='''
        Get price estimation for a ride based on:
        - Distance in kilometers
        - Duration in minutes (optional)
        - Service type (standard, premium, economique)
        
        The price is automatically adjusted based on:
        - Current traffic conditions
        - Time of day
        - Service type multiplier
        ''',
        request=PriceEstimateRequestSerializer,
        responses={
            200: OpenApiResponse(
                description='Price estimated successfully',
                response=PriceEstimateResponseSerializer,
            ),
            400: OpenApiResponse(description='Invalid input data'),
            401: OpenApiResponse(description='Authentication required'),
        },
        examples=[
            OpenApiExample(
                'Standard Ride',
                value={
                    'distance_km': 10.5,
                    'duration_min': 25,
                    'service_type': 'standard'
                },
                request_only=True
            ),
            OpenApiExample(
                'Success Response',
                value={
                    'estimated_price': '7500.00',
                    'currency': 'CDF',
                    'breakdown': {
                        'base_fare': '2000.00',
                        'distance_cost': '5250.00',
                        'time_cost': '250.00'
                    }
                },
                response_only=True
            ),
        ]
    )
    def post(self, request):
        """Estimate price for a new ride"""
        serializer = PriceEstimateRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            logger.error(f"Price estimation validation error: {serializer.errors}")
            return Response(
                {'error': 'Invalid input data', 'details': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Get active pricing configuration
            config = PricingConfig.objects.filter(is_active=True).first()
            if not config:
                logger.warning("No active pricing config found, creating default")
                config = PricingConfig.objects.create(
                    name="Configuration par défaut",
                    is_active=True
                )
            
            # Initialize pricing engine
            engine = DynamicPricingEngine(config)
            
            # Extract validated data
            data = serializer.validated_data
            distance_km = data['distance_km']
            duration_min = data.get('duration_min')
            service_type = data.get('service_type', 'standard')
            
            # Auto-detect traffic conditions
            traffic_condition = engine.get_current_traffic_condition()
            demand_level = 'normal'  # Default
            
            # Calculate base price
            result = engine.calculate_our_price(
                distance_km=distance_km,
                duration_min=duration_min,
                traffic_condition=traffic_condition,
                demand_level=demand_level
            )
            
            # Apply service type multiplier
            price = Decimal(str(result['our_price']))
            
            if service_type == 'premium':
                price = price * Decimal('1.3')  # +30% for premium
            elif service_type == 'economique':
                price = price * Decimal('0.85')  # -15% for economique
            
            # Round to nearest 10
            price = (price / 10).quantize(Decimal('1')) * 10
            
            # Build detailed breakdown
            base_fare = Decimal(str(config.base_fare))
            distance_cost = Decimal(str(distance_km)) * config.price_per_km
            time_cost = Decimal('0')
            
            if duration_min:
                time_cost = Decimal(str(duration_min)) * config.price_per_min
            
            response_data = {
                'estimated_price': str(price),
                'currency': 'CDF',
                'breakdown': {
                    'base_fare': str(base_fare),
                    'distance_cost': str(distance_cost),
                    'time_cost': str(time_cost),
                }
            }
            
            logger.info(
                f"Price estimated for {request.user.phone}: "
                f"{distance_km}km, {duration_min}min, {service_type} = {price} CDF"
            )
            
            response_serializer = PriceEstimateResponseSerializer(response_data)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Price estimation error for {request.user.phone}: {str(e)}", exc_info=True)
            return Response(
                {'error': 'Failed to estimate price', 'details': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
