"""
Mobile API Views for Admin-specific endpoints
"""
from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, inline_serializer
from rest_framework import serializers
from django.db.models import Sum, Count, Q, Avg
from decimal import Decimal
from datetime import datetime, timedelta

from users.models import Driver, User
from rides.models import Ride
from payments.models import Revenue, PricingConfig
from users.serializers import DriverProfileSerializer


class MobileAdminDriversView(APIView):
    """
    Get list of all drivers with filtering options
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get All Drivers",
        description="Retrieve list of all drivers with optional filtering (admin only)",
        parameters=[
            OpenApiParameter(
                name='status',
                description='Filter by status: all, verified, unverified, active, suspended',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='limit',
                description='Limit number of results (default: 50)',
                required=False,
                type=int
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="Drivers list retrieved successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'count': {'type': 'integer'},
                        'drivers': {
                            'type': 'array',
                            'items': {
                                'type': 'object',
                                'properties': {
                                    'id': {'type': 'integer'},
                                    'user': {
                                        'type': 'object',
                                        'properties': {
                                            'id': {'type': 'integer'},
                                            'username': {'type': 'string'},
                                            'email': {'type': 'string'},
                                            'phone': {'type': 'string'},
                                            'is_verified': {'type': 'boolean'},
                                            'is_active': {'type': 'boolean'},
                                        }
                                    },
                                    'national_id': {'type': 'string'},
                                    'driver_license': {'type': 'string'},
                                    'rating': {'type': 'string'},
                                    'total_rides': {'type': 'integer'},
                                    'is_available': {'type': 'boolean'},
                                    'created_at': {'type': 'string'},
                                }
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
        },
        tags=["Mobile - Admin"]
    )
    def get(self, request):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get query parameters
        status_filter = request.query_params.get('status', 'all')
        limit = int(request.query_params.get('limit', 50))
        
        # Base query
        drivers = Driver.objects.select_related('user').all()
        
        # Apply filters
        if status_filter == 'verified':
            drivers = drivers.filter(user__is_verified=True)
        elif status_filter == 'unverified':
            drivers = drivers.filter(user__is_verified=False)
        elif status_filter == 'active':
            drivers = drivers.filter(user__is_active=True)
        elif status_filter == 'suspended':
            drivers = drivers.filter(user__is_active=False)
        
        # Limit results
        drivers = drivers.order_by('-created_at')[:limit]
        
        # Format response
        drivers_data = []
        for driver in drivers:
            drivers_data.append({
                'id': driver.id,
                'user': {
                    'id': driver.user.id,
                    'username': driver.user.username,
                    'email': driver.user.email,
                    'phone': driver.user.phone,
                    'is_verified': driver.user.is_verified,
                    'is_active': driver.user.is_active,
                },
                'national_id': driver.national_id,
                'driver_license': driver.driver_license,
                'rating': str(driver.rating),
                'total_rides': driver.total_rides,
                'is_available': driver.is_available,
                'created_at': driver.created_at.isoformat(),
            })
        
        return Response({
            'count': len(drivers_data),
            'drivers': drivers_data
        }, status=status.HTTP_200_OK)


class MobileAdminDriverValidateView(APIView):
    """
    Validate a driver account
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Validate Driver",
        description="Verify and validate a driver account (admin only)",
        request=None,
        responses={
            200: OpenApiResponse(
                description="Driver validated successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'driver_id': {'type': 'integer'},
                        'is_verified': {'type': 'boolean'},
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
            404: OpenApiResponse(description="Driver not found"),
        },
        tags=["Mobile - Admin"]
    )
    def patch(self, request, driver_id):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = Driver.objects.select_related('user').get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Validate the driver
        driver.user.is_verified = True
        driver.user.save()
        
        return Response({
            "message": "Driver validated successfully",
            "driver_id": driver.id,
            "driver_name": driver.user.username,
            "is_verified": driver.user.is_verified
        }, status=status.HTTP_200_OK)


