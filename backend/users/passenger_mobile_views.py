from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.db.models import Sum, Count, Q, Avg
from .serializers import (
    CustomerProfileSerializer, PassengerProfileUpdateSerializer,
    PassengerActivitySerializer, PassengerStatisticsSerializer,
    SOSAlertSerializer, ProblemReportSerializer
)
from .models import Customer, User
from rides.models import Ride, Delivery
from notifications.models import SOS, Problem
from core.models import Location


class PassengerProfileView(APIView):
    """Get and update passenger profile"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Get passenger profile',
        description='Get current passenger (customer) profile information',
        responses={
            200: CustomerProfileSerializer,
            403: OpenApiResponse(description='Not a customer'),
            404: OpenApiResponse(description='Customer profile not found')
        }
    )
    def get(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
            serializer = CustomerProfileSerializer(customer)
            return Response(serializer.data)
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Update passenger profile',
        description='Update passenger (customer) profile information',
        request=PassengerProfileUpdateSerializer,
        responses={
            200: CustomerProfileSerializer,
            400: OpenApiResponse(description='Validation error'),
            403: OpenApiResponse(description='Not a customer')
        }
    )
    def put(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
            
            # Update user fields if provided
            if 'email' in request.data:
                user.email = request.data['email']
                user.save()
            
            # Update customer fields
            serializer = PassengerProfileUpdateSerializer(customer, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            return Response(CustomerProfileSerializer(customer).data)
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PassengerUploadPhotoView(APIView):
    """Upload passenger photo"""
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Upload passenger photo',
        description='Upload or update passenger profile photo',
        request={
            'multipart/form-data': {
                'type': 'object',
                'properties': {
                    'photo': {'type': 'string', 'format': 'binary'}
                }
            }
        },
        responses={
            200: OpenApiResponse(description='Photo uploaded successfully'),
            400: OpenApiResponse(description='No photo provided'),
            403: OpenApiResponse(description='Not a customer')
        }
    )
    def post(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if 'photo' not in request.FILES:
            return Response(
                {'error': 'No photo provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            customer = user.customer_profile
            customer.photo = request.FILES['photo']
            customer.save()
            
            return Response({
                'message': 'Photo uploaded successfully',
                'photo_url': customer.photo.url if customer.photo else None
            })
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PassengerActivitiesView(APIView):
    """Get passenger activities (rides and deliveries)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Get passenger activities',
        description='Get list of all rides and deliveries for the passenger',
        responses={
            200: PassengerActivitySerializer(many=True),
            403: OpenApiResponse(description='Not a customer')
        }
    )
    def get(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
            
            # Get rides
            rides = Ride.objects.filter(customer=customer).order_by('-created_at')
            ride_activities = []
            for ride in rides:
                ride_activities.append({
                    'id': ride.id,
                    'type': 'ride',
                    'status': ride.status,
                    'cost': ride.cost,
                    'created_at': ride.created_at,
                    'completed_at': ride.completed_at,
                    'driver_name': ride.driver.user.username if ride.driver else None,
                    'driver_phone': ride.driver.user.phone if ride.driver else None,
                    'driver_photo': ride.driver.photo.url if ride.driver and ride.driver.photo else None
                })
            
            # Get deliveries
            deliveries = Delivery.objects.filter(customer=customer).order_by('-created_at')
            delivery_activities = []
            for delivery in deliveries:
                delivery_activities.append({
                    'id': delivery.id,
                    'type': 'delivery',
                    'status': delivery.status,
                    'cost': delivery.cost,
                    'created_at': delivery.created_at,
                    'completed_at': delivery.completed_at if delivery.status == 'DELIVERED' else None,
                    'driver_name': delivery.driver.user.username if delivery.driver else None,
                    'driver_phone': delivery.driver.user.phone if delivery.driver else None,
                    'driver_photo': delivery.driver.photo.url if delivery.driver and delivery.driver.photo else None
                })
            
            # Combine and sort by date
            all_activities = ride_activities + delivery_activities
            all_activities.sort(key=lambda x: x['created_at'], reverse=True)
            
            serializer = PassengerActivitySerializer(all_activities, many=True)
            return Response(serializer.data)
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PassengerStatisticsView(APIView):
    """Get passenger statistics"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Get passenger statistics',
        description='Get statistics for the passenger including rides, spending, and ratings',
        responses={
            200: PassengerStatisticsSerializer,
            403: OpenApiResponse(description='Not a customer')
        }
    )
    def get(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
            
            # Get ride statistics
            rides = Ride.objects.filter(customer=customer)
            total_rides = rides.count()
            completed_rides = rides.filter(status='COMPLETED').count()
            cancelled_rides = rides.filter(status='CANCELLED').count()
            
            # Get deliveries
            deliveries = Delivery.objects.filter(customer=customer)
            total_deliveries = deliveries.count()
            
            # Calculate total spent (completed rides + delivered deliveries)
            ride_spending = rides.filter(status='COMPLETED').aggregate(total=Sum('cost'))['total'] or 0
            delivery_spending = deliveries.filter(status='DELIVERED').aggregate(total=Sum('cost'))['total'] or 0
            total_spent = ride_spending + delivery_spending
            
            # Get favorite drivers (drivers used most frequently)
            from django.db.models import Count
            favorite_drivers_qs = Ride.objects.filter(
                customer=customer,
                status='COMPLETED'
            ).values(
                'driver__user__username',
                'driver__user__phone',
                'driver__rating'
            ).annotate(
                ride_count=Count('id')
            ).order_by('-ride_count')[:5]
            
            favorite_drivers = [
                {
                    'username': driver['driver__user__username'],
                    'phone': driver['driver__user__phone'],
                    'rating': float(driver['driver__rating']) if driver['driver__rating'] else 0,
                    'ride_count': driver['ride_count']
                }
                for driver in favorite_drivers_qs
            ]
            
            stats = {
                'total_rides': total_rides + total_deliveries,
                'completed_rides': completed_rides,
                'cancelled_rides': cancelled_rides,
                'total_spent': total_spent,
                'average_rating': customer.rating,
                'favorite_drivers': favorite_drivers
            }
            
            serializer = PassengerStatisticsSerializer(stats)
            return Response(serializer.data)
        except Customer.DoesNotExist:
            return Response(
                {'error': 'Customer profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PassengerEmergencyAlertView(APIView):
    """Create emergency SOS alert"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Create emergency alert',
        description='Create an SOS emergency alert for the passenger',
        request=SOSAlertSerializer,
        examples=[
            OpenApiExample(
                'Emergency Alert',
                value={
                    "location": 1,
                    "description": "Accident on highway",
                    "ride": 5
                }
            )
        ],
        responses={
            201: SOSAlertSerializer,
            400: OpenApiResponse(description='Validation error')
        }
    )
    def post(self, request):
        user = request.user
        
        # Create location if latitude/longitude provided
        if 'latitude' in request.data and 'longitude' in request.data:
            location = Location.objects.create(
                latitude=request.data['latitude'],
                longitude=request.data['longitude'],
                address=request.data.get('address', '')
            )
            request.data['location'] = location.id
        
        serializer = SOSAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        sos_alert = serializer.save(user=user)
        
        # Trigger alert notifications
        sos_alert.trigger_alert()
        
        return Response(
            SOSAlertSerializer(sos_alert).data,
            status=status.HTTP_201_CREATED
        )


