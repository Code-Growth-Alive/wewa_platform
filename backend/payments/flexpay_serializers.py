"""
FlexPaie Payment Serializers
Handles serialization for FlexPaie payment operations
"""

from rest_framework import serializers
from .models import Payment


class FlexPayMobileMoneyPaymentSerializer(serializers.Serializer):
    """Serializer for initiating Mobile Money payments via FlexPaie"""
    
    phone_number = serializers.CharField(
        max_length=20,
        help_text="Customer phone number (format: 243XXXXXXXXX or 0XXXXXXXXX)"
    )
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        help_text="Payment amount in CDF"
    )
    operator = serializers.ChoiceField(
        choices=['VODACOM', 'AIRTEL', 'ORANGE'],
        required=False,
        allow_null=True,
        help_text="Mobile operator (auto-detected if not specified)"
    )
    description = serializers.CharField(
        max_length=255,
        required=False,
        default="WEWA Platform Payment",
        help_text="Payment description"
    )


class FlexPayCardPaymentSerializer(serializers.Serializer):
    """Serializer for initiating Card payments via FlexPaie"""
    
    email = serializers.EmailField(help_text="Customer email address")
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        help_text="Payment amount in CDF"
    )
    full_name = serializers.CharField(
        max_length=255,
        help_text="Customer full name"
    )
    description = serializers.CharField(
        max_length=255,
        required=False,
        default="WEWA Platform Payment",
        help_text="Payment description"
    )
    return_url = serializers.URLField(
        required=False,
        allow_null=True,
        help_text="URL to redirect after payment"
    )


class FlexPayTransactionVerificationSerializer(serializers.Serializer):
    """Serializer for verifying FlexPaie transactions"""
    
    order_number = serializers.CharField(
        max_length=100,
        help_text="FlexPaie order/transaction number"
    )


class FlexPayTransactionStatusResponseSerializer(serializers.Serializer):
    """Serializer for FlexPaie transaction status response"""
    
    order_number = serializers.CharField()
    status = serializers.ChoiceField(
        choices=['completed', 'failed', 'pending', 'cancelled']
    )
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField(default='CDF')
    timestamp = serializers.DateTimeField(required=False)


class FlexPayRefundSerializer(serializers.Serializer):
    """Serializer for refunding FlexPaie transactions"""
    
    order_number = serializers.CharField(
        max_length=100,
        help_text="Original FlexPaie order number"
    )
    amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        allow_null=True,
        help_text="Refund amount (None for full refund)"
    )
    reason = serializers.CharField(
        max_length=255,
        required=False,
        default="Customer requested refund",
        help_text="Reason for refund"
    )


class PaymentWithFlexPaySerializer(serializers.ModelSerializer):
    """
    Extended Payment serializer with FlexPaie gateway information
    """
    
    ride_id = serializers.IntegerField(source='ride.id', read_only=True, allow_null=True)
    delivery_id = serializers.IntegerField(source='delivery.id', read_only=True, allow_null=True)
    promotion_id = serializers.IntegerField(source='promotion.id', read_only=True, allow_null=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'ride_id', 'delivery_id', 'amount', 'method', 'status',
            'transaction_id', 'payment_date', 'promotion_id', 'discount_amount',
            'payment_gateway', 'flexpay_order_id', 'flexpay_status',
            'last_flexpay_check', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'payment_date', 'status',
            'payment_gateway', 'flexpay_order_id', 'flexpay_status', 'last_flexpay_check'
        ]


class InitiateFlexPayPaymentSerializer(serializers.Serializer):
    """
    Serializer for initiating FlexPaie payment from a ride/delivery
    """
    
    payment_id = serializers.IntegerField(help_text="Payment ID to process")
    method = serializers.ChoiceField(
        choices=['MOBILE_MONEY', 'CARD'],
        help_text="Payment method"
    )
    expected_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Expected payment amount (must match payment record)"
    )
    phone_number = serializers.CharField(
        max_length=20,
        required=False,
        allow_null=True,
        help_text="Phone number (required for Mobile Money)"
    )
    email = serializers.EmailField(
        required=False,
        allow_null=True,
        help_text="Email (required for Card payments)"
    )
    operator = serializers.ChoiceField(
        choices=['VODACOM', 'AIRTEL', 'ORANGE'],
        required=False,
        allow_null=True,
        help_text="Mobile operator (optional)"
    )


class FlexPayWebhookEventSerializer(serializers.Serializer):
    """
    Serializer for FlexPaie webhook events (payment status notifications)
    """
    
    event_type = serializers.ChoiceField(
        choices=['payment.completed', 'payment.failed', 'payment.pending']
    )
    order_number = serializers.CharField()
    status = serializers.CharField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    timestamp = serializers.DateTimeField()
    reference = serializers.CharField(required=False, allow_null=True)
