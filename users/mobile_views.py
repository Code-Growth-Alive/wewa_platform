from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.contrib.auth import authenticate
from django.core.cache import cache
from django.conf import settings
from .serializers import (
    RegisterSerializer, UserSerializer, CustomerDriverLoginSerializer,
    RequestOTPSerializer, VerifyOTPLoginSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer
)
from .models import User
from .otp_utils import send_login_otp, verify_otp, send_password_reset_otp, generate_otp, store_otp
from .password_reset_tokens import (
    create_password_reset_token,
    get_token_user_id,
    invalidate_password_reset_token
)
from .send_email_phone import send_email, send_sms


def build_otp_response_payload(message, user_id, otp, sms_sent, **extra):
    payload = {
        'message': message,
        'user_id': user_id,
        'otp_sent': sms_sent,
        'expires_in': 600,
        **extra,
    }

    if settings.DEBUG:
        payload['otp'] = otp

    return payload


def build_auth_payload(user, message='Login successful'):
    refresh = RefreshToken.for_user(user)
    return {
        'message': message,
        'user': UserSerializer(user).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    }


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
                    "username": "johndoe",
                    "email": "client@example.com",
                    "phone": "+243123456789",
                    "password": "SecurePass123!",
                    "password_confirm": "SecurePass123!",
                    "role": "CUSTOMER",
                    "national_id": "CN123456"
                }
            ),
            OpenApiExample(
                'Driver Registration',
                value={
                    "username": "driver_john",
                    "email": "driver@example.com",
                    "phone": "+243987654321",
                    "password": "SecurePass123!",
                    "password_confirm": "SecurePass123!",
                    "role": "DRIVER",
                    "national_id": "DR123456",
                    "driver_license": "DL987654"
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
        from django_q.tasks import async_task
        async_task('notifications.tasks.notify_user_registration', user.id, user.role)
        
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
    """Login with password and request OTP verification (mobile) - For CUSTOMER and DRIVER"""
    permission_classes = [AllowAny]
    serializer_class = CustomerDriverLoginSerializer

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Login CUSTOMER/DRIVER and get OTP',
        description='Authenticate customer or driver with username/phone and password, then receive OTP for verification',
        request=CustomerDriverLoginSerializer,
        examples=[
            OpenApiExample(
                'Login with Username',
                value={
                    "login": "johndoe",
                    "password": "SecurePass123!"
                }
            ),
            OpenApiExample(
                'Login with Phone',
                value={
                    "login": "+243123456789",
                    "password": "SecurePass123!"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='OTP generated for verification'),
            401: OpenApiResponse(description='Invalid credentials')
        }
    )
    def post(self, request):
        # Validate credentials using CustomerDriverLoginSerializer
        serializer = CustomerDriverLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']

        bypass = getattr(settings, 'BYPASS_OTP', False)
        print(f'[MobileLoginView] BYPASS_OTP = {bypass} (type: {type(bypass).__name__})')
        if bypass:
            return Response(build_auth_payload(
                user,
                'Login successful. OTP bypass is enabled for this environment.'
            ), status=status.HTTP_200_OK)
        
        # Password is correct, generate OTP for additional verification
        success, otp = send_login_otp(user)
        
        return Response(build_otp_response_payload(
            'Password verified. OTP sent by SMS for final verification.',
            user.id,
            otp,
            success,
            requires_otp=True
        ), status=status.HTTP_200_OK)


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
        if not getattr(settings, 'BYPASS_OTP', False) and not verify_otp(user.id, otp, purpose='login'):
            return Response(
                {'error': 'Invalid or expired OTP'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(build_auth_payload(user), status=status.HTTP_200_OK)


class MobileForgotPasswordView(APIView):
    """Request password reset OTP (mobile)"""
    permission_classes = [AllowAny]
    serializer_class = ForgotPasswordSerializer

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Request password reset',
        description='Generate OTP for password reset (OTP returned in response)',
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
            200: OpenApiResponse(description='OTP generated successfully'),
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
        
        if getattr(settings, 'BYPASS_OTP', False):
            return Response({
                'message': 'OTP bypassed for this environment.',
                'user_id': user.id,
                'expires_in': 600,
                'reset_token': create_password_reset_token(user),
                'token_expires_in': 900
            }, status=status.HTTP_200_OK)

        # Generate OTP for password reset
        success, otp = send_password_reset_otp(user)
        reset_token = create_password_reset_token(user)

        if user.email:
            send_email(
                user.email,
                'WEWA password reset',
                f'Use this password reset token within 15 minutes: {reset_token}'
            )
        elif user.phone:
            send_sms(user.phone, f'Votre token WEWA de reset expire dans 15 minutes: {reset_token}')
        
        return Response(build_otp_response_payload(
            'OTP sent successfully',
            user.id,
            otp,
            success,
            reset_token=reset_token,
            token_expires_in=900
        ), status=status.HTTP_200_OK)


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
        reset_token = request.data.get('reset_token')
        user_id = request.data.get('user_id')
        otp = request.data.get('otp')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        if not all([new_password, confirm_password]) or not (reset_token or (user_id and otp)):
            return Response(
                {'error': 'new_password, confirm_password, and reset_token or user_id+otp are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if new_password != confirm_password:
            return Response(
                {'error': 'Passwords do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if reset_token:
            user_id = get_token_user_id(reset_token)
            if not user_id:
                return Response(
                    {'error': 'Invalid or expired reset token'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        elif not getattr(settings, 'BYPASS_OTP', False) and not verify_otp(user_id, otp, purpose='password_reset'):
            return Response(
                {'error': 'Invalid or expired OTP'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Reset password
        try:
            user = User.objects.get(id=user_id)
            user.set_password(new_password)
            user.save()
            if reset_token:
                invalidate_password_reset_token(reset_token)
            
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
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Mobile Auth'],
        summary='Logout user',
        description='Logout endpoint without token validation (client-side logout)',
        auth=[],
        request=None,
        responses={
            200: OpenApiResponse(description='Logout successful')
        }
    )
    def post(self, request):
        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )
