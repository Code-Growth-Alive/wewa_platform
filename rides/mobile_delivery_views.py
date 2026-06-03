from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from django_q.tasks import async_task
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from notifications.tasks import send_delivery_notifications
from payments.models import Payment
from users.models import Customer, Driver

from .models import Delivery
from .serializers import DeliverySerializer


class MobileDeliveryCreateView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DeliverySerializer

    @extend_schema(
        tags=['Mobile Delivery'],
        summary='Create delivery request',
        responses={201: DeliverySerializer}
    )

    def post(self, request):
        if request.user.role != 'CUSTOMER':
            return Response({'error': 'Only customers can create deliveries'}, status=status.HTTP_403_FORBIDDEN)

        try:
            customer = request.user.customer_profile
        except Customer.DoesNotExist:
            return Response({'error': 'Customer profile not found'}, status=status.HTTP_404_NOT_FOUND)

        active_delivery = Delivery.objects.filter(
            customer=customer,
            status__in=['PENDING', 'ACCEPTED', 'PICKED_UP', 'IN_TRANSIT']
        ).first()
        if active_delivery:
            return Response({
                'error': 'Customer already has an active delivery',
                'active_delivery_id': active_delivery.id,
                'active_delivery_status': active_delivery.status
            }, status=status.HTTP_400_BAD_REQUEST)

        serializer = DeliverySerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        delivery = serializer.save(customer=customer)

        try:
            async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'requested')
        except Exception:
            pass

        return Response(DeliverySerializer(delivery, context={'request': request}).data, status=status.HTTP_201_CREATED)


class MobileDeliveryDetailView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DeliverySerializer

    @extend_schema(
        tags=['Mobile Delivery'],
        summary='Get delivery details',
        responses={200: DeliverySerializer}
    )

    def get_delivery(self, request, delivery_id):
        try:
            delivery = Delivery.objects.select_related(
                'customer__user', 'driver__user', 'pickup_point', 'delivery_point'
            ).get(id=delivery_id)
        except Delivery.DoesNotExist:
            return None, Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        allowed = (
            user.role == 'ADMIN'
            or delivery.customer.user_id == user.id
            or (delivery.driver and delivery.driver.user_id == user.id)
            or (user.role == 'DRIVER' and delivery.status == 'PENDING')
        )
        if not allowed:
            return None, Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        return delivery, None

    def get(self, request, delivery_id):
        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error
        return Response(DeliverySerializer(delivery, context={'request': request}).data)


class MobileDeliveryAcceptView(MobileDeliveryDetailView):
    serializer_class = DeliverySerializer

    def accept_delivery(self, request, delivery_id):
        if request.user.role != 'DRIVER':
            return Response({'error': 'Only drivers can accept deliveries'}, status=status.HTTP_403_FORBIDDEN)

        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error
        if delivery.status != 'PENDING':
            return Response({'error': 'Delivery is no longer pending'}, status=status.HTTP_409_CONFLICT)

        try:
            driver = request.user.driver_profile
        except Driver.DoesNotExist:
            return Response({'error': 'Driver profile not found'}, status=status.HTTP_404_NOT_FOUND)

        delivery.driver = driver
        delivery.status = 'ACCEPTED'
        delivery.accepted_time = timezone.now()
        delivery.save(update_fields=['driver', 'status', 'accepted_time', 'updated_at'])

        try:
            async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'accepted')
        except Exception:
            pass

        return Response({'message': 'Delivery accepted', 'delivery': DeliverySerializer(delivery).data})

    @extend_schema(
        operation_id='accept_delivery_create',
        tags=['Mobile Delivery'],
        summary='Accept a delivery request',
        description='Driver accepts a pending delivery request and becomes the assigned driver.',
        responses={200: OpenApiResponse(description='Delivery accepted')}
    )
    def post(self, request, delivery_id):
        return self.accept_delivery(request, delivery_id)

    @extend_schema(
        operation_id='accept_delivery_update',
        tags=['Mobile Delivery'],
        summary='Accept a delivery request',
        description='Driver accepts a pending delivery request and becomes the assigned driver.',
        responses={200: OpenApiResponse(description='Delivery accepted')}
    )
    def patch(self, request, delivery_id):
        return self.accept_delivery(request, delivery_id)


