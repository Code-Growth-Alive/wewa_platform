"""
Mobile Notification Views for WEWA Platform
Driver arrival and payment confirmation notifications
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django_q.tasks import async_task
import logging

from rides.models import Ride
from notifications.tasks import send_ride_notifications

logger = logging.getLogger(__name__)


class MobileDriverArrivedView(APIView):
    """
    Mobile endpoint for driver to notify arrival at pickup location
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        tags=['Mobile Rides'],
        summary='Notify driver arrival at pickup',
        description='''
        Driver notifies that they have arrived at the pickup location.
        This sends a notification to the customer.
        
        Required:
        - User must be a driver
        - Ride must be assigned to the driver
        - Ride status must be ACCEPTED
        ''',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'ride_id': {
                        'type': 'integer',
                        'description': 'ID of the ride'
                    }
                },
                'required': ['ride_id']
            }
        },
        responses={
            200: OpenApiResponse(
                description='Arrival notification sent successfully',
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'ride_id': {'type': 'integer'},
                        'status': {'type': 'string'}
                    }
                }
            ),
            400: OpenApiResponse(description='Invalid request'),
            403: OpenApiResponse(description='Not authorized - not a driver or not assigned to ride'),
            404: OpenApiResponse(description='Ride not found'),
        },
        examples=[
            OpenApiExample(
                'Request',
                value={'ride_id': 123},
                request_only=True
            ),
            OpenApiExample(
                'Success Response',
                value={
                    'message': 'Customer notified of your arrival',
                    'ride_id': 123,
                    'status': 'ACCEPTED'
                },
                response_only=True
            ),
        ]
    )
    def post(self, request):
        """Driver notifies arrival at pickup location"""
        user = request.user
        
        # Check if user is a driver
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can notify arrival'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = user.driver_profile
        except Exception:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        ride_id = request.data.get('ride_id')
        if not ride_id:
            return Response(
                {'error': 'ride_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            ride = Ride.objects.get(id=ride_id)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Ride not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verify driver is assigned to this ride
        if ride.driver_id != driver.id:
            return Response(
                {'error': 'You are not assigned to this ride'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check ride status
        if ride.status not in ['ACCEPTED', 'PENDING']:
            return Response(
                {'error': f'Cannot notify arrival for ride with status: {ride.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Send notification to customer
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'driver_arrived')
        
        logger.info(f"Driver {driver.id} notified arrival for ride {ride.id}")
        
        return Response({
            'message': 'Customer notified of your arrival',
            'ride_id': ride.id,
            'status': ride.status
        }, status=status.HTTP_200_OK)


class MobilePaymentConfirmView(APIView):
    """
    Mobile endpoint for customer to confirm payment
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        tags=['Mobile Payments'],
        summary='Confirm payment for completed ride',
        description='''
        Customer confirms that payment has been made for a completed ride.
        This sends a notification to the driver.
        
        Required:
        - User must be a customer
        - Ride must belong to the customer
        - Ride status must be COMPLETED
        ''',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'ride_id': {
                        'type': 'integer',
                        'description': 'ID of the ride'
                    },
                    'payment_method': {
                        'type': 'string',
                        'enum': ['CASH', 'MOBILE_MONEY', 'CARD'],
                        'description': 'Payment method used'
                    },
                    'amount': {
                        'type': 'number',
                        'description': 'Amount paid'
                    }
                },
                'required': ['ride_id', 'payment_method', 'amount']
            }
        },
        responses={
            200: OpenApiResponse(
                description='Payment confirmation sent successfully',
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'ride_id': {'type': 'integer'},
                        'payment_confirmed': {'type': 'boolean'}
                    }
                }
            ),
            400: OpenApiResponse(description='Invalid request'),
            403: OpenApiResponse(description='Not authorized - not the customer'),
            404: OpenApiResponse(description='Ride not found'),
        },
        examples=[
            OpenApiExample(
                'Request',
                value={
                    'ride_id': 123,
                    'payment_method': 'MOBILE_MONEY',
                    'amount': 7500
                },
                request_only=True
            ),
            OpenApiExample(
                'Success Response',
                value={
                    'message': 'Payment confirmation sent to driver',
                    'ride_id': 123,
                    'payment_confirmed': True
                },
                response_only=True
            ),
        ]
    )
    def post(self, request):
        """Customer confirms payment"""
        user = request.user
        
        # Check if user is a customer
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'Only customers can confirm payment'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
        except Exception:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        ride_id = request.data.get('ride_id')
        payment_method = request.data.get('payment_method')
        amount = request.data.get('amount')
        
        if not all([ride_id, payment_method, amount]):
            return Response(
                {'error': 'ride_id, payment_method, and amount are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            ride = Ride.objects.get(id=ride_id)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Ride not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verify customer owns this ride
        if ride.customer_id != customer.id:
            return Response(
                {'error': 'This is not your ride'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check ride status
        if ride.status != 'COMPLETED':
            return Response(
                {'error': f'Cannot confirm payment for ride with status: {ride.status}. Ride must be COMPLETED first.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Send notification to driver
        async_task('notifications.tasks.send_ride_notificationsnd_ride_notifications', ride.id, 'payment_confirmed')
        
        logger.info(
            f"Customer {customer.id} confirmed payment for ride {ride.id}: "
            f"{payment_method}, {amount} CDF"
        )
        
        return Response({
            'message': 'Payment confirmation sent to driver',
            'ride_id': ride.id,
            'payment_confirmed': True
        }, status=status.HTTP_200_OK)
