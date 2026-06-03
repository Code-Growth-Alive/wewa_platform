"""
FlexPaie Payment API Views
Handles FlexPaie payment gateway integration endpoints
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q
import logging

from drf_spectacular.utils import extend_schema

from .models import Payment
from .flexpay_serializers import (
    FlexPayMobileMoneyPaymentSerializer,
    FlexPayCardPaymentSerializer,
    FlexPayTransactionVerificationSerializer,
    FlexPayTransactionStatusResponseSerializer,
    FlexPayRefundSerializer,
    PaymentWithFlexPaySerializer,
    InitiateFlexPayPaymentSerializer,
)
from .flexpay_gateway import get_flexpay_gateway, FlexPayException

logger = logging.getLogger(__name__)


class FlexPayPaymentViewSet(viewsets.ViewSet):
    """
    ViewSet for FlexPaie payment gateway operations
    """
    
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Get payments for the current user"""
        user = self.request.user
        
        # Admins see all
        if user.is_staff or (hasattr(user, 'role') and user.role == 'ADMIN'):
            return Payment.objects.all()
        
        # Drivers see their payments
        if hasattr(user, 'driver'):
            return Payment.objects.filter(
                Q(ride__driver=user.driver) | Q(delivery__driver=user.driver)
            )
        
        # Customers see their payments
        if hasattr(user, 'customer'):
            return Payment.objects.filter(
                Q(ride__customer=user.customer) | Q(delivery__customer=user.customer)
            )
        
        return Payment.objects.none()
    
    @extend_schema(
        tags=['FlexPaie Payments'],
        summary='Initiate Mobile Money payment',
        description='Initiate a Mobile Money payment via FlexPaie gateway. Requires phone number and operator.',
        request=InitiateFlexPayPaymentSerializer,
        responses={201: None}
    )
    @action(detail=False, methods=['post'])
    def initiate_mobile_money(self, request):
        """
        Initiate a Mobile Money payment via FlexPaie
        
        POST /api/payments/flexpay/initiate_mobile_money/
        {
            "payment_id": 1,
            "phone_number": "243901234567",
            "operator": "VODACOM"
        }
        """
        serializer = InitiateFlexPayPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_id = serializer.validated_data.get('payment_id')
        phone_number = serializer.validated_data.get('phone_number')
        operator = serializer.validated_data.get('operator')
        
        try:
            payment = self.get_queryset().get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not phone_number:
            return Response(
                {'error': 'Phone number is required for Mobile Money'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if payment.status != 'PENDING':
            return Response(
                {'error': f'Payment already {payment.status.lower()}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Initiate FlexPaie payment
        gateway = get_flexpay_gateway()
        success, order_id, response_data = gateway.initiate_mobile_money_payment(
            amount=payment.amount,
            phone_number=phone_number,
            transaction_id=f"WEWA-{payment.id}",
            operator=operator,
            description=f"WEWA Payment #{payment.id}"
        )
        
        if success:
            # Update payment with FlexPaie info
            payment.payment_gateway = 'flexpay'
            payment.flexpay_order_id = order_id
            payment.flexpay_status = 'pending'
            payment.flexpay_response = response_data
            payment.save()
            
            logger.info(f"Mobile Money payment initiated: {order_id} for payment {payment.id}")
            
            return Response({
                'success': True,
                'message': 'Mobile Money payment initiated',
                'order_id': order_id,
                'payment_id': payment.id,
                'amount': float(payment.amount),
                'phone': phone_number,
                'status': 'pending',
                'next_step': 'Monitor payment status using verify_payment endpoint'
            }, status=status.HTTP_201_CREATED)
        else:
            logger.error(f"Failed to initiate Mobile Money payment for payment {payment.id}")
            return Response({
                'error': 'Failed to initiate payment with FlexPaie',
                'details': response_data.get('message') if response_data else 'Unknown error'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @extend_schema(
        tags=['FlexPaie Payments'],
        summary='Initiate Card payment',
        description='Initiate a Card payment via FlexPaie gateway. Requires email address.',
        request=InitiateFlexPayPaymentSerializer,
        responses={201: None}
    )
    @action(detail=False, methods=['post'])
    def initiate_card_payment(self, request):
        """
        Initiate a Card payment via FlexPaie
        
        POST /api/payments/flexpay/initiate_card_payment/
        {
            "payment_id": 1,
            "email": "customer@example.com",
            "full_name": "John Doe"
        }
        """
        serializer = InitiateFlexPayPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_id = serializer.validated_data.get('payment_id')
        email = serializer.validated_data.get('email')
        
        try:
            payment = self.get_queryset().get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not email:
            return Response(
                {'error': 'Email is required for Card payment'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if payment.status != 'PENDING':
            return Response(
                {'error': f'Payment already {payment.status.lower()}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get customer name
        full_name = "WEWA Customer"
        if payment.ride and payment.ride.customer:
            full_name = payment.ride.customer.user.get_full_name() or "WEWA Customer"
        elif payment.delivery and payment.delivery.customer:
            full_name = payment.delivery.customer.user.get_full_name() or "WEWA Customer"
        
        # Initiate FlexPaie payment
        gateway = get_flexpay_gateway()
        success, order_id, response_data = gateway.initiate_card_payment(
            amount=payment.amount,
            email=email,
            transaction_id=f"WEWA-{payment.id}",
            full_name=full_name,
            description=f"WEWA Payment #{payment.id}"
        )
        
        if success:
            # Update payment with FlexPaie info
            payment.payment_gateway = 'flexpay'
            payment.flexpay_order_id = order_id
            payment.flexpay_status = 'pending'
            payment.flexpay_response = response_data
            payment.save()
            
            logger.info(f"Card payment initiated: {order_id} for payment {payment.id}")
            
            return Response({
                'success': True,
                'message': 'Card payment initiated',
                'order_id': order_id,
                'payment_id': payment.id,
                'amount': float(payment.amount),
                'email': email,
                'payment_url': response_data.get('payment_url'),
                'status': 'pending',
                'next_step': 'Redirect customer to payment_url or verify using verify_payment endpoint'
            }, status=status.HTTP_201_CREATED)
        else:
            logger.error(f"Failed to initiate Card payment for payment {payment.id}")
            return Response({
                'error': 'Failed to initiate payment with FlexPaie',
                'details': response_data.get('message') if response_data else 'Unknown error'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @extend_schema(
        tags=['FlexPaie Payments'],
        summary='Verify FlexPaie payment status',
        description='Verify the status of a payment with FlexPaie gateway using the payment ID.',
        request=FlexPayTransactionVerificationSerializer,
        responses={200: None}
    )
    @action(detail=False, methods=['post'])
    def verify_payment(self, request):
        """
        Verify the status of a FlexPaie payment
        
        POST /api/payments/flexpay/verify_payment/
        {
            "payment_id": 1
        }
        """
        payment_id = request.data.get('payment_id')
        
        if not payment_id:
            return Response(
                {'error': 'payment_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            payment = self.get_queryset().get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not payment.flexpay_order_id:
            return Response({
                'error': 'This payment has no FlexPaie order associated',
                'payment_id': payment.id
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify with FlexPaie
        gateway = get_flexpay_gateway()
        success, flexpay_status, response_data = gateway.verify_transaction(payment.flexpay_order_id)
        
        if success:
            # Update payment status
            payment.last_flexpay_check = timezone.now()
            payment.flexpay_status = flexpay_status
            payment.flexpay_response = response_data
            
            # Map FlexPaie status to WEWA status
            if flexpay_status == 'completed':
                payment.status = 'COMPLETED'
                payment.payment_date = timezone.now()
            elif flexpay_status == 'failed':
                payment.status = 'FAILED'
            elif flexpay_status == 'cancelled':
                payment.status = 'FAILED'
            
            payment.save()
            
            logger.info(f"Payment {payment.id} verified with FlexPaie: {flexpay_status}")
            
            # Only return 200 OK if payment is completed
            if flexpay_status == 'completed':
                return Response({
                    'success': True,
                    'payment_id': payment.id,
                    'status': 'completed',
                    'amount': float(payment.amount),
                    'currency': 'CDF'
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'success': False,
                    'payment_id': payment.id,
                    'status': flexpay_status,
                    'amount': float(payment.amount),
                    'currency': 'CDF',
                    'message': f'Payment status: {flexpay_status}'
                }, status=status.HTTP_200_OK)
        else:
            logger.error(f"Failed to verify payment {payment.id} with FlexPaie")
            return Response({
                'error': 'Failed to verify payment status',
                'details': 'Could not reach FlexPaie API'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @extend_schema(
        tags=['FlexPaie Payments'],
        summary='Refund a payment',
        description='Process a refund for a completed FlexPaie payment. Requires payment_id and optional amount/reason.',
        request=FlexPayRefundSerializer,
        responses={200: None}
    )
    @action(detail=False, methods=['post'])
    def refund(self, request):
        """
        Refund a completed FlexPaie payment
        
        POST /api/payments/flexpay/refund/
        {
            "payment_id": 1,
            "amount": 100.00,
            "reason": "Customer requested refund"
        }
        """
        payment_id = request.data.get('payment_id')
        amount = request.data.get('amount')
        reason = request.data.get('reason', 'Customer requested refund')
        
        if not payment_id:
            return Response(
                {'error': 'payment_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            payment = self.get_queryset().get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not payment.flexpay_order_id:
            return Response({
                'error': 'This payment has no FlexPaie order associated'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if payment.status != 'COMPLETED':
            return Response({
                'error': f'Can only refund completed payments (current: {payment.status})'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Process refund
        gateway = get_flexpay_gateway()
        success, refund_id, response_data = gateway.refund_transaction(
            order_number=payment.flexpay_order_id,
            amount=amount,
            reason=reason
        )
        
        if success:
            # Update payment status
            payment.status = 'REFUNDED'
            payment.flexpay_response = response_data
            payment.save()
            
            logger.info(f"Payment {payment.id} refunded: {refund_id}")
            
            return Response({
                'success': True,
                'payment_id': payment.id,
                'refund_id': refund_id,
                'amount_refunded': float(amount) if amount else float(payment.amount),
                'currency': 'CDF'
            }, status=status.HTTP_200_OK)
        else:
            logger.error(f"Failed to refund payment {payment.id}")
            return Response({
                'error': 'Failed to process refund',
                'details': response_data.get('message') if response_data else 'Unknown error'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @extend_schema(
        tags=['FlexPaie Payments'],
        summary='Get FlexPaie gateway info',
        description='Returns merchant configuration info from the FlexPaie gateway.',
        responses={200: None}
    )
    @action(detail=False, methods=['get'])
    def gateway_info(self, request):
        """Get FlexPaie gateway configuration info"""
        gateway = get_flexpay_gateway()
        return Response(gateway.get_merchant_info())