class MobileDeliveryConfirmPickupView(MobileDeliveryDetailView):
    serializer_class = DeliverySerializer

    def confirm_pickup(self, request, delivery_id):
        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error
        if delivery.customer.user_id != request.user.id:
            return Response({'error': 'Only the customer can confirm pickup'}, status=status.HTTP_403_FORBIDDEN)
        if delivery.status != 'ACCEPTED':
            return Response({'error': 'Delivery must be accepted before pickup confirmation'}, status=status.HTTP_409_CONFLICT)

        delivery.status = 'PICKED_UP'
        delivery.pickup_time = timezone.now()
        delivery.pickup_confirmed_by_customer = True
        delivery.save(update_fields=['status', 'pickup_time', 'pickup_confirmed_by_customer', 'updated_at'])

        try:
            async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'picked_up')
        except Exception:
            pass

        return Response({'message': 'Pickup confirmed', 'delivery': DeliverySerializer(delivery).data})

    @extend_schema(
        operation_id='confirm_pickup_create',
        tags=['Mobile Delivery'],
        summary='Confirm pickup by customer',
        description='Customer confirms the driver has picked up the package.',
        responses={200: OpenApiResponse(description='Pickup confirmed')}
    )
    def post(self, request, delivery_id):
        return self.confirm_pickup(request, delivery_id)

    @extend_schema(
        operation_id='confirm_pickup_update',
        tags=['Mobile Delivery'],
        summary='Confirm pickup by customer',
        description='Customer confirms the driver has picked up the package.',
        responses={200: OpenApiResponse(description='Pickup confirmed')}
    )
    def patch(self, request, delivery_id):
        return self.confirm_pickup(request, delivery_id)


class MobileDeliverySignalDepositView(MobileDeliveryDetailView):
    serializer_class = DeliverySerializer

    def signal_deposit(self, request, delivery_id):
        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error
        if not delivery.driver or delivery.driver.user_id != request.user.id:
            return Response({'error': 'Only the assigned driver can signal deposit'}, status=status.HTTP_403_FORBIDDEN)
        if delivery.status not in ['PICKED_UP', 'IN_TRANSIT']:
            return Response({'error': 'Delivery must be picked up before deposit'}, status=status.HTTP_409_CONFLICT)

        delivery.status = 'IN_TRANSIT'
        delivery.deposit_signaled_at = timezone.now()
        delivery.save(update_fields=['status', 'deposit_signaled_at', 'updated_at'])

        try:
            async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'delivered')
        except Exception:
            pass

        return Response({'message': 'Deposit signaled', 'delivery': DeliverySerializer(delivery).data})

    @extend_schema(
        operation_id='signal_deposit_create',
        tags=['Mobile Delivery'],
        summary='Signal deposit by driver',
        description='Driver signals that the deposit/payment has been received. Transitions delivery to IN_TRANSIT.',
        responses={200: OpenApiResponse(description='Deposit signaled')}
    )
    def post(self, request, delivery_id):
        return self.signal_deposit(request, delivery_id)

    @extend_schema(
        operation_id='signal_deposit_update',
        tags=['Mobile Delivery'],
        summary='Signal deposit by driver',
        description='Driver signals that the deposit/payment has been received. Transitions delivery to IN_TRANSIT.',
        responses={200: OpenApiResponse(description='Deposit signaled')}
    )
    def patch(self, request, delivery_id):
        return self.signal_deposit(request, delivery_id)


