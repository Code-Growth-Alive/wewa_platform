"""
Mobile Location Tracking API Views for WEWA Platform
Real-time location tracking for drivers and rides
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from decimal import Decimal

from users.models import Driver, Customer
from users.serializers import UpdateLocationSerializer
from rides.models import Ride
import logging

logger = logging.getLogger(__name__)


class MobileLocationUpdateView(APIView):
    """Update driver's current location"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Tracking'],
        summary='Update driver location',
        description='Update driver\'s current GPS location. Driver only.',
        request=UpdateLocationSerializer,
        examples=[
            OpenApiExample(
                'Update Location',
                value={
                    "latitude": -4.321,
                    "longitude": 15.307
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Location updated successfully'),
            403: OpenApiResponse(description='Only drivers can update location'),
            404: OpenApiResponse(description='Driver profile not found')
        }
    )
    def post(self, request):
        user = request.user
        
        # Only drivers can update location
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can update location'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validate data
        serializer = UpdateLocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            driver = user.driver_profile
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Update location
        driver.current_latitude = serializer.validated_data['latitude']
        driver.current_longitude = serializer.validated_data['longitude']
        driver.save(update_fields=['current_latitude', 'current_longitude', 'updated_at'])
        
        logger.info(f"Driver {driver.id} location updated: {driver.current_latitude}, {driver.current_longitude}")
        
        return Response({
            'message': 'Location updated successfully',
            'location': {
                'latitude': str(driver.current_latitude),
                'longitude': str(driver.current_longitude),
                'driver_id': driver.id
            }
        })


class MobileDriverLocationView(APIView):
    """Get driver's current location"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Tracking'],
        summary='Get driver location',
        description='Get driver\'s current GPS location. Available to customers with active rides and admins.',
        responses={
            200: OpenApiResponse(
                description='Driver location retrieved',
                response={
                    'type': 'object',
                    'properties': {
                        'driver_id': {'type': 'integer'},
                        'location': {
                            'type': 'object',
                            'properties': {
                                'latitude': {'type': 'string'},
                                'longitude': {'type': 'string'}
                            }
                        },
                        'is_available': {'type': 'boolean'},
                        'driver_name': {'type': 'string'},
                        'driver_phone': {'type': 'string'}
                    }
                }
            ),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Driver not found')
        }
    )
    def get(self, request, driver_id):
        user = request.user
        
        try:
            driver = Driver.objects.select_related('user').get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        can_view = False
        
        if user.role == 'ADMIN':
            can_view = True
        elif user.role == 'CUSTOMER':
            # Customer can view driver location if they have an active ride with this driver
            try:
                customer = user.customer_profile
                has_active_ride = Ride.objects.filter(
                    customer=customer,
                    driver=driver,
                    status__in=['ACCEPTED', 'IN_PROGRESS']
                ).exists()
                can_view = has_active_ride
            except Customer.DoesNotExist:
                can_view = False
        elif user.role == 'DRIVER' and driver.user == user:
            # Driver can view their own location
            can_view = True
        
        if not can_view:
            return Response(
                {'error': 'You do not have permission to view this driver\'s location'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if location is available
        if not driver.current_latitude or not driver.current_longitude:
            return Response(
                {'error': 'Driver location not available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response({
            'driver_id': driver.id,
            'location': {
                'latitude': str(driver.current_latitude),
                'longitude': str(driver.current_longitude)
            },
            'is_available': driver.is_available,
            'driver_name': driver.user.username,
            'driver_phone': driver.user.phone,
            'last_updated': driver.user.updated_at
        })


class MobileRideLocationView(APIView):
    """Get location data for a ride (pickup, destination, driver location)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Tracking'],
        summary='Get ride location data',
        description='Get location data for a ride including pickup, destination, and current driver location',
        responses={
            200: OpenApiResponse(
                description='Ride location data',
                response={
                    'type': 'object',
                    'properties': {
                        'ride_id': {'type': 'integer'},
                        'status': {'type': 'string'},
                        'pickup_location': {
                            'type': 'object',
                            'properties': {
                                'latitude': {'type': 'string'},
                                'longitude': {'type': 'string'},
                                'address': {'type': 'string'}
                            }
                        },
                        'destination': {
                            'type': 'object',
                            'properties': {
                                'latitude': {'type': 'string'},
                                'longitude': {'type': 'string'},
                                'address': {'type': 'string'}
                            }
                        },
                        'driver_location': {
                            'type': 'object',
                            'properties': {
                                'latitude': {'type': 'string'},
                                'longitude': {'type': 'string'}
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Ride not found')
        }
    )
    def get(self, request, ride_id):
        user = request.user
        
        try:
            ride = Ride.objects.select_related(
                'customer__user',
                'driver__user',
                'pickup_location',
                'destination'
            ).get(id=ride_id)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Ride not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        can_view = False
        
        if user.role == 'ADMIN':
            can_view = True
        elif user.role == 'CUSTOMER' and ride.customer.user == user:
            can_view = True
        elif user.role == 'DRIVER' and ride.driver and ride.driver.user == user:
            can_view = True
        
        if not can_view:
            return Response(
                {'error': 'You do not have permission to view this ride\'s location'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Prepare response data
        response_data = {
            'ride_id': ride.id,
            'status': ride.status,
            'pickup_location': {
                'latitude': str(ride.pickup_location.latitude),
                'longitude': str(ride.pickup_location.longitude),
                'address': ride.pickup_location.address or ''
            },
            'destination': {
                'latitude': str(ride.destination.latitude),
                'longitude': str(ride.destination.longitude),
                'address': ride.destination.address or ''
            },
            'driver_location': None
        }
        
        # Add driver location if available and ride is active
        if ride.driver and ride.status in ['ACCEPTED', 'IN_PROGRESS']:
            if ride.driver.current_latitude and ride.driver.current_longitude:
                response_data['driver_location'] = {
                    'latitude': str(ride.driver.current_latitude),
                    'longitude': str(ride.driver.current_longitude)
                }
                response_data['driver_info'] = {
                    'id': ride.driver.id,
                    'name': ride.driver.user.username,
                    'phone': ride.driver.user.phone,
                    'rating': str(ride.driver.rating)
                }
        
        return Response(response_data)