class MobileAdminDriverSuspendView(APIView):
    """
    Suspend or unsuspend a driver account
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Suspend/Unsuspend Driver",
        description="Suspend or unsuspend a driver account (admin only)",
        request=inline_serializer(
            name='DriverSuspendRequest',
            fields={
                'suspend': serializers.BooleanField(default=True, help_text='True to suspend, False to unsuspend'),
                'reason': serializers.CharField(required=False, allow_blank=True, help_text='Reason for suspension (optional)')
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Driver status updated successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'driver_id': {'type': 'integer'},
                        'is_active': {'type': 'boolean'},
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
            404: OpenApiResponse(description="Driver not found"),
        },
        tags=["Mobile - Admin"]
    )
    def patch(self, request, driver_id):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            driver = Driver.objects.select_related('user').get(id=driver_id)
        except Driver.DoesNotExist:
            return Response(
                {"error": "Driver not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get suspend flag (default: True means suspend)
        suspend = request.data.get('suspend', True)
        reason = request.data.get('reason', '')
        
        # Update driver status
        driver.user.is_active = not suspend
        driver.user.save()
        
        # If suspending, also mark driver as unavailable
        if suspend and driver.is_available:
            driver.is_available = False
            driver.save()
        
        action = "suspended" if suspend else "unsuspended"
        
        return Response({
            "message": f"Driver {action} successfully",
            "driver_id": driver.id,
            "driver_name": driver.user.username,
            "is_active": driver.user.is_active,
            "reason": reason if reason else None
        }, status=status.HTTP_200_OK)


class MobileAdminRidesView(APIView):
    """
    Get list of all rides with filtering options
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get All Rides",
        description="Retrieve list of all rides with optional filtering (admin only)",
        parameters=[
            OpenApiParameter(
                name='status',
                description='Filter by status: all, pending, accepted, in_progress, completed, cancelled',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='limit',
                description='Limit number of results (default: 100)',
                required=False,
                type=int
            ),
            OpenApiParameter(
                name='days',
                description='Filter by last N days (default: 7)',
                required=False,
                type=int
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="Rides list retrieved successfully",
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
                                    'status': {'type': 'string'},
                                    'customer_name': {'type': 'string'},
                                    'driver_name': {'type': 'string'},
                                    'pickup_address': {'type': 'string'},
                                    'destination_address': {'type': 'string'},
                                    'estimated_price': {'type': 'string'},
                                    'final_price': {'type': 'string'},
                                    'distance': {'type': 'string'},
                                    'request_time': {'type': 'string'},
                                }
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
        },
        tags=["Mobile - Admin"]
    )
    def get(self, request):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get query parameters
        status_filter = request.query_params.get('status', 'all')
        limit = int(request.query_params.get('limit', 100))
        days = int(request.query_params.get('days', 7))
        
        # Base query
        start_date = timezone.now() - timedelta(days=days)
        rides = Ride.objects.filter(created_at__gte=start_date).select_related(
            'customer', 'customer__user', 'driver', 'driver__user',
            'pickup_location', 'destination'
        )
        
        # Apply status filter
        if status_filter != 'all':
            rides = rides.filter(status=status_filter.upper())
        
        # Limit results
        rides = rides.order_by('-created_at')[:limit]
        
        # Format response
        rides_data = []
        for ride in rides:
            rides_data.append({
                'id': ride.id,
                'status': ride.status,
                'customer_name': ride.customer.user.username,
                'customer_phone': ride.customer.user.phone,
                'driver_name': ride.driver.user.username if ride.driver else None,
                'driver_phone': ride.driver.user.phone if ride.driver else None,
                'pickup_address': ride.pickup_location.address,
                'destination_address': ride.destination.address,
                'estimated_price': str(ride.estimated_price),
                'final_price': str(ride.final_price) if ride.final_price else None,
                'distance': str(ride.distance) if ride.distance else None,
                'request_time': ride.request_time.isoformat(),
                'accepted_time': ride.accepted_time.isoformat() if ride.accepted_time else None,
                'end_time': ride.end_time.isoformat() if ride.end_time else None,
            })
        
        return Response({
            'count': len(rides_data),
            'rides': rides_data
        }, status=status.HTTP_200_OK)