class MobileDeliveryConfirmDepositView(MobileDeliveryDetailView):
    serializer_class = DeliverySerializer

    def confirm_deposit(self, request, delivery_id):
        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error
        if delivery.customer.user_id != request.user.id:
            return Response({'error': 'Only the customer can confirm deposit'}, status=status.HTTP_403_FORBIDDEN)
        if delivery.status != 'IN_TRANSIT':
            return Response({'error': 'Driver must signal deposit before confirmation'}, status=status.HTTP_409_CONFLICT)

        delivery.status = 'DELIVERED'
        delivery.delivery_time = timezone.now()
        delivery.deposit_confirmed_by_customer = True
        delivery.save(update_fields=['status', 'delivery_time', 'deposit_confirmed_by_customer', 'updated_at'])

        payment, _ = Payment.objects.get_or_create(
            delivery=delivery,
            defaults={
                'amount': delivery.cost,
                'method': 'CASH',
                'status': 'PENDING',
                'payment_gateway': 'cash',
            }
        )

        try:
            async_task('notifications.tasks.send_delivery_notifications', delivery.id, 'delivered')
        except Exception:
            pass

        return Response({
            'message': 'Deposit confirmed',
            'delivery': DeliverySerializer(delivery).data,
            'payment_id': payment.id,
            'amount': str(payment.amount)
        })

    @extend_schema(
        operation_id='confirm_deposit_create',
        tags=['Mobile Delivery'],
        summary='Confirm deposit/delivery by customer',
        description='Customer confirms the deposit/payment and completes the delivery. Creates a payment record.',
        request={
            'application/json': {
                'schema': {
                    'type': 'object',
                    'properties': {
                        'payment_id': {'type': 'integer', 'description': 'ID of the payment to confirm'}
                    }
                },
                'example': {'payment_id': 1}
            }
        },
        examples=[
            OpenApiExample('Confirm Deposit', value={'payment_id': 1}, request_only=True)
        ],
        responses={200: OpenApiResponse(description='Deposit confirmed')}
    )
    def post(self, request, delivery_id):
        return self.confirm_deposit(request, delivery_id)

    @extend_schema(
        operation_id='confirm_deposit_update',
        tags=['Mobile Delivery'],
        summary='Confirm deposit/delivery by customer',
        description='Customer confirms the deposit/payment and completes the delivery. Creates a payment record.',
        request={
            'application/json': {
                'schema': {
                    'type': 'object',
                    'properties': {
                        'payment_id': {'type': 'integer', 'description': 'ID of the payment to confirm'}
                    }
                },
                'example': {'payment_id': 1}
            }
        },
        examples=[
            OpenApiExample('Confirm Deposit', value={'payment_id': 1}, request_only=True)
        ],
        responses={200: OpenApiResponse(description='Deposit confirmed')}
    )
    def patch(self, request, delivery_id):
        return self.confirm_deposit(request, delivery_id)


class MobileDeliveryTrackingView(MobileDeliveryDetailView):
    serializer_class = DeliverySerializer

    @extend_schema(
        tags=['Mobile Delivery'],
        summary='Get tracking details for delivery',
        responses={200: OpenApiResponse(description='Tracking info')}
    )
    def get(self, request, delivery_id):
        delivery, error = self.get_delivery(request, delivery_id)
        if error:
            return error

        driver = delivery.driver
        return Response({
            'delivery_id': delivery.id,
            'status': delivery.status,
            'pickup_confirmed_by_customer': delivery.pickup_confirmed_by_customer,
            'deposit_signaled_at': delivery.deposit_signaled_at,
            'deposit_confirmed_by_customer': delivery.deposit_confirmed_by_customer,
            'driver': {
                'id': driver.id,
                'name': driver.user.username,
                'latitude': str(driver.current_latitude) if driver.current_latitude is not None else None,
                'longitude': str(driver.current_longitude) if driver.current_longitude is not None else None,
            } if driver else None,
        })
