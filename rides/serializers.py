from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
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
    
    # Customer details
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    customer_name = serializers.CharField(source='customer.user.username', read_only=True)
    customer_phone = serializers.CharField(source='customer.user.phone', read_only=True)
    customer_photo = serializers.SerializerMethodField()
    customer_rating = serializers.DecimalField(source='customer.rating', max_digits=3, decimal_places=2, read_only=True)
    
    # Driver details
    driver_email = serializers.EmailField(source='driver.user.email', read_only=True, allow_null=True)
    driver_name = serializers.CharField(source='driver.user.username', read_only=True, allow_null=True)
    driver_phone = serializers.CharField(source='driver.user.phone', read_only=True, allow_null=True)
    driver_photo = serializers.SerializerMethodField()
    driver_rating = serializers.SerializerMethodField()
    
    # Motorcycle details
    motorcycle = serializers.SerializerMethodField()
    
    # Owner details
    owner = serializers.SerializerMethodField()
    
    # Distance - optional, can be provided by mobile app or calculated on server
    distance = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    duration_min = serializers.DecimalField(max_digits=6, decimal_places=2, required=False, allow_null=True, help_text="Durée estimée/réelle en minutes")
    service_type = serializers.ChoiceField(choices=['standard', 'premium', 'economique'], default='standard', help_text="Type de service")
    
    class Meta:
        model = Ride
        fields = [
            'id', 'customer', 'customer_email', 'customer_name', 'customer_phone', 'customer_photo', 'customer_rating',
            'driver', 'driver_email', 'driver_name', 'driver_phone', 'driver_photo', 'driver_rating',
            'motorcycle', 'owner',
            'pickup_location', 'destination', 'estimated_price', 'final_price',
            'distance', 'duration_min', 'service_type',
            'request_time', 'accepted_time', 'start_time', 'end_time',
            'status', 'cancellation_reason', 'created_at'
        ]
        read_only_fields = ['id', 'customer', 'estimated_price', 'final_price', 
                           'accepted_time', 'start_time', 'end_time', 'created_at']
    
    def get_customer_photo(self, obj):
        """Get customer photo URL"""
        if obj.customer and obj.customer.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.customer.photo.url)
            return obj.customer.photo.url
        return None
    
    def get_driver_photo(self, obj):
        """Get driver photo URL"""
        if obj.driver and obj.driver.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.driver.photo.url)
            return obj.driver.photo.url
        return None
    
    def get_driver_rating(self, obj):
        """Get driver rating"""
        if obj.driver:
            return str(obj.driver.rating)
        return None
    
    def get_motorcycle(self, obj):
        """Get motorcycle details"""
        if not obj.driver:
            return None
        
        # Check if driver is self-managed
        if obj.driver.is_self_managed:
            return {
                'brand': obj.driver.own_motorcycle_brand,
                'color': obj.driver.own_motorcycle_color,
                'plate_number': obj.driver.plate_number,
                'is_self_owned': True,
                'owner': None
            }
        
        # Check if driver has assigned motorcycle
        if hasattr(obj.driver, 'motorcycle') and obj.driver.motorcycle:
            motorcycle = obj.driver.motorcycle
            return {
                'id': motorcycle.id,
                'brand': motorcycle.brand,
                'color': motorcycle.color,
                'plate_number': motorcycle.plate_number,
                'is_self_owned': motorcycle.is_self_owned,
            }
        
        return None
    
    def get_owner(self, obj):
        """Get owner details if motorcycle has an owner"""
        if not obj.driver:
            return None
        
        # Self-managed drivers don't have owners
        if obj.driver.is_self_managed:
            return None
        
        # Check if driver has assigned motorcycle with owner
        if hasattr(obj.driver, 'motorcycle') and obj.driver.motorcycle:
            motorcycle = obj.driver.motorcycle
            if motorcycle.owner:
                owner = motorcycle.owner
                return {
                    'id': owner.id,
                    'name': owner.user.username,
                    'phone': owner.user.phone,
                    'email': owner.user.email,
                    'company_name': owner.company_name,
                }
        
        return None

    def calculate_distance(self, pickup, destination):
        """Calculer la distance entre deux points (formule haversine) - Fallback method"""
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
        
        # Get distance from validated_data if provided, otherwise calculate it
        if 'distance' in validated_data and validated_data['distance']:
            # Use distance provided by client (mobile app)
            distance = validated_data.pop('distance')
        else:
            # Calculer distance (fallback)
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
    
    # Customer details
    customer_email = serializers.EmailField(source='customer.user.email', read_only=True)
    customer_name = serializers.CharField(source='customer.user.username', read_only=True)
    customer_phone = serializers.CharField(source='customer.user.phone', read_only=True)
    customer_photo = serializers.SerializerMethodField()
    customer_rating = serializers.DecimalField(source='customer.rating', max_digits=3, decimal_places=2, read_only=True)
    
    # Driver details
    driver_email = serializers.EmailField(source='driver.user.email', read_only=True, allow_null=True)
    driver_name = serializers.CharField(source='driver.user.username', read_only=True, allow_null=True)
    driver_phone = serializers.CharField(source='driver.user.phone', read_only=True, allow_null=True)
    driver_photo = serializers.SerializerMethodField()
    driver_rating = serializers.SerializerMethodField()
    
    # Motorcycle details
    motorcycle = serializers.SerializerMethodField()
    
    # Owner details
    owner = serializers.SerializerMethodField()
    
    # Distance - optional, can be provided by mobile app or calculated on server
    distance = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    
    class Meta:
        model = Delivery
        fields = [
            'id', 'customer', 'customer_email', 'customer_name', 'customer_phone', 'customer_photo', 'customer_rating',
            'driver', 'driver_email', 'driver_name', 'driver_phone', 'driver_photo', 'driver_rating',
            'motorcycle', 'owner',
            'pickup_point', 'delivery_point', 'cost', 'distance',
            'order_time', 'accepted_time', 'pickup_time', 'delivery_time',
            'estimated_delivery_time', 'status', 'package_description',
            'pickup_confirmed_by_customer', 'deposit_signaled_at',
            'deposit_confirmed_by_customer', 'recipient_name',
            'recipient_phone', 'created_at'
        ]
        read_only_fields = ['id', 'customer', 'cost', 'accepted_time',
                           'pickup_time', 'delivery_time',
                           'pickup_confirmed_by_customer', 'deposit_signaled_at',
                           'deposit_confirmed_by_customer', 'created_at']
    
    def get_customer_photo(self, obj):
        """Get customer photo URL"""
        if obj.customer and obj.customer.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.customer.photo.url)
            return obj.customer.photo.url
        return None
    
    def get_driver_photo(self, obj):
        """Get driver photo URL"""
        if obj.driver and obj.driver.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.driver.photo.url)
            return obj.driver.photo.url
        return None
    
    def get_driver_rating(self, obj):
        """Get driver rating"""
        if obj.driver:
            return str(obj.driver.rating)
        return None
    
    def get_motorcycle(self, obj):
        """Get motorcycle details"""
        if not obj.driver:
            return None
        
        # Check if driver is self-managed
        if obj.driver.is_self_managed:
            return {
                'brand': obj.driver.own_motorcycle_brand,
                'color': obj.driver.own_motorcycle_color,
                'plate_number': obj.driver.plate_number,
                'is_self_owned': True,
                'owner': None
            }
        
        # Check if driver has assigned motorcycle
        if hasattr(obj.driver, 'motorcycle') and obj.driver.motorcycle:
            motorcycle = obj.driver.motorcycle
            return {
                'id': motorcycle.id,
                'brand': motorcycle.brand,
                'color': motorcycle.color,
                'plate_number': motorcycle.plate_number,
                'is_self_owned': motorcycle.is_self_owned,
            }
        
        return None
    
    def get_owner(self, obj):
        """Get owner details if motorcycle has an owner"""
        if not obj.driver:
            return None
        
        # Self-managed drivers don't have owners
        if obj.driver.is_self_managed:
            return None
        
        # Check if driver has assigned motorcycle with owner
        if hasattr(obj.driver, 'motorcycle') and obj.driver.motorcycle:
            motorcycle = obj.driver.motorcycle
            if motorcycle.owner:
                owner = motorcycle.owner
                return {
                    'id': owner.id,
                    'name': owner.user.username,
                    'phone': owner.user.phone,
                    'email': owner.user.email,
                    'company_name': owner.company_name,
                }
        
        return None

    def calculate_distance(self, pickup, delivery_point):
        """Calculer la distance - Fallback method"""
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
        
        # Get distance from validated_data if provided, otherwise calculate it
        if 'distance' in validated_data and validated_data['distance']:
            # Use distance provided by client (mobile app)
            distance = validated_data.pop('distance')
        else:
            # Calculer distance (fallback)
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
            demand_level='normal'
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
