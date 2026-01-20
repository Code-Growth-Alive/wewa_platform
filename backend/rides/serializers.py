from rest_framework import serializers
from .models import Ride, Delivery
from core.models import Location
from users.models import Driver
from decimal import Decimal
import math


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ['id', 'latitude', 'longitude', 'address']
        read_only_fields = ['id']


class RideSerializer(serializers.ModelSerializer):
    pickup_location = LocationSerializer()
    destination = LocationSerializer()
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    driver_email = serializers.EmailField(source='driver.user.email', read_only=True, allow_null=True)
    driver_phone = serializers.CharField(source='driver.user.phone', read_only=True, allow_null=True)
    
    class Meta:
        model = Ride
        fields = [
            'id', 'customer', 'customer_email', 'driver', 'driver_email', 'driver_phone',
            'pickup_location', 'destination', 'estimated_price', 'final_price',
            'distance', 'request_time', 'accepted_time', 'start_time', 'end_time',
            'status', 'cancellation_reason', 'created_at'
        ]
        read_only_fields = ['id', 'customer', 'estimated_price', 'final_price', 
                           'distance', 'accepted_time', 'start_time', 'end_time', 'created_at']

    def calculate_distance(self, pickup, destination):
        """Calculer la distance entre deux points (formule haversine)"""
        lat1, lon1 = float(pickup['latitude']), float(pickup['longitude'])
        lat2, lon2 = float(destination['latitude']), float(destination['longitude'])
        
        R = 6371  # Rayon de la Terre en km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
            math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c

    def create(self, validated_data):
        pickup_data = validated_data.pop('pickup_location')
        destination_data = validated_data.pop('destination')
        
        # Créer les locations
        pickup = Location.objects.create(**pickup_data)
        destination = Location.objects.create(**destination_data)
        
        # Calculer distance
        distance = Decimal(str(self.calculate_distance(pickup_data, destination_data)))
        
        # Créer la course avec distance
        ride = Ride.objects.create(
            pickup_location=pickup,
            destination=destination,
            distance=distance,
            estimated_price=Decimal('0'),  # Sera calculé avec le pricing engine
            **validated_data
        )
        
        # Calculer le prix avec le moteur de pricing dynamique
        estimated_price = ride.calculate_price()
        ride.save()
        
        return ride


class DeliverySerializer(serializers.ModelSerializer):
    pickup_point = LocationSerializer()
    delivery_point = LocationSerializer()
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    driver_email = serializers.EmailField(source='driver.user.email', read_only=True, allow_null=True)
    driver_phone = serializers.CharField(source='driver.user.phone', read_only=True, allow_null=True)
    
    class Meta:
        model = Delivery
        fields = [
            'id', 'customer', 'customer_email', 'driver', 'driver_email',
            'driver_phone',
            'pickup_point', 'delivery_point', 'cost', 'distance',
            'order_time', 'accepted_time', 'pickup_time', 'delivery_time',
            'estimated_delivery_time', 'status', 'package_description',
            'recipient_name', 'recipient_phone', 'created_at'
        ]
        read_only_fields = ['id', 'customer', 'cost', 'distance', 'accepted_time',
                           'pickup_time', 'delivery_time', 'created_at']

    def calculate_distance(self, pickup, delivery_point):
        """Calculer la distance"""
        lat1, lon1 = float(pickup['latitude']), float(pickup['longitude'])
        lat2, lon2 = float(delivery_point['latitude']), float(delivery_point['longitude'])
        
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
            math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return R * c

    def create(self, validated_data):
        pickup_data = validated_data.pop('pickup_point')
        delivery_data = validated_data.pop('delivery_point')
        
        pickup = Location.objects.create(**pickup_data)
        delivery_point = Location.objects.create(**delivery_data)
        
        distance = Decimal(str(self.calculate_distance(pickup_data, delivery_data)))
        
        # Utiliser le pricing engine pour calculer le coût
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
            distance_km=float(distance),
            traffic_condition=engine.get_current_traffic_condition(),
            demand_level='normal',
            ensure_beat_yango=True,
            target_discount_pct=3.0
        )
        
        cost = Decimal(str(result['our_price']))
        
        delivery = Delivery.objects.create(
            pickup_point=pickup,
            delivery_point=delivery_point,
            distance=distance,
            cost=cost,
            **validated_data
        )
        
        return delivery

class PriceSerializer(serializers.Serializer):
    """Serializer pour le calcul du prix basé sur la distance et un module de ML"""
    pass