class MobileAdminStatisticsView(APIView):
    """
    Get platform statistics
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Get Platform Statistics",
        description="Retrieve comprehensive platform statistics (admin only)",
        responses={
            200: OpenApiResponse(
                description="Statistics retrieved successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'users': {
                            'type': 'object',
                            'properties': {
                                'total_customers': {'type': 'integer'},
                                'total_drivers': {'type': 'integer'},
                                'verified_drivers': {'type': 'integer'},
                                'active_drivers': {'type': 'integer'},
                            }
                        },
                        'rides': {
                            'type': 'object',
                            'properties': {
                                'total_rides': {'type': 'integer'},
                                'completed_rides': {'type': 'integer'},
                                'cancelled_rides': {'type': 'integer'},
                                'pending_rides': {'type': 'integer'},
                            }
                        },
                        'revenue': {
                            'type': 'object',
                            'properties': {
                                'total_revenue': {'type': 'string'},
                                'platform_revenue': {'type': 'string'},
                                'driver_revenue': {'type': 'string'},
                                'owner_revenue': {'type': 'string'},
                            }
                        },
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
        },
        tags=["Mobile - Admin"]
    )
    def get(self, request):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # User statistics
        total_customers = User.objects.filter(role='CUSTOMER').count()
        total_drivers = User.objects.filter(role='DRIVER').count()
        verified_drivers = User.objects.filter(role='DRIVER', is_verified=True).count()
        active_drivers = Driver.objects.filter(user__is_active=True).count()
        
        # Ride statistics
        total_rides = Ride.objects.count()
        completed_rides = Ride.objects.filter(status='COMPLETED').count()
        cancelled_rides = Ride.objects.filter(status='CANCELLED').count()
        pending_rides = Ride.objects.filter(status='PENDING').count()
        
        # Revenue statistics
        revenue_stats = Revenue.objects.aggregate(
            total_revenue=Sum('driver_amount') + Sum('owner_amount') + Sum('platform_amount'),
            platform_revenue=Sum('platform_amount'),
            driver_revenue=Sum('driver_amount'),
            owner_revenue=Sum('owner_amount')
        )
        
        # Handle None values
        total_revenue = revenue_stats['total_revenue'] or Decimal('0')
        platform_revenue = revenue_stats['platform_revenue'] or Decimal('0')
        driver_revenue = revenue_stats['driver_revenue'] or Decimal('0')
        owner_revenue = revenue_stats['owner_revenue'] or Decimal('0')
        
        # Calculate average ratings
        avg_driver_rating = Driver.objects.aggregate(avg=Avg('rating'))['avg'] or Decimal('0')
        
        return Response({
            'users': {
                'total_customers': total_customers,
                'total_drivers': total_drivers,
                'verified_drivers': verified_drivers,
                'active_drivers': active_drivers,
            },
            'rides': {
                'total_rides': total_rides,
                'completed_rides': completed_rides,
                'cancelled_rides': cancelled_rides,
                'pending_rides': pending_rides,
            },
            'revenue': {
                'total_revenue': str(total_revenue),
                'platform_revenue': str(platform_revenue),
                'driver_revenue': str(driver_revenue),
                'owner_revenue': str(owner_revenue),
            },
            'ratings': {
                'avg_driver_rating': str(avg_driver_rating),
            }
        }, status=status.HTTP_200_OK)


class MobileAdminSettingsPricingView(APIView):
    """
    Update pricing configuration
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Update Pricing Settings",
        description="Update platform pricing configuration (admin only)",
        request=inline_serializer(
            name='PricingSettingsUpdateRequest',
            fields={
                'base_fare': serializers.DecimalField(max_digits=10, decimal_places=2, required=False, help_text='Base fare in CDF'),
                'price_per_km': serializers.DecimalField(max_digits=10, decimal_places=2, required=False, help_text='Price per km in CDF'),
                'price_per_min': serializers.DecimalField(max_digits=10, decimal_places=2, required=False, help_text='Price per minute in CDF'),
                'surge_cap_multiplier': serializers.DecimalField(max_digits=5, decimal_places=2, required=False, help_text='Maximum surge multiplier (e.g., 1.15)'),
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Pricing settings updated successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'config': {
                            'type': 'object',
                            'properties': {
                                'base_fare': {'type': 'string'},
                                'price_per_km': {'type': 'string'},
                                'price_per_min': {'type': 'string'},
                                'surge_cap_multiplier': {'type': 'string'},
                            }
                        }
                    }
                }
            ),
            403: OpenApiResponse(description="Not an admin account"),
        },
        tags=["Mobile - Admin"]
    )
    def patch(self, request):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get or create active pricing config
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        
        # Update pricing fields
        if 'base_fare' in request.data:
            config.base_fare = Decimal(str(request.data['base_fare']))
        if 'price_per_km' in request.data:
            config.price_per_km = Decimal(str(request.data['price_per_km']))
        if 'price_per_min' in request.data:
            config.price_per_min = Decimal(str(request.data['price_per_min']))
        if 'surge_cap_multiplier' in request.data:
            config.surge_cap_multiplier = Decimal(str(request.data['surge_cap_multiplier']))
        
        config.save()
        
        return Response({
            "message": "Pricing settings updated successfully",
            "config": {
                'base_fare': str(config.base_fare),
                'price_per_km': str(config.price_per_km),
                'price_per_min': str(config.price_per_min),
                'surge_cap_multiplier': str(config.surge_cap_multiplier),
            }
        }, status=status.HTTP_200_OK)


