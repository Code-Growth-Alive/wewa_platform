from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from django.conf import settings
import random
from django.core.cache import cache

from rest_framework import serializers as drf_serializers

from .serializers import (
    AdminOwnerLoginSerializer, UserSerializer,
    ChangePasswordSerializer, ForgotPasswordSerializer
)
from .models import User
from .password_reset_tokens import create_password_reset_token, invalidate_password_reset_token
from .send_email_phone import send_email


class AccountVerifySerializer(drf_serializers.Serializer):
    user_id = drf_serializers.IntegerField()
    is_verified = drf_serializers.BooleanField()

    def validate_user_id(self, value):
        try:
            user = User.objects.get(id=value)
            if user.role not in ['ADMIN', 'OWNER']:
                raise drf_serializers.ValidationError('User is not an admin or owner')
            return value
        except User.DoesNotExist:
            raise drf_serializers.ValidationError('User not found')


class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Admin Authentication'],
        summary='Login ADMIN/OWNER',
        description='Authenticate an administrator or owner by email or phone and receive JWT tokens.',
        request=AdminOwnerLoginSerializer,
        examples=[
            OpenApiExample(
                'Login with Email',
                value={
                    "login": "admin@example.com",
                    "password": "SecurePass123!"
                }
            ),
            OpenApiExample(
                'Login with Phone',
                value={
                    "login": "+243983728624",
                    "password": "SecurePass123!"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Login successful'),
            400: OpenApiResponse(description='Invalid credentials')
        }
    )
    def post(self, request):
        serializer = AdminOwnerLoginSerializer(data=request.data)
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


class AdminLogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Admin Authentication'],
        summary='Logout ADMIN/OWNER',
        description='Blacklist the refresh token for admin/owner logout.',
        responses={
            205: OpenApiResponse(description='Logout successful'),
            400: OpenApiResponse(description='Invalid token')
        }
    )
    def post(self, request):
        if request.user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Only administrators and owners can use this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logout successful'}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AdminForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Admin Authentication'],
        summary='Forgot password ADMIN/OWNER',
        description='Send password reset token to admin/owner email.',
        request=ForgotPasswordSerializer,
        examples=[
            OpenApiExample(
                'Forgot Password Example',
                value={
                    "email": "admin@example.com"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Reset token sent to email'),
            404: OpenApiResponse(description='User not found')
        }
    )
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data.get('email')

        if not email:
            return Response(
                {'error': 'Email is required for admin/owner password reset'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'This password reset method is only for administrators and owners'},
                status=status.HTTP_403_FORBIDDEN
            )

        if getattr(settings, 'BYPASS_OTP', False):
            return Response({
                'message': 'OTP bypassed for this environment.',
                'user_id': user.id,
                'expires_in': 600,
                'reset_token': create_password_reset_token(user),
                'token_expires_in': 900
            }, status=status.HTTP_200_OK)

        otp = str(random.randint(100000, 999999))

        cache_key = f'password_reset_otp_{user.id}'
        cache.set(cache_key, otp, timeout=600)
        reset_token = create_password_reset_token(user)

        if user.email:
            send_email(
                user.email,
                'WEWA Admin Password Reset',
                f'Your password reset OTP is {otp}. Use this reset token within 15 minutes: {reset_token}'
            )

        payload = {
            'message': 'OTP sent to your email',
            'user_id': user.id,
            'otp_sent': True,
            'expires_in': 600,
            'reset_token': reset_token,
            'token_expires_in': 900
        }

        if settings.DEBUG:
            payload['otp'] = otp

        return Response(payload, status=status.HTTP_200_OK)


class AdminChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Admin Authentication'],
        summary='Change password ADMIN/OWNER',
        description='Change the password for an authenticated admin or owner.',
        request=ChangePasswordSerializer,
        responses={
            200: OpenApiResponse(description='Password changed successfully'),
            400: OpenApiResponse(description='Invalid old password or validation error')
        }
    )
    def post(self, request):
        if request.user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Only administrators and owners can use this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )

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

        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class AdminAccountVerifyView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Admin Management'],
        summary='Verify/Unverify ADMIN/OWNER account',
        description='Verify or unverify an admin or owner account. Only admins and owners can verify. Only superusers can unverify.',
        request=AccountVerifySerializer,
        examples=[
            OpenApiExample(
                'Verify Account',
                value={
                    "user_id": 2,
                    "is_verified": True
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Account verification status updated'),
            400: OpenApiResponse(description='Validation error'),
            403: OpenApiResponse(description='Permission denied')
        }
    )
    def post(self, request):
        if request.user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Only administrators and owners can verify accounts'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = AccountVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_id = serializer.validated_data['user_id']
        is_verified = serializer.validated_data['is_verified']

        try:
            target_user = User.objects.get(id=target_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if target_user.role not in ['ADMIN', 'OWNER']:
            return Response(
                {'error': 'Only admin and owner accounts can be verified through this endpoint'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if request.user.id == target_id:
            return Response(
                {'error': 'You cannot verify/unverify yourself'},
                status=status.HTTP_403_FORBIDDEN
            )

        if not is_verified and not request.user.is_superuser:
            return Response(
                {'error': 'Only superusers can unverify accounts'},
                status=status.HTTP_403_FORBIDDEN
            )

        target_user.is_admin_verified = is_verified
        target_user.save()

        action = 'verified' if is_verified else 'unverified'
        return Response(
            {
                'message': f'{target_user.get_role_display()} {target_user.email} has been {action} successfully',
                'user_id': target_id,
                'is_verified': is_verified
            },
            status=status.HTTP_200_OK
        )
