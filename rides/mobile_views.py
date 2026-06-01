"""
Mobile Rides API Views for WEWA Platform
Simplified endpoints for mobile applications
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.utils import timezone
from django.db.models import Q
from decimal import Decimal
from django_q.tasks import async_task
import math

from .models import Ride
from .serializers import RideSerializer
from core.models import Location
from users.models import Customer, Driver
from notifications.tasks import send_ride_notifications
import logging

logger = logging.getLogger(__name__)


class MobileRideCreateView(APIView):
    """Create a new ride request"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Create a new ride',
        description='Request a new ride from pickup to destination location. Distance can be provided by mobile app or will be calculated on server.',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'pickup_location': {
                        'type': 'object',
                        'properties': {
                            'latitude': {'type': 'number'},
                            'longitude': {'type': 'number'},
                            'address': {'type': 'string'}
                        },
                        'required': ['latitude', 'longitude']
                    },
                    'destination': {
                        'type': 'object',
                        'properties': {
                            'latitude': {'type': 'number'},
                            'longitude': {'type': 'number'},
                            'address': {'type': 'string'}
                        },
                        'required': ['latitude', 'longitude']
                    },
                    'distance': {
                        'type': 'number',
                        'description': 'Distance in kilometers (provided by mobile app). If not provided, will be calculated using Haversine formula.'
                    }
                },
                'required': ['pickup_location', 'destination']
            }
        },
        examples=[
            OpenApiExample(
                'Create Ride with Distance',
                value={
                    "pickup_location": {
                        "latitude": -4.321,
                        "longitude": 15.307,
                        "address": "Avenue de la Paix, Kinshasa"
                    },
                    "destination": {
                        "latitude": -4.331,
                        "longitude": 15.317,
                        "address": "Boulevard du 30 Juin, Kinshasa"
                    },
                    "distance": 2.45
                }
            ),
            OpenApiExample(
                'Create Ride without Distance (auto-calculated)',
                value={
                    "pickup_location": {
                        "latitude": -4.321,
                        "longitude": 15.307,
                        "address": "Avenue de la Paix, Kinshasa"
                    },
                    "destination": {
                        "latitude": -4.331,
                        "longitude": 15.317,
                        "address": "Boulevard du 30 Juin, Kinshasa"
                    }
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Ride created successfully'),
            400: OpenApiResponse(description='Invalid data'),
            403: OpenApiResponse(description='Permission denied')
        }
    )
    def post(self, request):
        user = request.user
        
        # Only customers can create rides
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'Only customers can request rides'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if customer already has an active ride
        # Active statuses: PENDING, ACCEPTED, IN_PROGRESS
        active_ride = Ride.objects.filter(
            customer=customer,
            status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
        ).first()
        
        if active_ride:
            return Response({
                'error': 'Customer already has an active ride',
                'details': 'You must complete or cancel your current ride before requesting a new one',
                'active_ride_id': active_ride.id,
                'active_ride_status': active_ride.status
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get location data
        pickup_data = request.data.get('pickup_location')
        destination_data = request.data.get('destination')
        
        if not pickup_data or not destination_data:
            return Response(
                {'error': 'Both pickup_location and destination are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate required coordinates and types to avoid server errors on malformed payloads
        required_fields = ['latitude', 'longitude']
        if not isinstance(pickup_data, dict) or not isinstance(destination_data, dict):
            return Response(
                {'error': 'pickup_location and destination must be objects'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if any(field not in pickup_data for field in required_fields) or any(
            field not in destination_data for field in required_fields
        ):
            return Response(
                {'error': 'pickup_location.latitude/longitude and destination.latitude/longitude are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            pickup_lat = float(pickup_data['latitude'])
            pickup_lng = float(pickup_data['longitude'])
            destination_lat = float(destination_data['latitude'])
            destination_lng = float(destination_data['longitude'])
        except (TypeError, ValueError):
            return Response(
                {'error': 'latitude and longitude must be valid numbers'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create locations
        pickup = Location.objects.create(
            latitude=pickup_lat,
            longitude=pickup_lng,
            address=pickup_data.get('address', '')
        )
        
        destination = Location.objects.create(
            latitude=destination_lat,
            longitude=destination_lng,
            address=destination_data.get('address', '')
        )
        
        # Get distance from mobile app or calculate it
        distance_from_mobile = request.data.get('distance')
        
        if distance_from_mobile:
            # Use distance provided by mobile app
            try:
                distance = float(distance_from_mobile)
            except (TypeError, ValueError):
                return Response(
                    {'error': 'distance must be a valid number'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            logger.info(f"Using distance from mobile: {distance} km")
        else:
            # Fallback: Calculate distance using Haversine formula
            distance = self.calculate_distance(
                pickup_lat,
                pickup_lng,
                destination_lat,
                destination_lng
            )
            logger.info(f"Calculated distance on server: {distance} km")
        
        # Create ride
        ride = Ride.objects.create(
            customer=customer,
            pickup_location=pickup,
            destination=destination,
            distance=Decimal(str(distance)),
            estimated_price=Decimal('0')  # Will be calculated
        )
        
        # Calculate price using pricing engine
        estimated_price = ride.calculate_price()
        ride.estimated_price = estimated_price
        ride.save()
        
        radius_meters = request.query_params.get('radius', request.data.get('radius', 500))

        # Notify available drivers
        try:
            async_task('notifications.tasks.send_ride_notifications', ride.id, 'requested', radius_meters=radius_meters)
        except Exception as exc:
            # Do not fail ride creation if broker/workers are temporarily unavailable.
            logger.warning(f"Ride {ride.id} created but notification enqueue failed: {exc}")
        
        logger.info(f"Ride {ride.id} created by customer {customer.id}")
        
        serializer = RideSerializer(ride)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth radius in km
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * \
            math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        
        return round(R * c, 2)


class MobileCourseDeleteView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RideSerializer

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Cancel a course by ID',
        responses={200: OpenApiResponse(description='Course cancelled')}
    )
    def delete(self, request, course_id):
        if request.user.role != 'CUSTOMER':
            return Response(
                {'error': 'Only customers can cancel their courses'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            customer = request.user.customer_profile
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            ride = Ride.objects.get(id=course_id, customer=customer)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Course not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if ride.status in ['ACCEPTED', 'IN_PROGRESS']:
            return Response(
                {'error': 'Course cannot be cancelled after it has been accepted or started'},
                status=status.HTTP_409_CONFLICT
            )

        if ride.status == 'COMPLETED':
            return Response(
                {'error': 'Completed courses cannot be cancelled'},
                status=status.HTTP_409_CONFLICT
            )

        ride.status = 'CANCELLED'
        ride.cancellation_reason = request.data.get('reason', 'Cancelled by customer')
        ride.save(update_fields=['status', 'cancellation_reason', 'updated_at'])

        try:
            async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
        except Exception as exc:
            logger.warning(f"Ride {ride.id} cancelled but notification enqueue failed: {exc}")

        return Response(
            {'detail': 'Course cancelled', 'id': ride.id, 'status': ride.status},
            status=status.HTTP_200_OK
        )


class MobileRideDetailView(APIView):
    """Get ride details"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Get ride details',
        description='Get details of a specific ride',
        responses={
            200: RideSerializer,
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Ride not found')
        }
    )
    def get(self, request, ride_id):
        user = request.user
        
        try:
            ride = Ride.objects.select_related(
                'customer__user', 'driver__user', 
                'pickup_location', 'destination'
            ).get(id=ride_id)
        except Ride.DoesNotExist:
            return Response(
                {'error': 'Ride not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if user.role == 'CUSTOMER':
            if ride.customer.user != user:
                return Response(
                    {'error': 'You do not have permission to view this ride'},
                    status=status.HTTP_403_FORBIDDEN
                )
        elif user.role == 'DRIVER':
            if ride.driver and ride.driver.user != user and ride.status != 'PENDING':
                return Response(
                    {'error': 'You do not have permission to view this ride'},
                    status=status.HTTP_403_FORBIDDEN
                )
        elif user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RideSerializer(ride)
        return Response(serializer.data)


class MobileRideCancelView(APIView):
    """Cancel a ride"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Cancel a ride',
        description='Cancel a pending or accepted ride',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'ride_id': {'type': 'integer'},
                    'reason': {'type': 'string'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Cancel Ride',
                value={
                    "ride_id": 1,
                    "reason": "Changed plans"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Ride cancelled'),
            400: OpenApiResponse(description='Cannot cancel ride'),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Ride not found')
        }
    )
    def post(self, request):
        user = request.user
        ride_id = request.data.get('ride_id')
        reason = request.data.get('reason', '')
        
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
        
        # Check permissions
        if user.role == 'CUSTOMER':
            if ride.customer.user != user:
                return Response(
                    {'error': 'You can only cancel your own rides'},
                    status=status.HTTP_403_FORBIDDEN
                )
        elif user.role == 'DRIVER':
            if not ride.driver or ride.driver.user != user:
                return Response(
                    {'error': 'You can only cancel rides assigned to you'},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            return Response(
                {'error': 'Only customers and drivers can cancel rides'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if ride can be cancelled
        if ride.status in ['COMPLETED', 'CANCELLED']:
            return Response(
                {'error': 'This ride cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'CANCELLED'
        ride.cancellation_reason = reason
        ride.save()
        
        # Notify parties
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
        
        logger.info(f"Ride {ride.id} cancelled by {user.role} {user.id}")
        
        return Response({
            'message': 'Ride cancelled successfully',
            'ride': RideSerializer(ride).data
        })


class MobileRideStartView(APIView):
    """Start a ride (Driver only)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Start a ride',
        description='Driver starts an accepted ride',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'ride_id': {'type': 'integer'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Start Ride',
                value={"ride_id": 1}
            )
        ],
        responses={
            200: OpenApiResponse(description='Ride started'),
            400: OpenApiResponse(description='Cannot start ride'),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Ride not found')
        }
    )
    def post(self, request):
        user = request.user
        
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can start rides'},
                status=status.HTTP_403_FORBIDDEN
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
        
        # Check if driver owns this ride
        if not ride.driver or ride.driver.user != user:
            return Response(
                {'error': 'This ride is not assigned to you'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if ride is in correct status
        if ride.status != 'ACCEPTED':
            return Response(
                {'error': 'Ride must be in ACCEPTED status to start'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'IN_PROGRESS'
        ride.start_time = timezone.now()
        ride.save()
        
        # Notify customer
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'started')
        
        logger.info(f"Ride {ride.id} started by driver {user.id}")
        
        return Response({
            'message': 'Ride started successfully',
            'ride': RideSerializer(ride).data
        })


class MobileRideCompleteView(APIView):
    """Complete a ride (Driver only)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Complete a ride',
        description='Driver completes a ride in progress',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'ride_id': {'type': 'integer'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Complete Ride',
                value={"ride_id": 1}
            )
        ],
        responses={
            200: OpenApiResponse(description='Ride completed'),
            400: OpenApiResponse(description='Cannot complete ride'),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Ride not found')
        }
    )
    def post(self, request):
        user = request.user
        
        if user.role != 'DRIVER':
            return Response(
                {'error': 'Only drivers can complete rides'},
                status=status.HTTP_403_FORBIDDEN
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
        
        # Check if driver owns this ride
        if not ride.driver or ride.driver.user != user:
            return Response(
                {'error': 'This ride is not assigned to you'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if ride is in correct status
        if ride.status != 'IN_PROGRESS':
            return Response(
                {'error': 'Ride must be in IN_PROGRESS status to complete'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ride.status = 'COMPLETED'
        ride.end_time = timezone.now()
        
        # Recalculate final price with actual duration
        ride.final_price = ride.calculate_price()
        ride.save()
        
        # Create payment
        from payments.models import Payment
        payment = Payment.objects.create(
            ride=ride,
            amount=ride.final_price,
            method='PENDING',
            status='PENDING'
        )
        
        # Update statistics
        ride.driver.total_rides += 1
        ride.driver.save()
        
        ride.customer.total_rides += 1
        ride.customer.save()
        
        # Notify customer
        async_task('notifications.tasks.send_ride_notifications', ride.id, 'completed')
        
        logger.info(f"Ride {ride.id} completed by driver {user.id}")
        
        return Response({
            'message': 'Ride completed successfully',
            'ride': RideSerializer(ride).data,
            'payment_id': payment.id,
            'final_price': str(ride.final_price)
        })


class MobileRideHistoryView(APIView):
    """Get ride history"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Get ride history',
        description='Get completed and cancelled rides for the user',
        responses={
            200: RideSerializer(many=True),
            403: OpenApiResponse(description='Permission denied')
        }
    )
    def get(self, request):
        user = request.user
        
        if user.role == 'CUSTOMER':
            try:
                customer = user.customer_profile
                rides = Ride.objects.filter(
                    customer=customer,
                    status__in=['COMPLETED', 'CANCELLED']
                ).select_related(
                    'driver__user', 'pickup_location', 'destination'
                ).order_by('-created_at')
            except Customer.DoesNotExist:
                return Response(
                    {'error': 'Customer profile not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif user.role == 'DRIVER':
            try:
                driver = user.driver_profile
                rides = Ride.objects.filter(
                    driver=driver,
                    status__in=['COMPLETED', 'CANCELLED']
                ).select_related(
                    'customer__user', 'pickup_location', 'destination'
                ).order_by('-created_at')
            except Driver.DoesNotExist:
                return Response(
                    {'error': 'Driver profile not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            return Response(
                {'error': 'Only customers and drivers can view ride history'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RideSerializer(rides, many=True)
        return Response(serializer.data)


class MobileRideActiveView(APIView):
    """Get active rides"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides'],
        summary='Get active rides',
        description='Get pending, accepted, or in-progress rides for the user',
        responses={
            200: RideSerializer(many=True),
            403: OpenApiResponse(description='Permission denied')
        }
    )
    def get(self, request):
        user = request.user
        
        if user.role == 'CUSTOMER':
            try:
                customer = user.customer_profile
                rides = Ride.objects.filter(
                    customer=customer,
                    status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
                ).select_related(
                    'driver__user', 'pickup_location', 'destination'
                ).order_by('-created_at')
            except Customer.DoesNotExist:
                return Response(
                    {'error': 'Customer profile not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        elif user.role == 'DRIVER':
            try:
                driver = user.driver_profile
                rides = Ride.objects.filter(
                    driver=driver,
                    status__in=['ACCEPTED', 'IN_PROGRESS']
                ).select_related(
                    'customer__user', 'pickup_location', 'destination'
                ).order_by('-created_at')
            except Driver.DoesNotExist:
                return Response(
                    {'error': 'Driver profile not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            return Response(
                {'error': 'Only customers and drivers can view active rides'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = RideSerializer(rides, many=True)
        return Response(serializer.data)


class MobileCancelPendingByClientView(APIView):
    """Cancel all pending rides for a specific client - Mobile Admin/Support"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Rides Admin'],
        summary='Cancel all pending rides for a client',
        description='Cancel all pending rides for a specific customer by their ID. Admin/Support use only.',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'customer_id': {
                        'type': 'integer',
                        'description': 'The ID of the customer whose rides to cancel'
                    },
                    'reason': {
                        'type': 'string',
                        'description': 'Reason for cancellation'
                    }
                },
                'required': ['customer_id']
            }
        },
        examples=[
            OpenApiExample(
                'Cancel all pending rides for customer',
                value={
                    "customer_id": 42,
                    "reason": "Customer requested bulk cancellation"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Rides cancelled successfully'),
            400: OpenApiResponse(description='Invalid customer ID'),
            403: OpenApiResponse(description='Permission denied'),
            404: OpenApiResponse(description='Customer not found')
        }
    )
    def post(self, request):
        """Cancel all pending rides for a specific customer"""
        user = request.user
        
        # Only admins and support staff can use this endpoint
        if user.role not in ['ADMIN', 'OWNER'] and not user.is_superuser:
            return Response(
                {'error': 'Only admins and support staff can cancel rides for clients'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        customer_id = request.data.get('customer_id')
        reason = request.data.get('reason', 'Administrative cancellation')
        
        if not customer_id:
            return Response(
                {'error': 'customer_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify customer exists
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response(
                {'error': f'Customer with ID {customer_id} not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get all pending rides for this customer
        pending_rides = Ride.objects.filter(
            customer=customer,
            status='PENDING'
        ).select_related('customer__user', 'driver__user', 'pickup_location', 'destination')
        
        count = pending_rides.count()
        
        if count == 0:
            return Response({
                'message': f'Customer {customer_id} has no pending rides to cancel',
                'cancelled_count': 0,
                'customer_id': customer_id,
                'reason': reason
            }, status=status.HTTP_200_OK)
        
        # Cancel all pending rides for this customer
        updated_rides = []
        for ride in pending_rides:
            ride.status = 'CANCELLED'
            ride.cancellation_reason = reason
            ride.save(update_fields=['status', 'cancellation_reason', 'updated_at'])
            updated_rides.append(ride)
            
            # Notify parties asynchronously
            try:
                async_task('notifications.tasks.send_ride_notifications', ride.id, 'cancelled')
            except Exception as exc:
                logger.warning(f"Failed to notify for ride {ride.id}: {exc}")
        
        logger.info(f"Admin {user.id} cancelled {count} pending rides for customer {customer_id}. Reason: {reason}")
        
        return Response({
            'message': f'Successfully cancelled {count} pending ride(s) for customer {customer_id}',
            'cancelled_count': count,
            'customer_id': customer_id,
            'customer_name': f"{customer.user.first_name} {customer.user.last_name}".strip() or customer.user.username,
            'reason': reason,
            'cancelled_rides': RideSerializer(updated_rides, many=True).data
        }, status=status.HTTP_200_OK)
