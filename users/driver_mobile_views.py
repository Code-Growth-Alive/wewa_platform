from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample, OpenApiParameter, inline_serializer
from rest_framework import serializers
from django.db.models import Sum, Count, Q
from decimal import Decimal
from datetime import datetime, timedelta

from .models import Driver, User
from rides.models import Ride
from payments.models import Revenue
from .serializers import DriverProfileSerializer as DriverSerializer


class MobileDriverMeView(APIView):
    """
    Get current driver profile
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get Driver Profile",
        description="Retrieve current authenticated driver's profile information",
        responses={
            200: OpenApiResponse(
                description="Driver profile retrieved successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'id': {'type': 'integer'},
                        'user': {
                            'type': 'object',
                            'properties': {
                                'id': {'type': 'integer'},
                                'email': {'type': 'string'},
                                'phone': {'type': 'string'},
                                'username': {'type': 'string'},
                            }
                        },
                        'national_id': {'type': 'string'},
                        'driver_license': {'type': 'string'},
                        'photo': {'type': 'string', 'nullable': True},
                        'plate_number': {'type': 'string', 'nullable': True},
                        'rating': {'type': 'string'},
                        'is_available': {'type': 'boolean'},
                        'total_rides': {'type': 'integer'},
                        'current_latitude': {'type': 'string', 'nullable': True},
                        'current_longitude': {'type': 'string', 'nullable': True},
                        'is_self_managed': {'type': 'boolean'},
                        'own_motorcycle_brand': {'type': 'string', 'nullable': True},
                        'own_motorcycle_color': {'type': 'string', 'nullable': True},
                    }
                }
            ),
            403: OpenApiResponse(description="Not a driver account"),
        },
        tags=["Mobile - Drivers"]
    )
    def get(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            serializer = DriverSerializer(driver)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverMeUpdateView(APIView):
    """
    Partial update current driver profile
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser]
    
    @extend_schema(
        summary="Update Driver Profile",
        description="Partial update of the authenticated driver's profile information.",
        request=inline_serializer(
            name='DriverMeUpdateRequest',
            fields={
                'email': serializers.EmailField(required=False),
                'plate_number': serializers.CharField(required=False),
                'is_self_managed': serializers.BooleanField(required=False),
                'own_motorcycle_brand': serializers.CharField(required=False, allow_null=True),
                'own_motorcycle_color': serializers.CharField(required=False, allow_null=True)
            }
        ),
        responses={
            200: OpenApiResponse(description="Profile updated successfully"),
            403: OpenApiResponse(description="Not a driver account"),
        },
        tags=["Mobile - Drivers"]
    )
    def patch(self, request):
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            if 'email' in request.data:
                request.user.email = request.data['email']
                request.user.save(update_fields=['email'])
            
            allowed_fields = ['plate_number', 'is_self_managed', 'own_motorcycle_brand', 'own_motorcycle_color']
            for field in allowed_fields:
                if field in request.data:
                    setattr(driver, field, request.data[field])
            
            driver.save()
            
            serializer = DriverSerializer(driver)
            return Response({
                "message": "Profile updated successfully",
                "driver": serializer.data
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverUpdatePicture(APIView):
    """
    Update driver profile picture
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    @extend_schema(
        summary="Update Driver Profile Picture",
        description="Upload or update driver's profile picture. Accepts image files via multipart/form-data.",
        request=inline_serializer(
            name='DriverUpdatePictureRequest',
            fields={
                'photo': serializers.FileField(help_text='Driver profile picture image file')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Profile picture updated successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'photo_url': {'type': 'string', 'format': 'uri', 'nullable': True},
                    }
                }
            ),
            400: OpenApiResponse(description="No photo file provided"),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            if 'photo' in request.FILES:
                driver.photo = request.FILES['photo']
                driver.save()
                
                return Response({
                    "message": "Profile picture updated successfully",
                    "photo_url": request.build_absolute_uri(driver.photo.url) if driver.photo else None
                }, status=status.HTTP_200_OK)
            
            return Response(
                {"error": "No photo file provided"},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverUploadDocumentsView(APIView):
    """
    Upload driver documents (license photo, vehicle documents, etc.)
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    @extend_schema(
        summary="Upload Driver Documents",
        description="Upload driver documents such as license photo or vehicle registration. Accepts documents via multipart/form-data. Note: Currently uses same storage as profile picture.",
        request=inline_serializer(
            name='DriverUploadDocumentsRequest',
            fields={
                'photo': serializers.FileField(help_text='Document image (driver license, vehicle registration, etc.)')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Documents uploaded successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'photo_url': {'type': 'string', 'format': 'uri', 'nullable': True},
                    }
                }
            ),
            400: OpenApiResponse(description="No photo file provided"),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            if 'photo' in request.FILES:
                driver.photo = request.FILES['photo']
                driver.save()
                
                return Response({
                    "message": "Photo uploaded successfully",
                    "photo_url": request.build_absolute_uri(driver.photo.url) if driver.photo else None
                }, status=status.HTTP_200_OK)
            
            return Response(
                {"error": "No photo file provided"},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverToggleAvailabilityView(APIView):
    """
    Toggle driver online/offline status
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Toggle Driver Availability",
        description="Switch driver status between online (available) and offline (unavailable). No request body required - toggles current state.",
        request=None,
        responses={
            200: OpenApiResponse(
                description="Availability status updated",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string', 'description': 'Status message indicating online/offline'},
                        'is_available': {'type': 'boolean', 'description': 'New availability status'},
                    }
                }
            ),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if user is active - inactive drivers cannot be available
        if not request.user.is_active:
            return Response(
                {"error": "Inactive drivers cannot be marked as available"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile

            # Toggle availability based on current authenticated driver state.
            # Only allow setting to available if user is active
            new_available_state = not driver.is_available
            if new_available_state and not request.user.is_active:
                return Response(
                    {"error": "Cannot set inactive driver as available"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            driver.is_available = new_available_state
            driver.save()
            
            return Response({
                "message": f"Driver is now {'online' if driver.is_available else 'offline'}",
                "is_available": driver.is_available
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverRequestsView(APIView):
    """
    Get pending ride requests for driver
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get Pending Ride Requests",
        description="Retrieve list of pending ride requests available for the driver",
        responses={
            200: OpenApiResponse(
                description="Pending rides retrieved",
                response={
                    'type': 'object',
                    'properties': {
                        'count': {'type': 'integer'},
                        'rides': {
                            'type': 'array',
                            'items': {
                                'type': 'object',
                                'properties': {
                                    'id': {'type': 'integer'},
                                    'customer': {
                                        'type': 'object',
                                        'properties': {
                                            'name': {'type': 'string'},
                                            'phone': {'type': 'string'},
                                            'rating': {'type': 'string'},
                                        }
                                    },
                                    'pickup_location': {
                                        'type': 'object',
                                        'properties': {
                                            'address': {'type': 'string'},
                                            'latitude': {'type': 'string'},
                                            'longitude': {'type': 'string'},
                                        }
                                    },
                                    'destination': {
                                        'type': 'object',
                                        'properties': {
                                            'address': {'type': 'string'},
                                            'latitude': {'type': 'string'},
                                            'longitude': {'type': 'string'},
                                        }
                                    },
                                    'estimated_price': {'type': 'string'},
                                    'distance': {'type': 'string'},
                                    'request_time': {'type': 'string'},
                                }
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not a driver account"),
        },
        tags=["Mobile - Drivers"]
    )
    def get(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            # Get pending rides (not assigned to any driver or assigned to this driver)
            pending_rides = Ride.objects.filter(
                Q(status='PENDING') & (Q(driver__isnull=True) | Q(driver=driver))
            ).select_related(
                'customer', 'customer__user', 'pickup_location', 'destination'
            ).order_by('-request_time')[:20]  # Limit to 20 most recent
            
            rides_data = []
            for ride in pending_rides:
                # Get customer photo URL
                customer_photo = None
                if ride.customer.photo:
                    customer_photo = request.build_absolute_uri(ride.customer.photo.url)
                
                rides_data.append({
                    'id': ride.id,
                    'customer': {
                        'name': ride.customer.user.username,
                        'phone': ride.customer.user.phone,
                        'rating': str(ride.customer.rating),
                        'photo': customer_photo,
                    },
                    'pickup_location': {
                        'address': ride.pickup_location.address,
                        'latitude': str(ride.pickup_location.latitude),
                        'longitude': str(ride.pickup_location.longitude),
                    },
                    'destination': {
                        'address': ride.destination.address,
                        'latitude': str(ride.destination.latitude),
                        'longitude': str(ride.destination.longitude),
                    },
                    'estimated_price': str(ride.estimated_price),
                    'distance': str(ride.distance) if ride.distance else None,
                    'request_time': ride.request_time.isoformat(),
                })
            
            return Response({
                'count': len(rides_data),
                'rides': rides_data
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverAcceptRideView(APIView):
    """
    Accept a ride request
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Accept Ride Request",
        description="Driver accepts a pending ride request. Returns full ride details including customer info, locations, and pricing.",
        request=inline_serializer(
            name='DriverAcceptRideRequest',
            fields={
                'ride_id': serializers.IntegerField(help_text='The ID of the pending ride to accept')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Ride accepted successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'ride_id': {'type': 'integer'},
                        'status': {'type': 'string'},
                        'customer': {
                            'type': 'object',
                            'properties': {
                                'name': {'type': 'string'},
                                'phone': {'type': 'string'},
                                'photo': {'type': 'string', 'format': 'uri', 'nullable': True},
                                'rating': {'type': 'string', 'format': 'decimal'},
                            }
                        },
                        'pickup_location': {
                            'type': 'object',
                            'properties': {
                                'address': {'type': 'string'},
                                'latitude': {'type': 'string', 'format': 'decimal'},
                                'longitude': {'type': 'string', 'format': 'decimal'},
                            }
                        },
                        'destination': {
                            'type': 'object',
                            'properties': {
                                'address': {'type': 'string'},
                                'latitude': {'type': 'string', 'format': 'decimal'},
                                'longitude': {'type': 'string', 'format': 'decimal'},
                            }
                        },
                        'estimated_price': {'type': 'string', 'format': 'decimal'},
                        'distance': {'type': 'string', 'format': 'decimal', 'nullable': True},
                    }
                }
            ),
            400: OpenApiResponse(description="Invalid request: ride_id required, ride not in PENDING status, or driver not available"),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Ride not found or driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        ride_id = request.data.get('ride_id')
        if not ride_id:
            return Response(
                {"error": "ride_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = request.user.driver_profile
            
            # Check if driver is available
            if not driver.is_available:
                return Response(
                    {"error": "Driver is not available"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get the ride
            try:
                ride = Ride.objects.select_related('customer', 'customer__user').get(id=ride_id)
            except Ride.DoesNotExist:
                return Response(
                    {"error": "Ride not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Check if ride is still pending
            if ride.status != 'PENDING':
                return Response(
                    {"error": f"Ride is already {ride.status.lower()}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Assign driver and update status
            ride.driver = driver
            ride.status = 'ACCEPTED'
            ride.accepted_time = timezone.now()
            ride.save()

            # Update driver availability
            driver.is_available = False
            driver.save()
            
            # Send notification to customer (async task)
            from notifications.tasks import send_ride_notification
            send_ride_notification.delay(
                user_id=ride.customer.user.id,
                title="Driver Found!",
                message=f"Driver {driver.user.username} has accepted your ride request.",
                notification_type="RIDE_ACCEPTED",
                ride_id=ride.id
            )
            
            # Get customer photo URL
            customer_photo = None
            if ride.customer.photo:
                customer_photo = request.build_absolute_uri(ride.customer.photo.url)
            
            return Response({
                "message": "Ride accepted successfully",
                "ride_id": ride.id,
                "status": ride.status,
                "customer": {
                    "name": ride.customer.user.username,
                    "phone": ride.customer.user.phone,
                    "photo": customer_photo,
                    "rating": str(ride.customer.rating),
                },
                "pickup_location": {
                    "address": ride.pickup_location.address,
                    "latitude": str(ride.pickup_location.latitude),
                    "longitude": str(ride.pickup_location.longitude),
                },
                "destination": {
                    "address": ride.destination.address,
                    "latitude": str(ride.destination.latitude),
                    "longitude": str(ride.destination.longitude),
                },
                "estimated_price": str(ride.estimated_price),
                "distance": str(ride.distance) if ride.distance else None,
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverRejectRideView(APIView):
    """
    Reject a ride request
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Reject Ride Request",
        description="Driver rejects a pending ride request. The ride remains pending for other drivers to accept.",
        request=inline_serializer(
            name='DriverRejectRideRequest',
            fields={
                'ride_id': serializers.IntegerField(help_text='The ID of the pending ride to reject'),
                'reason': serializers.CharField(required=False, allow_blank=True, help_text='Optional reason for rejection')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Ride rejected successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                    }
                }
            ),
            400: OpenApiResponse(description="Invalid request: ride_id is required"),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Ride not found, not in pending status, or driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        ride_id = request.data.get('ride_id')
        if not ride_id:
            return Response(
                {"error": "ride_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = request.user.driver_profile
            
            # Get the ride
            try:
                ride = Ride.objects.get(id=ride_id, status='PENDING')
            except Ride.DoesNotExist:
                return Response(
                    {"error": "Ride not found or not in pending status"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Note: In a production app, you might want to track rejections
            # For now, just return success - the ride remains pending for other drivers
            
            return Response({
                "message": "Ride rejected successfully"
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverConfirmCodeView(APIView):
    """
    Confirm pickup/dropoff code
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Confirm Pickup/Dropoff Code",
        description="Driver confirms customer's pickup or dropoff verification code. For pickup: requires ACCEPTED status, transitions to IN_PROGRESS. For dropoff: requires IN_PROGRESS status, transitions to COMPLETED.",
        request=inline_serializer(
            name='DriverConfirmCodeRequest',
            fields={
                'ride_id': serializers.IntegerField(help_text='The ID of the ride'),
                'code': serializers.CharField(help_text='4-digit verification code'),
                'action': serializers.ChoiceField(choices=['pickup', 'dropoff'], help_text='Type of confirmation: pickup or dropoff')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Code confirmed successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'ride_status': {'type': 'string', 'enum': ['IN_PROGRESS', 'COMPLETED']},
                    }
                }
            ),
            400: OpenApiResponse(description="Invalid code, wrong action value, missing required fields, or incorrect ride status for action"),
            403: OpenApiResponse(description="Not a driver account"),
            404: OpenApiResponse(description="Ride not found, not assigned to driver, or driver profile not found"),
        },
        tags=["Mobile - Drivers"]
    )
    def post(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        ride_id = request.data.get('ride_id')
        code = request.data.get('code')
        action = request.data.get('action')  # 'pickup' or 'dropoff'
        
        if not all([ride_id, code, action]):
            return Response(
                {"error": "ride_id, code, and action are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if action not in ['pickup', 'dropoff']:
            return Response(
                {"error": "action must be 'pickup' or 'dropoff'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            driver = request.user.driver_profile
            
            # Get the ride
            try:
                ride = Ride.objects.get(id=ride_id, driver=driver)
            except Ride.DoesNotExist:
                return Response(
                    {"error": "Ride not found or not assigned to you"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # In a production app, you'd verify the code against a stored/generated code
            # For this example, we'll just simulate the verification
            
            # Simple code validation (you'd implement a real verification system)
            expected_code = str(ride.id * 1234)[-4:]  # Simple example
            
            if code != expected_code:
                return Response(
                    {"error": "Invalid verification code"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if action == 'pickup':
                if ride.status != 'ACCEPTED':
                    return Response(
                        {"error": "Ride must be in ACCEPTED status for pickup"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                ride.status = 'IN_PROGRESS'
                ride.start_time = timezone.now()
                message = "Pickup confirmed. Ride started."
            else:  # dropoff
                if ride.status != 'IN_PROGRESS':
                    return Response(
                        {"error": "Ride must be IN_PROGRESS for dropoff"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                ride.status = 'COMPLETED'
                ride.end_time = timezone.now()
                message = "Dropoff confirmed. Ride completed."
            
            ride.save()
            
            return Response({
                "message": message,
                "ride_status": ride.status
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverActivitiesView(APIView):
    """
    Get driver activity history
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get Driver Activities",
        description="Retrieve driver's ride history and activity log",
        parameters=[
            OpenApiParameter(
                name='days',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Number of days to look back (default: 7)',
                required=False
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Activities retrieved successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'period': {'type': 'string'},
                        'total_rides': {'type': 'integer'},
                        'completed_rides': {'type': 'integer'},
                        'cancelled_rides': {'type': 'integer'},
                        'total_earnings': {'type': 'string'},
                        'rides': {
                            'type': 'array',
                            'items': {
                                'type': 'object',
                                'properties': {
                                    'id': {'type': 'integer'},
                                    'status': {'type': 'string'},
                                    'customer_name': {'type': 'string'},
                                    'pickup_address': {'type': 'string'},
                                    'destination_address': {'type': 'string'},
                                    'distance': {'type': 'string'},
                                    'price': {'type': 'string'},
                                    'date': {'type': 'string'},
                                }
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not a driver account"),
        },
        tags=["Mobile - Drivers"]
    )
    def get(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            # Get number of days from query params
            days = int(request.query_params.get('days', 7))
            start_date = timezone.now() - timedelta(days=days)
            
            # Get rides for this driver in the period
            rides = Ride.objects.filter(
                driver=driver,
                created_at__gte=start_date
            ).select_related(
                'customer', 'customer__user', 'pickup_location', 'destination'
            ).order_by('-created_at')
            
            # Calculate statistics
            total_rides = rides.count()
            completed_rides = rides.filter(status='COMPLETED').count()
            cancelled_rides = rides.filter(status='CANCELLED').count()
            
            # Get earnings
            revenues = Revenue.objects.filter(
                driver=driver,
                created_at__gte=start_date
            ).aggregate(
                total=Sum('driver_amount')
            )
            total_earnings = revenues['total'] or Decimal('0')
            
            # Format rides data
            rides_data = []
            for ride in rides:
                # Get customer photo URL
                customer_photo = None
                if ride.customer.photo:
                    customer_photo = request.build_absolute_uri(ride.customer.photo.url)
                
                rides_data.append({
                    'id': ride.id,
                    'status': ride.status,
                    'customer_name': ride.customer.user.username,
                    'customer_phone': ride.customer.user.phone,
                    'customer_photo': customer_photo,
                    'customer_rating': str(ride.customer.rating),
                    'pickup_address': ride.pickup_location.address,
                    'destination_address': ride.destination.address,
                    'distance': str(ride.distance) if ride.distance else None,
                    'price': str(ride.final_price) if ride.final_price else str(ride.estimated_price),
                    'date': ride.created_at.isoformat(),
                })
            
            return Response({
                'period': f'Last {days} days',
                'total_rides': total_rides,
                'completed_rides': completed_rides,
                'cancelled_rides': cancelled_rides,
                'total_earnings': str(total_earnings),
                'rides': rides_data
            }, status=status.HTTP_200_OK)
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileDriverRevenuesView(APIView):
    """
    Get driver revenues summary (similar to finance endpoint but with more detail)
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get Driver Revenues",
        description="Retrieve driver's revenue summary including breakdown by ride type",
        parameters=[
            OpenApiParameter(
                name='period',
                type=str,
                location=OpenApiParameter.QUERY,
                description='Period: daily, weekly, monthly (default: daily)',
                required=False,
                enum=['daily', 'weekly', 'monthly']
            )
        ],
        responses={
            200: OpenApiResponse(
                description="Revenues retrieved successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'period': {'type': 'string'},
                        'total_revenue': {'type': 'string'},
                        'rides_count': {'type': 'integer'},
                        'deliveries_count': {'type': 'integer'},
                        'average_per_ride': {'type': 'string'},
                        'breakdown': {
                            'type': 'array',
                            'items': {
                                'type': 'object',
                                'properties': {
                                    'date': {'type': 'string'},
                                    'revenue': {'type': 'string'},
                                    'trips': {'type': 'integer'},
                                }
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not a driver account"),
        },
        tags=["Mobile - Drivers"]
    )
    def get(self, request):
        # Check if user is a driver
        if request.user.role != 'DRIVER':
            return Response(
                {"error": "Only drivers can access this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = request.user.driver_profile
            
            # Get period from query params
            period = request.query_params.get('period', 'daily')
            
            today = timezone.now().date()
            
            if period == 'daily':
                # Today's revenue
                revenues = Revenue.objects.filter(
                    driver=driver,
                    created_at__date=today
                ).aggregate(
                    total=Sum('driver_amount'),
                    rides=Count('ride', filter=Q(ride__isnull=False)),
                    deliveries=Count('delivery', filter=Q(delivery__isnull=False))
                )
                
                total_revenue = revenues['total'] or Decimal('0')
                rides_count = revenues['rides'] or 0
                deliveries_count = revenues['deliveries'] or 0
                total_trips = rides_count + deliveries_count
                
                avg_per_ride = total_revenue / total_trips if total_trips > 0 else Decimal('0')
                
                return Response({
                    'period': 'daily',
                    'date': today.isoformat(),
                    'total_revenue': str(total_revenue),
                    'rides_count': rides_count,
                    'deliveries_count': deliveries_count,
                    'total_trips': total_trips,
                    'average_per_ride': str(avg_per_ride),
                }, status=status.HTTP_200_OK)
                
            elif period == 'weekly':
                # Last 7 days
                week_start = today - timedelta(days=6)
                
                daily_revenues = []
                for i in range(7):
                    day = week_start + timedelta(days=i)
                    day_revenues = Revenue.objects.filter(
                        driver=driver,
                        created_at__date=day
                    ).aggregate(
                        total=Sum('driver_amount'),
                        trips=Count('id')
                    )
                    
                    daily_revenues.append({
                        'date': day.isoformat(),
                        'revenue': str(day_revenues['total'] or Decimal('0')),
                        'trips': day_revenues['trips'] or 0
                    })
                
                # Calculate totals
                total_revenue = sum(Decimal(d['revenue']) for d in daily_revenues)
                total_trips = sum(d['trips'] for d in daily_revenues)
                
                return Response({
                    'period': 'weekly',
                    'week_start': week_start.isoformat(),
                    'week_end': today.isoformat(),
                    'total_revenue': str(total_revenue),
                    'total_trips': total_trips,
                    'breakdown': daily_revenues
                }, status=status.HTTP_200_OK)
                
            elif period == 'monthly':
                # Current month
                month_start = today.replace(day=1)
                
                revenues = Revenue.objects.filter(
                    driver=driver,
                    created_at__date__gte=month_start,
                    created_at__date__lte=today
                ).aggregate(
                    total=Sum('driver_amount'),
                    rides=Count('ride', filter=Q(ride__isnull=False)),
                    deliveries=Count('delivery', filter=Q(delivery__isnull=False))
                )
                
                total_revenue = revenues['total'] or Decimal('0')
                rides_count = revenues['rides'] or 0
                deliveries_count = revenues['deliveries'] or 0
                total_trips = rides_count + deliveries_count
                
                # Days in month so far
                days_in_month = (today - month_start).days + 1
                avg_per_day = total_revenue / days_in_month if days_in_month > 0 else Decimal('0')
                
                return Response({
                    'period': 'monthly',
                    'month': today.strftime('%B %Y'),
                    'month_start': month_start.isoformat(),
                    'total_revenue': str(total_revenue),
                    'rides_count': rides_count,
                    'deliveries_count': deliveries_count,
                    'total_trips': total_trips,
                    'days_active': days_in_month,
                    'average_per_day': str(avg_per_day),
                }, status=status.HTTP_200_OK)
            
            else:
                return Response(
                    {"error": "Invalid period. Must be 'daily', 'weekly', or 'monthly'"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
