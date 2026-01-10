from rest_framework import status, generics, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter
from django.core.cache import cache
from django.utils.crypto import get_random_string
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import api_view, permission_classes
from motorcycles.models import Motorcycle
from users.models import Driver
from .serializers import (
    ForgotPasswordSerializer, 
    VerifyOTPSerializer, 
    ResetPasswordSerializer, RegisterSerializer, LoginSerializer, UserSerializer, 
    ChangePasswordSerializer, DriverSelfManageSerializer
)
from .models import User
import random


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Authentication'],
        summary='Register a new user',
        description='Create a new user account (Customer, Driver, Owner, or Admin)',
        responses={
            201: OpenApiResponse(description='User created successfully'),
            400: OpenApiResponse(description='Validation error')
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    @extend_schema(
        tags=['Authentication'],
        summary='Login user',
        description='Authenticate user and return JWT tokens',
        request=LoginSerializer,
        responses={
            200: OpenApiResponse(description='Login successful'),
            400: OpenApiResponse(description='Invalid credentials')
        }
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Authentication'],
        summary='Logout user',
        description='Blacklist the refresh token',
        request={'refresh': 'string'},
        responses={
            205: OpenApiResponse(description='Logout successful'),
            400: OpenApiResponse(description='Invalid token')
        }
    )
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logout successful'}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['User Profile'],
        summary='Get user profile',
        description='Retrieve authenticated user profile',
        responses={200: UserSerializer}
    )
    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        tags=['User Profile'],
        summary='Update user profile',
        description='Update authenticated user information',
        responses={200: UserSerializer}
    )
    def put(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['User Profile'],
        summary='Change password',
        description='Change authenticated user password',
        request=ChangePasswordSerializer,
        responses={
            200: OpenApiResponse(description='Password changed successfully'),
            400: OpenApiResponse(description='Invalid old password')
        }
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'error': 'Old password is incorrect'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({'message': 'Password changed successfully'}, status=status.HTTP_200_OK)
    
class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Authentication'],
        summary='Request password reset',
        description='Send OTP to user email/phone for password reset',
        request=ForgotPasswordSerializer,
        responses={
            200: OpenApiResponse(description='OTP sent successfully'),
            404: OpenApiResponse(description='User not found')
        }
    )
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        identifier = serializer.validated_data.get('email') or serializer.validated_data.get('phone')
        
        try:
            if serializer.validated_data.get('email'):
                user = User.objects.get(email=identifier)
            else:
                user = User.objects.get(phone=identifier)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        
        # Store OTP in cache for 10 minutes
        cache_key = f'password_reset_otp_{user.id}'
        cache.set(cache_key, otp, timeout=600)
        
        # TODO: Send OTP via email/SMS
        # For now, return it in response (REMOVE IN PRODUCTION)
        
        return Response({
            'message': 'OTP sent successfully',
            'user_id': user.id,
            'otp': otp  # REMOVE THIS IN PRODUCTION
        }, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Authentication'],
        summary='Verify OTP',
        description='Verify the OTP sent for password reset',
        request=VerifyOTPSerializer,
        responses={
            200: OpenApiResponse(description='OTP verified successfully'),
            400: OpenApiResponse(description='Invalid or expired OTP')
        }
    )
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user_id = serializer.validated_data['user_id']
        otp = serializer.validated_data['otp']
        
        cache_key = f'password_reset_otp_{user_id}'
        cached_otp = cache.get(cache_key)
        
        if not cached_otp or cached_otp != otp:
            return Response(
                {'error': 'Invalid or expired OTP'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generate reset token
        reset_token = get_random_string(64)
        reset_token_key = f'password_reset_token_{user_id}'
        cache.set(reset_token_key, reset_token, timeout=600)  # 10 minutes
        
        # Delete OTP
        cache.delete(cache_key)
        
        return Response({
            'message': 'OTP verified successfully',
            'reset_token': reset_token
        }, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Authentication'],
        summary='Reset password',
        description='Reset user password with verified token',
        request=ResetPasswordSerializer,
        responses={
            200: OpenApiResponse(description='Password reset successfully'),
            400: OpenApiResponse(description='Invalid or expired token')
        }
    )
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user_id = serializer.validated_data['user_id']
        reset_token = serializer.validated_data['reset_token']
        new_password = serializer.validated_data['new_password']
        
        reset_token_key = f'password_reset_token_{user_id}'
        cached_token = cache.get(reset_token_key)
        
        if not cached_token or cached_token != reset_token:
            return Response(
                {'error': 'Invalid or expired reset token'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
            user.set_password(new_password)
            user.save()
            
            # Delete reset token
            cache.delete(reset_token_key)
            
            return Response({
                'message': 'Password reset successfully'
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        

class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = []
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_verified', 'is_active']
    search_fields = ['email', 'phone', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'email', 'role']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='List all users',
        description='Get list of all users with filtering by role, verification status, and search',
        parameters=[
            OpenApiParameter(
                name='role',
                description='Filter by user role (CUSTOMER, DRIVER, OWNER, ADMIN)',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='is_verified',
                description='Filter by verification status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='is_active',
                description='Filter by active status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='search',
                description='Search by email, phone, first name, or last name',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='ordering',
                description='Order by field (created_at, email, role). Prefix with - for descending',
                required=False,
                type=str
            ),
        ],
        responses={200: UserSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['User Management'],
        summary='Retrieve, update, or delete a user',
        description='Get, update, or delete user by ID',
        responses={
            200: UserSerializer,
            204: OpenApiResponse(description='User deleted successfully'),
            404: OpenApiResponse(description='User not found')
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)
    
class DriverListView(generics.ListAPIView):
    queryset = User.objects.filter(role='DRIVER')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_verified', 'is_active']
    search_fields = ['email', 'phone', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'email']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='List all drivers',
        description='Get list of all drivers with filtering by verification status and search',
        parameters=[
            OpenApiParameter(
                name='is_verified',
                description='Filter by verification status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='is_active',
                description='Filter by active status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='search',
                description='Search by email, phone, first name, or last name',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='ordering',
                description='Order by field (created_at, email). Prefix with - for descending',
                required=False,
                type=str
            ),
        ],
        responses={200: UserSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
class OwnerListView(generics.ListAPIView):
    queryset = User.objects.filter(role='OWNER')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_verified', 'is_active']
    search_fields = ['email', 'phone', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'email']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='List all owners',
        description='Get list of all owners with filtering by verification status and search',
        parameters=[
            OpenApiParameter(
                name='is_verified',
                description='Filter by verification status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='is_active',
                description='Filter by active status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='search',
                description='Search by email, phone, first name, or last name',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='ordering',
                description='Order by field (created_at, email). Prefix with - for descending',
                required=False,
                type=str
            ),
        ],
        responses={200: UserSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
class CustomerListView(generics.ListAPIView):
    queryset = User.objects.filter(role='CUSTOMER')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_verified', 'is_active']
    search_fields = ['email', 'phone', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'email']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='List all customers',
        description='Get list of all customers with filtering by verification status and search',
        parameters=[
            OpenApiParameter(
                name='is_verified',
                description='Filter by verification status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='is_active',
                description='Filter by active status',
                required=False,
                type=bool
            ),
            OpenApiParameter(
                name='search',
                description='Search by email, phone, first name, or last name',
                required=False,
                type=str
            ),
            OpenApiParameter(
                name='ordering',
                description='Order by field (created_at, email). Prefix with - for descending',
                required=False,
                type=str
            ),
        ],
        responses={200: UserSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_own_motorcycle(request):
    """Driver enregistre sa propre moto"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Seuls les chauffeurs peuvent enregistrer leur propre moto"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        driver = Driver.objects.get(user=request.user)
    except Driver.DoesNotExist:
        return Response(
            {"error": "Profil chauffeur introuvable"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Vérifier si le chauffeur a déjà une moto
    if hasattr(driver, 'motorcycle') and driver.motorcycle:
        return Response(
            {"error": "Vous avez déjà une moto assignée"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = DriverSelfManageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    # Créer la moto auto-gérée
    motorcycle = Motorcycle.objects.create(
        plate_number=serializer.validated_data['plate_number'],
        brand=serializer.validated_data['brand'],
        color=serializer.validated_data.get('color'),
        is_self_owned=True,
        assigned_driver=driver
    )
    
    # Mettre à jour le driver
    driver.is_self_managed = True
    driver.plate_number = motorcycle.plate_number
    driver.own_motorcycle_brand = motorcycle.brand
    driver.own_motorcycle_color = motorcycle.color
    driver.save()
    
    return Response({
        "message": "Moto enregistrée avec succès",
        "motorcycle": {
            "id": motorcycle.id,
            "plate_number": motorcycle.plate_number,
            "brand": motorcycle.brand,
            "color": motorcycle.color
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_own_motorcycle(request):
    """Driver met à jour sa moto"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Accès refusé"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    driver = Driver.objects.get(user=request.user)
    
    if not driver.is_self_managed:
        return Response(
            {"error": "Vous ne gérez pas votre propre moto"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        motorcycle = driver.motorcycle
    except Motorcycle.DoesNotExist:
        return Response(
            {"error": "Moto introuvable"},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if not motorcycle.is_self_owned:
        return Response(
            {"error": "Cette moto n'est pas auto-gérée"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Mettre à jour
    brand = request.data.get('brand')
    color = request.data.get('color')
    
    if brand:
        motorcycle.brand = brand
        driver.own_motorcycle_brand = brand
    
    if color:
        motorcycle.color = color
        driver.own_motorcycle_color = color
    
    motorcycle.save()
    driver.save()
    
    return Response({
        "message": "Moto mise à jour",
        "motorcycle": {
            "id": motorcycle.id,
            "plate_number": motorcycle.plate_number,
            "brand": motorcycle.brand,
            "color": motorcycle.color
        }
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_own_motorcycle(request):
    """Driver supprime sa moto"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Accès refusé"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    driver = Driver.objects.get(user=request.user)
    
    if not driver.is_self_managed:
        return Response(
            {"error": "Vous ne gérez pas votre propre moto"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        motorcycle = driver.motorcycle
        
        if not motorcycle.is_self_owned:
            return Response(
                {"error": "Cette moto n'est pas auto-gérée"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        motorcycle.delete()
        
        driver.is_self_managed = False
        driver.plate_number = None
        driver.own_motorcycle_brand = None
        driver.own_motorcycle_color = None
        driver.save()
        
        return Response({
            "message": "Moto supprimée avec succès"
        })
    except Motorcycle.DoesNotExist:
        return Response(
            {"error": "Moto introuvable"},
            status=status.HTTP_404_NOT_FOUND
        )