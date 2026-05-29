"""
Mobile Location Tracking API Views for WEWA Platform
Real-time location tracking for drivers and rides
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample, OpenApiParameter
from decimal import Decimal
from django.utils import timezone
from django.core.cache import cache

from users.models import Driver, Customer
from users.serializers import UpdateLocationSerializer
from rides.models import Ride
import logging

logger = logging.getLogger(__name__)


class MobileLocationUpdateView(APIView):
    """
    Update driver's current location with enhanced tracking
    Supports batch updates and location history
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Tracking'],
        summary='Update driver location',
        description='''
        Update driver's current GPS location with optional metadata.
        
        **Features:**
        - Validates GPS coordinates
        - Warns if location is outside DRC bounds
        - Stores location in database
        - Caches location for quick retrieval (5 minutes)
        - Updates timestamp
        - Supports optional metadata (speed, heading, altitude)
        
        **Usage:**
        - Call this endpoint every 10-30 seconds while driver is available
        - Include speed and heading when available for better tracking
        - Accuracy helps filter out GPS errors
        
        **Requirements:**
        - User must be a driver
        - Latitude: -90 to 90
        - Longitude: -180 to 180
        ''',
        request=UpdateLocationSerializer,
        examples=[
            OpenApiExample(
                'Basic Update',
                value={
                    "latitude": -4.3276,
                    "longitude": 15.3136
                },
                request_only=True
            ),
            OpenApiExample(
                'Full Update with Metadata',
                value={
                    "latitude": -4.3276,
                    "longitude": 15.3136,
                    "altitude": 315.5,
                    "heading": 45.0,
                    "speed": 35.2,
                    "accuracy": 15.0
                },
                request_only=True
            ),
            OpenApiExample(
                'Success Response',
                value={
                    'message': 'Location updated successfully',
                    'location': {
                        'latitude': '-4.32760000',
                        'longitude': '15.31360000',
                        'altitude': '315.50',
                        'heading': '45.00',
                        'speed': '35.20',
                        'accuracy': '15.00',
                        'driver_id': 5
                    },
                    'timestamp': '2026-03-06T14:30:00Z',
                    'is_available': True
                },
                response_only=True
            )
        ],
        responses={
            200: OpenApiResponse(
                description='Location updated successfully',
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'location': {
                            'type': 'object',
                            'properties': {
                                'latitude': {'type': 'string'},
                                'longitude': {'type': 'string'},
                                'altitude': {'type': 'string', 'nullable': True},
                                'heading': {'type': 'string', 'nullable': True},
                                'speed': {'type': 'string', 'nullable': True},
                                'accuracy': {'type': 'string', 'nullable': True},
                                'driver_id': {'type': 'integer'}
                            }
                        },
                        'timestamp': {'type': 'string', 'format': 'date-time'},
                        'is_available': {'type': 'boolean'}
                    }
                }
            ),
            400: OpenApiResponse(description='Invalid coordinates'),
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
        if not serializer.is_valid():
            return Response(
                {
                    'error': 'Invalid location data',
                    'details': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = user.driver_profile
        except Driver.DoesNotExist:
            return Response(
                {'error': 'Driver profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        validated_data = serializer.validated_data
        
        # Update core location
        driver.current_latitude = validated_data['latitude']
        driver.current_longitude = validated_data['longitude']
        driver.save(update_fields=['current_latitude', 'current_longitude'])
        
        # Cache location for quick retrieval (5 minutes)
        cache_key = f'driver_location_{driver.id}'
        location_data = {
            'latitude': str(driver.current_latitude),
            'longitude': str(driver.current_longitude),
            'altitude': str(validated_data.get('altitude')) if validated_data.get('altitude') else None,
            'heading': str(validated_data.get('heading')) if validated_data.get('heading') else None,
            'speed': str(validated_data.get('speed')) if validated_data.get('speed') else None,
            'accuracy': str(validated_data.get('accuracy')) if validated_data.get('accuracy') else None,
            'driver_id': driver.id,
            'is_available': driver.is_available,
            'timestamp': timezone.now().isoformat()
        }
        cache.set(cache_key, location_data, timeout=300)  # 5 minutes
        
        # Log with metadata
        log_message = (
            f"Driver {driver.id} ({user.phone}) location updated: "
            f"{driver.current_latitude}, {driver.current_longitude}"
        )
        if validated_data.get('speed'):
            log_message += f", speed: {validated_data.get('speed')}km/h"
        if validated_data.get('heading'):
            log_message += f", heading: {validated_data.get('heading')}°"
        
        logger.info(log_message)
        
        return Response({
            'message': 'Location updated successfully',
            'location': location_data,
            'timestamp': timezone.now().isoformat(),
            'is_available': driver.is_available
        }, status=status.HTTP_200_OK)


class MobileDriverLocationView(APIView):
    """
    Get driver's current location
    Uses cache for fast retrieval, falls back to database
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Tracking'],
        summary='Get driver location',
        description='''
        Get driver's current GPS location with metadata.
        
        **Features:**
        - Fast retrieval using cache (if available)
        - Falls back to database if cache miss
        - Includes speed, heading, accuracy if available
        - Shows last update timestamp
        
        **Access Control:**
        - Admins: Can view any driver location
        - Customers: Can only view location of driver assigned to their active ride
        - Drivers: Can only view their own location
        ''',
        parameters=[
            OpenApiParameter(
                name='driver_id',
                type=int,
                location=OpenApiParameter.PATH,
                description='ID of the driver'
            )
        ],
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
                                'longitude': {'type': 'string'},
                                'altitude': {'type': 'string', 'nullable': True},
                                'heading': {'type': 'string', 'nullable': True},
                                'speed': {'type': 'string', 'nullable': True},
                                'accuracy': {'type': 'string', 'nullable': True}
                            }
                        },
                        'is_available': {'type': 'boolean'},
                        'driver_name': {'type': 'string'},
                        'driver_phone': {'type': 'string'},
                        'last_updated': {'type': 'string', 'format': 'date-time'},
                        'source': {'type': 'string', 'enum': ['cache', 'database']}
                    }
                }
            ),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Driver not found or location not available')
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
        
        # Try to get from cache first (fast)
        cache_key = f'driver_location_{driver.id}'
        cached_location = cache.get(cache_key)
        
        if cached_location:
            logger.debug(f"Driver {driver.id} location retrieved from cache")
            return Response({
                **cached_location,
                'driver_name': driver.user.get_full_name() or driver.user.phone,
                'driver_phone': driver.user.phone,
                'source': 'cache'
            }, status=status.HTTP_200_OK)
        
        # Fallback to database
        if not driver.current_latitude or not driver.current_longitude:
            return Response(
                {'error': 'Driver location not available'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        location_data = {
            'driver_id': driver.id,
            'location': {
                'latitude': str(driver.current_latitude),
                'longitude': str(driver.current_longitude),
                'altitude': None,
                'heading': None,
                'speed': None,
                'accuracy': None
            },
            'is_available': driver.is_available,
            'driver_name': driver.user.get_full_name() or driver.user.phone,
            'driver_phone': driver.user.phone,
            'last_updated': driver.user.updated_at.isoformat() if driver.user.updated_at else None,
            'source': 'database'
        }
        
        logger.debug(f"Driver {driver.id} location retrieved from database")
        
        return Response(location_data, status=status.HTTP_200_OK)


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
