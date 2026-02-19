from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.contrib.auth import authenticate
from django.core.cache import cache
from .serializers import (
    RegisterSerializer, UserSerializer, 
    RequestOTPSerializer, VerifyOTPLoginSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer
)
from .models import User
from .otp_utils import send_login_otp, verify_otp, send_password_reset_otp, generate_otp, store_otp


class MobileRegisterView(APIView):
    """Register new user (mobile)"""
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Register new user',
        description='Create a new user account for mobile app',
        request=RegisterSerializer,
        examples=[
            OpenApiExample(
                'Customer Registration',
                value={
                    "email": "client@example.com",
                    "phone": "+243123456789",
                    "password": "SecurePass123!",
                    "password_confirm": "SecurePass123!",
                    "role": "CUSTOMER",
                    "national_id": "CN123456"
                }
            )
        ],
        responses={
            201: OpenApiResponse(description='User created successfully'),
            400: OpenApiResponse(description='Validation error')
        }
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Notify admins about new user registration
        from notifications.tasks import notify_user_registration
        notify_user_registration.delay(user.id, user.role)
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Account created successfully'
        }, status=status.HTTP_201_CREATED)


class MobileLoginView(APIView):
    """Login with password and request OTP verification (mobile)"""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Login and request OTP',
        description='Authenticate with email/phone and password, then receive OTP for verification',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'email': {'type': 'string', 'format': 'email'},
                    'phone': {'type': 'string'},
                    'password': {'type': 'string'}
                },
                'required': ['password']
            }
        },
        examples=[
            OpenApiExample(
                'Login with Email',
                value={
                    "email": "client@example.com",
                    "password": "SecurePass123!"
                }
            ),
            OpenApiExample(
                'Login with Phone',
                value={
                    "phone": "+243123456789",
                    "password": "SecurePass123!"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='OTP sent for verification'),
            401: OpenApiResponse(description='Invalid credentials')
        }
    )
    def post(self, request):
        email = request.data.get('email')
        phone = request.data.get('phone')
        password = request.data.get('password')
        
        if not password:
            return Response(
                {'error': 'Password is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not email and not phone:
            return Response(
                {'error': 'Email or phone is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find user
        try:
            if email:
                user = User.objects.get(email=email)
            else:
                user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Verify password
        if not user.check_password(password):
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Password is correct, send OTP for additional verification
        success, otp = send_login_otp(user)
        
        if not success:
            return Response(
                {'error': 'Failed to send OTP. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'message': 'Password verified. OTP sent to your email and phone for final verification.',
            'user_id': user.id,
            'requires_otp': True,
            'expires_in': 600
        }, status=status.HTTP_200_OK)


class MobileVerifyOTPView(APIView):
    """Verify OTP and complete login (mobile)"""
    permission_classes = [AllowAny]
    serializer_class = VerifyOTPLoginSerializer

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Verify OTP and complete login',
        description='Verify OTP code to complete authentication and receive JWT tokens',
        request=VerifyOTPLoginSerializer,
        examples=[
            OpenApiExample(
                'Verify OTP',
                value={
                    "identifier": "client@example.com",
                    "otp": "123456"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Login successful'),
            400: OpenApiResponse(description='Invalid or expired OTP')
        }
    )
    def post(self, request):
        serializer = VerifyOTPLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        identifier = serializer.validated_data['identifier']
        otp = serializer.validated_data['otp']
        
        # Find user
        user = None
        try:
            if '@' in identifier:
                user = User.objects.get(email=identifier)
            else:
                user = User.objects.get(phone=identifier)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verify OTP
        if not verify_otp(user.id, otp, purpose='login'):
            return Response(
                {'error': 'Invalid or expired OTP'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # OTP verified, generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Login successful',
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)


class MobileForgotPasswordView(APIView):
    """Request password reset OTP (mobile)"""
    permission_classes = [AllowAny]
    serializer_class = ForgotPasswordSerializer

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Request password reset',
        description='Send OTP to user email/phone for password reset',
        request=ForgotPasswordSerializer,
        examples=[
            OpenApiExample(
                'Forgot Password',
                value={
                    "email": "client@example.com"
                }
            )
        ],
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
        
        # Send OTP for password reset
        success, otp = send_password_reset_otp(user)
        
        if not success:
            return Response(
                {'error': 'Failed to send OTP. Please try again.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'message': 'OTP sent successfully',
            'user_id': user.id,
            'expires_in': 600
        }, status=status.HTTP_200_OK)


class MobileResetPasswordView(APIView):
    """Reset password with OTP verification (mobile)"""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Reset password with OTP',
        description='Reset user password after verifying OTP',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'user_id': {'type': 'integer'},
                    'otp': {'type': 'string', 'minLength': 6, 'maxLength': 6},
                    'new_password': {'type': 'string', 'minLength': 8},
                    'confirm_password': {'type': 'string', 'minLength': 8}
                },
                'required': ['user_id', 'otp', 'new_password', 'confirm_password']
            }
        },
        examples=[
            OpenApiExample(
                'Reset Password',
                value={
                    "user_id": 123,
                    "otp": "123456",
                    "new_password": "NewSecure123!",
                    "confirm_password": "NewSecure123!"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Password reset successfully'),
            400: OpenApiResponse(description='Invalid OTP or passwords do not match')
        }
    )
    def post(self, request):
        user_id = request.data.get('user_id')
        otp = request.data.get('otp')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        if not all([user_id, otp, new_password, confirm_password]):
            return Response(
                {'error': 'All fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_password != confirm_password:
            return Response(
                {'error': 'Passwords do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify OTP
        if not verify_otp(user_id, otp, purpose='password_reset'):
            return Response(
                {'error': 'Invalid or expired OTP'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Reset password
        try:
            user = User.objects.get(id=user_id)
            user.set_password(new_password)
            user.save()
            
            return Response({
                'message': 'Password reset successfully. You can now login with your new password.'
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class MobileLogoutView(APIView):
    """Logout user (mobile)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Logout user',
        description='Blacklist the refresh token to logout',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'refresh': {'type': 'string'}
                },
                'required': ['refresh']
            }
        },
        responses={
            205: OpenApiResponse(description='Logout successful'),
            400: OpenApiResponse(description='Invalid token')
        }
    )
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response(
                    {'error': 'Refresh token is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response(
                {'message': 'Logout successful'},
                status=status.HTTP_205_RESET_CONTENT
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
