from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.db.models import Sum, Count, Q, Avg, Case, When, F
from .serializers import (
    CustomerProfileSerializer, PassengerProfileUpdateSerializer,
    PassengerActivitySerializer, PassengerStatisticsSerializer,
    SOSAlertSerializer, ProblemReportSerializer
)
from .models import Customer, User
from rides.models import Ride, Delivery
from notifications.models import SOS, Message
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
    def patch(self, request):
        user = request.user
        
        if user.role != 'CUSTOMER':
            return Response(
                {'error': 'You must be a customer to access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            customer = user.customer_profile
            
            # Update user email if provided
            if 'email' in request.data:
                email = request.data['email']
                if email:  # Only update if email is not empty
                    # Check if email is already taken by another user
                    if User.objects.filter(email=email).exclude(id=user.id).exists():
                        return Response(
                            {'error': 'This email is already in use'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                    user.email = email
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
            rides = Ride.objects.filter(customer=customer).select_related(
                'driver__user', 
                'driver__motorcycle__owner__user'
            ).order_by('-created_at')
            ride_activities = []
            for ride in rides:
                # Build motorcycle info
                motorcycle = None
                owner = None
                
                if ride.driver:
                    # Check if driver is self-managed
                    if ride.driver.is_self_managed:
                        motorcycle = {
                            'brand': ride.driver.own_motorcycle_brand,
                            'color': ride.driver.own_motorcycle_color,
                            'plate_number': ride.driver.plate_number,
                            'is_self_owned': True
                        }
                    # Check if driver has assigned motorcycle
                    elif hasattr(ride.driver, 'motorcycle') and ride.driver.motorcycle:
                        moto = ride.driver.motorcycle
                        motorcycle = {
                            'brand': moto.brand,
                            'color': moto.color,
                            'plate_number': moto.plate_number,
                            'is_self_owned': moto.is_self_owned
                        }
                        
                        # Get owner info if exists
                        if moto.owner:
                            owner = {
                                'name': moto.owner.user.username,
                                'phone': moto.owner.user.phone,
                                'company_name': moto.owner.company_name
                            }
                
                ride_activities.append({
                    'id': ride.id,
                    'type': 'ride',
                    'status': ride.status,
                    'cost': ride.final_price or ride.estimated_price,
                    'created_at': ride.created_at,
                    'completed_at': ride.end_time,
                    'driver_name': ride.driver.user.username if ride.driver else None,
                    'driver_phone': ride.driver.user.phone if ride.driver else None,
                    'driver_photo': ride.driver.photo.url if ride.driver and ride.driver.photo else None,
                    'driver_rating': str(ride.driver.rating) if ride.driver else None,
                    'motorcycle': motorcycle,
                    'owner': owner
                })
            
            # Get deliveries
            deliveries = Delivery.objects.filter(customer=customer).select_related(
                'driver__user',
                'driver__motorcycle__owner__user'
            ).order_by('-created_at')
            delivery_activities = []
            for delivery in deliveries:
                # Build motorcycle info
                motorcycle = None
                owner = None
                
                if delivery.driver:
                    # Check if driver is self-managed
                    if delivery.driver.is_self_managed:
                        motorcycle = {
                            'brand': delivery.driver.own_motorcycle_brand,
                            'color': delivery.driver.own_motorcycle_color,
                            'plate_number': delivery.driver.plate_number,
                            'is_self_owned': True
                        }
                    # Check if driver has assigned motorcycle
                    elif hasattr(delivery.driver, 'motorcycle') and delivery.driver.motorcycle:
                        moto = delivery.driver.motorcycle
                        motorcycle = {
                            'brand': moto.brand,
                            'color': moto.color,
                            'plate_number': moto.plate_number,
                            'is_self_owned': moto.is_self_owned
                        }
                        
                        # Get owner info if exists
                        if moto.owner:
                            owner = {
                                'name': moto.owner.user.username,
                                'phone': moto.owner.user.phone,
                                'company_name': moto.owner.company_name
                            }
                
                delivery_activities.append({
                    'id': delivery.id,
                    'type': 'delivery',
                    'status': delivery.status,
                    'cost': delivery.cost,
                    'created_at': delivery.created_at,
                    'completed_at': delivery.delivery_time,
                    'driver_name': delivery.driver.user.username if delivery.driver else None,
                    'driver_phone': delivery.driver.user.phone if delivery.driver else None,
                    'driver_photo': delivery.driver.photo.url if delivery.driver and delivery.driver.photo else None,
                    'driver_rating': str(delivery.driver.rating) if delivery.driver else None,
                    'motorcycle': motorcycle,
                    'owner': owner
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
            # For rides, use final_price if available, otherwise estimated_price
            ride_spending = rides.filter(status='COMPLETED').aggregate(
                total=Sum(Case(
                    When(final_price__isnull=False, then=F('final_price')),
                    default=F('estimated_price')
                ))
            )['total'] or 0
            delivery_spending = deliveries.filter(status='DELIVERED').aggregate(total=Sum('cost'))['total'] or 0
            total_spent = ride_spending + delivery_spending
            
            # Get favorite drivers (drivers used most frequently)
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
        description='Report a problem or issue - sends message to admins with ride/delivery, driver, motorcycle, and owner details',
        request=ProblemReportSerializer,
        examples=[
            OpenApiExample(
                'Report Problem with Ride',
                value={
                    "message": "The driver was rude and the motorcycle was in poor condition",
                    "ride_id": 5
                }
            ),
            OpenApiExample(
                'Report Problem with Delivery',
                value={
                    "message": "Package was damaged during delivery",
                    "delivery_id": 10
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
        
        message_content = serializer.validated_data['message']
        ride_id = serializer.validated_data.get('ride_id')
        delivery_id = serializer.validated_data.get('delivery_id')
        
        # Build detailed problem report
        problem_details = []
        problem_details.append(f"📢 Problem Report from {user.username} ({user.phone})")
        problem_details.append(f"\n💬 Message: {message_content}\n")
        
        ride = None
        delivery = None
        driver = None
        motorcycle = None
        owner = None
        
        # Get ride details if provided
        if ride_id:
            ride = Ride.objects.filter(id=ride_id).select_related(
                'driver__user', 'driver__motorcycle__owner__user'
            ).first()
            
            if ride:
                problem_details.append(f"🚗 Ride ID: {ride.id}")
                problem_details.append(f"   Status: {ride.status}")
                problem_details.append(f"   Cost: {ride.final_price or ride.estimated_price}")
                problem_details.append(f"   Created: {ride.created_at.strftime('%Y-%m-%d %H:%M')}")
                
                if ride.driver:
                    driver = ride.driver
                    problem_details.append(f"\n👤 Driver: {driver.user.username} ({driver.user.phone})")
                    problem_details.append(f"   License: {driver.driver_license}")
                    problem_details.append(f"   Rating: {driver.rating}/5.0")
                    
                    if driver.motorcycle:
                        motorcycle = driver.motorcycle
                        problem_details.append(f"\n🏍️ Motorcycle: {motorcycle.brand} {motorcycle.color}")
                        problem_details.append(f"   Plate: {motorcycle.plate_number}")
                        problem_details.append(f"   Self-owned: {motorcycle.is_self_owned}")
                        
                        if motorcycle.owner:
                            owner = motorcycle.owner
                            problem_details.append(f"\n🏢 Owner: {owner.user.username} ({owner.user.phone})")
                            if owner.company_name:
                                problem_details.append(f"   Company: {owner.company_name}")
        
        # Get delivery details if provided
        if delivery_id:
            delivery = Delivery.objects.filter(id=delivery_id).select_related(
                'driver__user', 'driver__motorcycle__owner__user'
            ).first()
            
            if delivery:
                problem_details.append(f"📦 Delivery ID: {delivery.id}")
                problem_details.append(f"   Status: {delivery.status}")
                problem_details.append(f"   Cost: {delivery.cost}")
                problem_details.append(f"   Recipient: {delivery.recipient_name}")
                problem_details.append(f"   Created: {delivery.created_at.strftime('%Y-%m-%d %H:%M')}")
                
                if delivery.driver:
                    driver = delivery.driver
                    problem_details.append(f"\n👤 Driver: {driver.user.username} ({driver.user.phone})")
                    problem_details.append(f"   License: {driver.driver_license}")
                    problem_details.append(f"   Rating: {driver.rating}/5.0")
                    
                    if driver.motorcycle:
                        motorcycle = driver.motorcycle
                        problem_details.append(f"\n🏍️ Motorcycle: {motorcycle.brand} {motorcycle.color}")
                        problem_details.append(f"   Plate: {motorcycle.plate_number}")
                        problem_details.append(f"   Self-owned: {motorcycle.is_self_owned}")
                        
                        if motorcycle.owner:
                            owner = motorcycle.owner
                            problem_details.append(f"\n🏢 Owner: {owner.user.username} ({owner.user.phone})")
                            if owner.company_name:
                                problem_details.append(f"   Company: {owner.company_name}")
        
        formatted_message = "\n".join(problem_details)
        
        # Send message to all admins
        from notifications.models import Notification
        from .models import Admin
        
        admins = Admin.objects.select_related('user').all()
        messages_sent = 0
        
        for admin in admins:
            # Create message
            Message.objects.create(
                sender=user,
                recipient=admin.user,
                content=formatted_message,
                ride=ride,
            )
            
            # Create notification
            Notification.objects.create(
                user=admin.user,
                type='REPORT_SUBMITTED',
                title='⚠️ New Problem Report',
                message=f'Problem reported by {user.username}: {message_content[:50]}...',
                ride=ride
            )
            messages_sent += 1
        
        return Response({
            'message': 'Problem reported successfully',
            'messages_sent': messages_sent,
            'admins_notified': admins.count()
        }, status=status.HTTP_201_CREATED)