class PassengerReportProblemView(APIView):
    """Report a problem"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Passenger'],
        summary='Report a problem',
        description='Report a problem or issue experienced by the passenger',
        request=ProblemReportSerializer,
        examples=[
            OpenApiExample(
                'Report Driver Behavior',
                value={
                    "problem_type": "DRIVER_BEHAVIOR",
                    "title": "Rude driver",
                    "description": "The driver was very rude and unprofessional",
                    "ride_id": 5,
                    "driver_id": 3
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='Problem reported successfully'),
            400: OpenApiResponse(description='Validation error')
        }
    )
    def post(self, request):
        user = request.user
        
        serializer = ProblemReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create problem report
        problem_data = {
            'user': user,
            'problem_type': serializer.validated_data['problem_type'],
            'title': serializer.validated_data['title'],
            'description': serializer.validated_data['description'],
        }
        
        # Add optional references
        if 'ride_id' in serializer.validated_data and serializer.validated_data['ride_id']:
            ride = Ride.objects.filter(id=serializer.validated_data['ride_id']).first()
            if ride:
                problem_data['ride'] = ride
        
        if 'delivery_id' in serializer.validated_data and serializer.validated_data['delivery_id']:
            delivery = Delivery.objects.filter(id=serializer.validated_data['delivery_id']).first()
            if delivery:
                problem_data['delivery'] = delivery
        
        if 'driver_id' in serializer.validated_data and serializer.validated_data['driver_id']:
            from .models import Driver
            driver = Driver.objects.filter(id=serializer.validated_data['driver_id']).first()
            if driver:
                problem_data['driver'] = driver
        
        problem = Problem.objects.create(**problem_data)
        
        # Notify admins about the problem
        from notifications.models import Notification
        from .models import Admin
        
        admins = Admin.objects.all()
        for admin in admins:
            Notification.objects.create(
                user=admin.user,
                type='REPORT_SUBMITTED',
                title='New Problem Report',
                message=f'Problem reported by {user.username}: {problem.title}'
            )
        
        return Response({
            'message': 'Problem reported successfully',
            'problem_id': problem.id
        }, status=status.HTTP_201_CREATED)
