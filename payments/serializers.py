from rest_framework import serializers
from .models import Payment, Revenue, PricingConfig


class PricingConfigSerializer(serializers.ModelSerializer):
    """Serializer pour la configuration de tarification"""
    
    class Meta:
        model = PricingConfig
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class PriceCalculationRequestSerializer(serializers.Serializer):
    """Serializer pour les requêtes de calcul de prix"""
    distance_km = serializers.FloatField(min_value=0.1, max_value=1000)
    duration_min = serializers.FloatField(required=False, allow_null=True, min_value=0)
    traffic_condition = serializers.ChoiceField(
        choices=['light', 'normal', 'moderate', 'heavy', 'peak'],
        default='normal'
    )
    demand_level = serializers.ChoiceField(
        choices=['low', 'normal', 'medium', 'high', 'surge'],
        default='normal'
    )


class PriceCalculationResponseSerializer(serializers.Serializer):
    """Serializer pour les réponses de calcul de prix"""
    distance_km = serializers.FloatField()
    duration_min = serializers.FloatField()
    our_price = serializers.FloatField()
    surge_applied = serializers.BooleanField()
    traffic_condition = serializers.CharField()
    demand_level = serializers.CharField()


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer pour les paiements"""
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    promotion_id = serializers.IntegerField(source='promotion.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'ride_id', 'delivery_id', 'amount', 'method', 'status',
            'transaction_id', 'payment_date', 'promotion_id', 'discount_amount',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'payment_date', 'status']


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création de paiements"""
    
    class Meta:
        model = Payment
        fields = ['ride', 'delivery', 'amount', 'method', 'promotion']
    
    def validate(self, data):
        """Valider qu'un paiement a soit une course, soit une livraison"""
        if not data.get('ride') and not data.get('delivery'):
            raise serializers.ValidationError(
                "Un paiement doit être associé à une course ou une livraison"
            )
        if data.get('ride') and data.get('delivery'):
            raise serializers.ValidationError(
                "Un paiement ne peut pas être associé à la fois à une course et une livraison"
            )
        return data


class RevenueSerializer(serializers.ModelSerializer):
    """Serializer pour les revenus"""
    driver_id = serializers.IntegerField(source='driver.id', read_only=True, allow_null=True)
    owner_id = serializers.IntegerField(source='owner.id', read_only=True, allow_null=True)
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Revenue
        fields = [
            'id', 'driver_id', 'owner_id', 'amount', 'period', 'type',
            'ride_id', 'delivery_id', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class RevenueStatsSerializer(serializers.Serializer):
    """Serializer pour les statistiques de revenus"""
    daily_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    weekly_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    monthly_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    period_start = serializers.DateField()
    period_end = serializers.DateField()


class FlexPayPaymentRequestSerializer(serializers.Serializer):
    payment_id = serializers.IntegerField(help_text="Payment ID to process via FlexPay")
    phone_number = serializers.CharField(max_length=20, help_text="Customer phone number (format: 243XXXXXXXXX)")


class PriceEstimateRequestSerializer(serializers.Serializer):
    """Serializer simple pour estimation de prix (compatible avec Flutter)"""
    distance_km = serializers.FloatField(min_value=0.1, max_value=1000, help_text="Distance en kilomètres")
    duration_min = serializers.FloatField(required=False, allow_null=True, min_value=0, help_text="Durée estimée en minutes")
    service_type = serializers.ChoiceField(
        choices=['standard', 'premium', 'economique'],
        default='standard',
        help_text="Type de service"
    )


class PriceEstimateResponseSerializer(serializers.Serializer):
    """Serializer pour réponse d'estimation simple"""
    estimated_price = serializers.DecimalField(max_digits=10, decimal_places=2, help_text="Prix estimé en CDF")
    currency = serializers.CharField(default='CDF')
    breakdown = serializers.DictField(
        child=serializers.DecimalField(max_digits=10, decimal_places=2),
        required=False,
        help_text="Détails du calcul"
    )
