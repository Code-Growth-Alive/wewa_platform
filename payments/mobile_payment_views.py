from decimal import Decimal
from uuid import uuid4

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django_q.tasks import async_task

from rides.models import Delivery, Ride

from .flexpay_gateway import get_flexpay_gateway
from .models import Payment
from drf_spectacular.utils import extend_schema, OpenApiResponse
from payments.serializers import PaymentCreateSerializer, PaymentSerializer, FlexPayPaymentRequestSerializer


def _payment_receipt(payment):
    return {
        'payment_id': payment.id,
        'transaction_id': payment.transaction_id,
        'amount': str(payment.amount),
        'method': payment.method,
        'status': payment.status,
        'payment_gateway': payment.payment_gateway,
        'flexpay_order_id': payment.flexpay_order_id,
        'flexpay_status': payment.flexpay_status,
        'paid_at': payment.payment_date,
        'ride_id': payment.ride_id,
        'delivery_id': payment.delivery_id,
    }


class MobilePaymentCreateView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentCreateSerializer

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Create a payment',
        description='Create a payment for a ride or delivery. Amount is auto-calculated. For cash, driver must confirm later. For mobile money, use /payments/pay to initiate FlexPay.',
        request=PaymentCreateSerializer,
        responses={201: PaymentSerializer}
    )
    def post(self, request):
        if request.user.role != 'CUSTOMER':
            return Response(
                {'error': 'Only customers can initiate payments'},
                status=status.HTTP_403_FORBIDDEN
            )

        method = request.data.get('method')
        if method not in ['CASH', 'MOBILE_MONEY']:
            return Response(
                {'error': 'method must be CASH or MOBILE_MONEY'},
                status=status.HTTP_400_BAD_REQUEST
            )

        ride_id = request.data.get('ride_id')
        delivery_id = request.data.get('delivery_id')
        if bool(ride_id) == bool(delivery_id):
            return Response(
                {'error': 'Provide exactly one of ride_id or delivery_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        ride = None
        delivery = None
        try:
            customer = request.user.customer_profile
            if ride_id:
                ride = Ride.objects.select_related('driver__user').get(id=ride_id, customer=customer)
                amount = ride.final_price or ride.estimated_price
            else:
                delivery = Delivery.objects.select_related('driver__user').get(id=delivery_id, customer=customer)
                amount = delivery.cost
        except (Ride.DoesNotExist, Delivery.DoesNotExist):
            return Response(
                {'error': 'Ride or delivery not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        driver = ride.driver if ride else delivery.driver
        if not driver:
            return Response(
                {'error': 'A driver must be assigned before payment'},
                status=status.HTTP_409_CONFLICT
            )

        with transaction.atomic():
            payment, created = Payment.objects.get_or_create(
                ride=ride,
                delivery=delivery,
                defaults={
                    'amount': amount or Decimal('0'),
                    'method': method,
                    'status': 'PENDING',
                    'transaction_id': f"WEWA-{uuid4().hex[:16].upper()}",
                    'payment_gateway': 'cash' if method == 'CASH' else 'flexpay',
                }
            )

            if not created:
                if payment.status == 'COMPLETED':
                    return Response(
                        {'message': 'Payment already completed', 'receipt': _payment_receipt(payment)},
                        status=status.HTTP_200_OK
                    )
                payment.method = method
                payment.amount = amount or payment.amount
                payment.payment_gateway = 'cash' if method == 'CASH' else 'flexpay'
                payment.status = 'PENDING'
                payment.transaction_id = payment.transaction_id or f"WEWA-{uuid4().hex[:16].upper()}"
                payment.save()

        try:
            async_task(
                'notifications.tasks.send_notification_async',
                driver.user.id,
                'PAYMENT',
                'Paiement course',
                f'Paiement {payment.method} de {payment.amount} CDF initié, en attente.'
            )
        except Exception:
            pass

        return Response(
            {
                'message': 'Payment created. Use /payments/pay to complete mobile money or driver to confirm cash.',
                'payment': _payment_receipt(payment),
            },
            status=status.HTTP_201_CREATED
        )


class MobilePayWithFlexPayView(APIView):
    permission_classes = [IsAuthenticated]

    serializer_class = FlexPayPaymentRequestSerializer

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Pay with FlexPay mobile money',
        description='Initiate FlexPay mobile money payment for a pending MOBILE_MONEY payment. Takes payment_id and phone_number.',
        request=FlexPayPaymentRequestSerializer,
        responses={200: PaymentSerializer}
    )
    def post(self, request):
        if request.user.role != 'CUSTOMER':
            return Response(
                {'error': 'Only customers can pay'},
                status=status.HTTP_403_FORBIDDEN
            )

        payment_id = request.data.get('payment_id')
        phone_number = request.data.get('phone_number')

        if not payment_id:
            return Response(
                {'error': 'payment_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not phone_number:
            return Response(
                {'error': 'phone_number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            customer = request.user.customer_profile
            payment = Payment.objects.select_related(
                'ride__driver__user', 'delivery__driver__user'
            ).get(id=payment_id)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        own_ride = payment.ride and payment.ride.customer == customer
        own_delivery = payment.delivery and payment.delivery.customer == customer
        if not own_ride and not own_delivery:
            return Response(
                {'error': 'This payment does not belong to you'},
                status=status.HTTP_403_FORBIDDEN
            )

        if payment.method != 'MOBILE_MONEY':
            return Response(
                {'error': 'Only MOBILE_MONEY payments can be paid via FlexPay'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if payment.status != 'PENDING':
            return Response(
                {'error': f'Payment already {payment.status.lower()}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        gateway = get_flexpay_gateway()
        success, order_id, response_data = gateway.initiate_mobile_money_payment(
            amount=payment.amount,
            phone_number=phone_number,
            transaction_id=payment.transaction_id or f"WEWA-{payment.id}",
            description=f"WEWA Payment #{payment.id}"
        )

        if not success:
            payment.status = 'FAILED'
            payment.flexpay_response = response_data
            payment.save(update_fields=['status', 'flexpay_response', 'updated_at'])
            return Response(
                {'error': 'Mobile Money payment failed', 'details': response_data},
                status=status.HTTP_400_BAD_REQUEST
            )

        payment.status = 'COMPLETED'
        payment.payment_gateway = 'flexpay'
        payment.flexpay_order_id = order_id
        payment.flexpay_status = 'completed'
        payment.flexpay_response = response_data
        payment.payment_date = timezone.now()
        payment.save()

        customer_user = request.user
        driver = payment.ride.driver if payment.ride else payment.delivery.driver

        async_task(
            'notifications.tasks.send_notification_async',
            customer_user.id,
            'PAYMENT_RECEIVED',
            'Paiement confirmé',
            f'Votre paiement mobile money de {payment.amount} CDF a été confirmé.',
            ride_id=getattr(payment.ride, 'id', None),
            delivery_id=getattr(payment.delivery, 'id', None),
        )

        if driver:
            async_task(
                'notifications.tasks.send_notification_async',
                driver.user.id,
                'PAYMENT_RECEIVED',
                'Paiement reçu',
                f'Paiement mobile money de {payment.amount} CDF reçu.',
                ride_id=getattr(payment.ride, 'id', None),
                delivery_id=getattr(payment.delivery, 'id', None),
            )

        return Response(
            {
                'message': 'Mobile Money payment completed successfully.',
                'receipt': _payment_receipt(payment),
            },
            status=status.HTTP_200_OK
        )


class MobileCashPaymentConfirmView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentSerializer

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Confirm a cash payment',
        request=None,
        responses={200: PaymentSerializer}
    )
    def patch(self, request, payment_id):
        if request.user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can confirm cash payments'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            driver = request.user.driver_profile
            payment = Payment.objects.select_related(
                'ride__customer__user',
                'delivery__customer__user'
            ).get(id=payment_id, method='CASH')
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Cash payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        payment_driver = payment.ride.driver if payment.ride else payment.delivery.driver
        if payment_driver_id := getattr(payment_driver, 'id', None):
            if payment_driver_id != driver.id:
                return Response(
                    {'error': 'Only the assigned driver can confirm this payment'},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            return Response(
                {'error': 'Payment has no assigned driver'},
                status=status.HTTP_409_CONFLICT
            )

        if payment.status == 'COMPLETED':
            return Response(
                {'message': 'Payment already confirmed', 'receipt': _payment_receipt(payment)},
                status=status.HTTP_200_OK
            )

        payment.status = 'COMPLETED'
        payment.payment_date = timezone.now()
        payment.save(update_fields=['status', 'payment_date', 'updated_at'])

        customer_user = payment.ride.customer.user if payment.ride else payment.delivery.customer.user

        async_task(
            'notifications.tasks.send_notification_async',
            customer_user.id,
            'PAYMENT_CONFIRMED',
            'Paiement confirmé',
            f'Votre paiement cash de {payment.amount} CDF a été confirmé.',
            ride_id=getattr(payment.ride, 'id', None),
            delivery_id=getattr(payment.delivery, 'id', None),
        )

        async_task(
            'notifications.tasks.send_notification_async',
            driver.user.id,
            'PAYMENT_CONFIRMED',
            'Paiement confirmé',
            f'Paiement cash de {payment.amount} CDF confirmé.',
            ride_id=getattr(payment.ride, 'id', None),
            delivery_id=getattr(payment.delivery, 'id', None),
        )

        return Response(
            {'message': 'Cash payment confirmed', 'receipt': _payment_receipt(payment)},
            status=status.HTTP_200_OK
        )


class MobileRidePaymentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ride_id):
        user = request.user

        try:
            ride = Ride.objects.select_related(
                'customer__user', 'driver__user'
            ).get(id=ride_id)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Course non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )

        has_permission = False
        if user.role == 'ADMIN':
            has_permission = True
        elif user.role == 'CUSTOMER':
            has_permission = ride.customer and ride.customer.user == user
        elif user.role == 'DRIVER':
            has_permission = ride.driver is not None and ride.driver.user == user

        if not has_permission:
            return Response(
                {'error': 'Vous n\'avez pas accès aux paiements de cette course'},
                status=status.HTTP_403_FORBIDDEN
            )

        payments = Payment.objects.filter(ride=ride)
        if payments.exists():
            payment = payments.first()
            return Response({
                'is_paid': payment.status == 'COMPLETED',
                'payment': _payment_receipt(payment)
            })
        return Response({
            'is_paid': False,
            'payment': None
        })


class MobilePaymentListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Payment'],
        summary='List payments for current user',
        description='Returns paginated payment history for the authenticated user (customer, driver, or admin).',
    )
    def get(self, request):
        user = request.user
        if user.role == 'CUSTOMER':
            payments = Payment.objects.filter(ride__customer__user=user).select_related('ride')
        elif user.role == 'DRIVER':
            payments = Payment.objects.filter(
                ride__driver__user=user
            ).select_related('ride')
        elif user.role == 'ADMIN':
            payments = Payment.objects.all().select_related('ride')
        else:
            payments = Payment.objects.none()

        payments = payments.order_by('-created_at')

        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        start = (page - 1) * page_size
        end = start + page_size
        total = payments.count()

        return Response({
            'count': total,
            'page': page,
            'page_size': page_size,
            'results': [_payment_receipt(p) for p in payments[start:end]],
        })


class MobilePaymentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Get payment details',
        description='Returns payment details for a given payment ID.',
    )
    def get(self, request, payment_id):
        user = request.user
        try:
            payment = Payment.objects.select_related('ride__customer__user', 'ride__driver__user').get(id=payment_id)
        except Payment.DoesNotExist:
            return Response({'error': 'Paiement non trouvé'}, status=status.HTTP_404_NOT_FOUND)

        has_permission = False
        if user.role == 'ADMIN':
            has_permission = True
        elif user.role == 'CUSTOMER' and payment.ride and payment.ride.customer.user == user:
            has_permission = True
        elif user.role == 'DRIVER' and payment.ride and payment.ride.driver and payment.ride.driver.user == user:
            has_permission = True

        if not has_permission:
            return Response({'error': 'Accès non autorisé'}, status=status.HTTP_403_FORBIDDEN)

        return Response(_payment_receipt(payment))

class MobilePaymentMethodsView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Get available payment methods',
        description='Returns the list of available payment methods for the mobile app.',
    )
    def get(self, request):
        return Response({
            'payment_methods': [
                {'method': 'CASH', 'description': 'Pay the driver in cash. Driver must confirm receipt.'},
                {'method': 'MOBILE_MONEY', 'description': 'Pay via mobile money using FlexPay.'},
            ]
        })


class MobilePaymentMethodPatchView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Payment'],
        summary='Update payment method',
        description='Allows a customer to update the payment method for a pending payment. Cannot change method once payment is completed or failed.',
    )
    def patch(self, request, payment_id):
        if request.user.role != 'CUSTOMER':
            return Response({'error': 'Only customers can update payment methods'}, status=status.HTTP_403_FORBIDDEN)

        new_method = request.data.get('method')
        if new_method not in ['CASH', 'MOBILE_MONEY']:
            return Response({'error': 'method must be CASH or MOBILE_MONEY'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            customer = request.user.customer_profile
            payment = Payment.objects.select_related('ride__customer__user', 'delivery__customer__user').get(id=payment_id)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception:
            return Response({'error': 'Customer profile not found'}, status=status.HTTP_404_NOT_FOUND)

        own_ride = payment.ride and payment.ride.customer == customer
        own_delivery = payment.delivery and payment.delivery.customer == customer
        if not own_ride and not own_delivery:
            return Response({'error': 'This payment does not belong to you'}, status=status.HTTP_403_FORBIDDEN)

        if payment.status != 'PENDING':
            return Response({'error': f'Payment already {payment.status.lower()}'}, status=status.HTTP_400_BAD_REQUEST)

        payment.method = new_method
        payment.payment_gateway = 'cash' if new_method == 'CASH' else 'flexpay'
        payment.save(update_fields=['method', 'payment_gateway', 'updated_at'])

        return Response({'message': 'Payment method updated', 'receipt': _payment_receipt(payment)}, status=status.HTTP_200_OK)