class MobileAdminSettingsCommissionView(APIView):
    """
    Update commission/revenue split configuration
    """
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Update Commission Settings",
        description="Update revenue split percentages (admin only)",
        request=inline_serializer(
            name='CommissionSettingsUpdateRequest',
            fields={
                'driver_percentage': serializers.DecimalField(max_digits=5, decimal_places=2, required=False, help_text='Driver revenue percentage (e.g., 75.00 for 75%)'),
                'owner_percentage': serializers.DecimalField(max_digits=5, decimal_places=2, required=False, help_text='Owner revenue percentage (e.g., 15.00 for 15%)'),
                'platform_percentage': serializers.DecimalField(max_digits=5, decimal_places=2, required=False, help_text='Platform revenue percentage (e.g., 10.00 for 10%)'),
            }
        ),
        responses={
            200: OpenApiResponse(
                description="Commission settings updated successfully",
                response={
                    'type': 'object',
                    'properties': {
                        'message': {'type': 'string'},
                        'config': {
                            'type': 'object',
                            'properties': {
                                'driver_percentage': {'type': 'string'},
                                'owner_percentage': {'type': 'string'},
                                'platform_percentage': {'type': 'string'},
                                'total': {'type': 'string'},
                            }
                        }
                    }
                }
            ),
            400: OpenApiResponse(description="Invalid percentages (must sum to 100)"),
            403: OpenApiResponse(description="Not an admin account"),
        },
        tags=["Mobile - Admin"]
    )
    def patch(self, request):
        # Check if user is admin
        if request.user.role != 'ADMIN':
            return Response(
                {"error": "Admin access required"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get or create active pricing config
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        
        # Get percentages from request
        driver_pct = Decimal(str(request.data.get('driver_percentage', config.driver_revenue_percentage)))
        owner_pct = Decimal(str(request.data.get('owner_percentage', config.owner_revenue_percentage)))
        platform_pct = Decimal(str(request.data.get('platform_percentage', config.platform_revenue_percentage)))
        
        # Validate that percentages sum to 100
        total = driver_pct + owner_pct + platform_pct
        if total != Decimal('100.00'):
            return Response({
                "error": f"Percentages must sum to 100.00, got {total}",
                "provided": {
                    "driver": str(driver_pct),
                    "owner": str(owner_pct),
                    "platform": str(platform_pct),
                    "total": str(total)
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update commission fields
        config.driver_revenue_percentage = driver_pct
        config.owner_revenue_percentage = owner_pct
        config.platform_revenue_percentage = platform_pct
        config.save()
        
        return Response({
            "message": "Commission settings updated successfully",
            "config": {
                'driver_percentage': str(config.driver_revenue_percentage),
                'owner_percentage': str(config.owner_revenue_percentage),
                'platform_percentage': str(config.platform_revenue_percentage),
                'total': '100.00'
            }
        }, status=status.HTTP_200_OK)
