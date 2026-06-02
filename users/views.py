from rest_framework import status, generics, filters, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter, OpenApiExample, inline_serializer
from rest_framework import serializers
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Avg, Sum, Q
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.core.cache import cache
from django.conf import settings
from datetime import timedelta
import random
from .serializers import (
    RegisterSerializer, LoginSerializer, AdminOwnerLoginSerializer, UserSerializer, UserCompleteSerializer,
    ChangePasswordSerializer, DriverSelfManageSerializer, UpdateLocationSerializer,
    DriverAvailabilitySerializer, CustomerProfileSerializer, DriverProfileSerializer,
    OwnerProfileSerializer, ForgotPasswordSerializer, VerifyOTPSerializer, 
    ResetPasswordSerializer, AdminVerificationSerializer
)
from .models import User, Driver, Owner, Customer
from .password_reset_tokens import (
    create_password_reset_token,
    get_token_user_id,
    invalidate_password_reset_token
)
from .send_email_phone import send_email, send_sms
from motorcycles.models import Motorcycle
from rides.models import Ride, Delivery


class StandardResultsPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class RegisterView(generics.CreateAPIView):
    """Enregistrement d'un nouvel utilisateur"""
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Authentication'],
        summary='Créer un nouveau compte utilisateur',
        description='Enregistrer un nouvel utilisateur dans le système WEWA.',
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
            201: OpenApiResponse(description='Utilisateur créé avec succès'),
            400: OpenApiResponse(description='Erreur de validation')
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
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
            'message': 'Compte créé avec succès'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Connexion utilisateur pour ADMIN et OWNER (authentification par email)"""
    permission_classes = [AllowAny]
    serializer_class = AdminOwnerLoginSerializer

    @extend_schema(
        tags=['Authentication'],
        summary='Connexion ADMIN/OWNER',
        description='Authentifier un administrateur ou propriétaire par email et obtenir les tokens JWT.',
        request=AdminOwnerLoginSerializer,
        examples=[
            OpenApiExample(
                'Login Example',
                value={
                    "login": "admin@example.com",
                    "password": "SecurePass123!"
                }
            )
        ],
        
        responses={
            200: OpenApiResponse(description='Connexion réussie'),
            400: OpenApiResponse(description='Email ou mot de passe incorrect')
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


class AdminVerificationView(APIView):
    """View to verify or unverify admin users"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Admin Management'],
        summary='Verify/Unverify Admin',
        description='Verify or unverify an admin user. Only admins can verify. Only superusers can unverify.',
        request=AdminVerificationSerializer,
        responses={
            200: OpenApiResponse(description='Admin verification status updated'),
            400: OpenApiResponse(description='Validation error'),
            403: OpenApiResponse(description='Permission denied')
        }
    )
    def post(self, request):
        serializer = AdminVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if requester is admin
        if request.user.role != 'ADMIN':
            return Response(
                {'error': 'Only admins can verify other admins'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        admin_id = serializer.validated_data['admin_id']
        is_verified = serializer.validated_data['is_verified']
        
        # Get the admin to be verified/unverified
        try:
            admin_user = User.objects.get(id=admin_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Admin user not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Prevent admin from verifying themselves
        if request.user.id == admin_id:
            return Response(
                {'error': 'You cannot verify/unverify yourself'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Only superusers can unverify
        if not is_verified and not request.user.is_superuser:
            return Response(
                {'error': 'Only superusers can unverify admins'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update verification status
        admin_user.is_admin_verified = is_verified
        admin_user.save()
        
        action = 'verified' if is_verified else 'unverified'
        return Response(
            {
                'message': f'Admin {admin_user.email} has been {action} successfully',
                'admin_id': admin_id,
                'is_verified': is_verified
            },
            status=status.HTTP_200_OK
        )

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
        
        if getattr(settings, 'BYPASS_OTP', False):
            return Response({
                'message': 'OTP bypassed for this environment.',
                'user_id': user.id,
                'expires_in': 600,
                'reset_token': create_password_reset_token(user),
                'token_expires_in': 900
            }, status=status.HTTP_200_OK)

        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        
        # Store OTP in cache for 10 minutes
        cache_key = f'password_reset_otp_{user.id}'
        cache.set(cache_key, otp, timeout=600)
        reset_token = create_password_reset_token(user)
        
        sms_sent = send_sms(
            user.phone,
            f"Votre code WEWA de réinitialisation du mot de passe est {otp}. Il expire dans 10 minutes."
        ) if user.phone else False
        if user.email:
            send_email(
                user.email,
                'WEWA password reset',
                f'Use this password reset token within 15 minutes: {reset_token}'
            )

        payload = {
            'message': 'OTP sent successfully',
            'user_id': user.id,
            'otp_sent': sms_sent,
            'expires_in': 600,
            'reset_token': reset_token,
            'token_expires_in': 900
        }

        if settings.DEBUG:
            payload['otp'] = otp

        return Response(payload, status=status.HTTP_200_OK)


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
        print(settings.BYPASS_OTP)
        if not getattr(settings, 'BYPASS_OTP', False):
            cache_key = f'password_reset_otp_{user_id}'
            cached_otp = cache.get(cache_key)
            
            if not cached_otp or cached_otp != otp:
                return Response(
                    {'error': 'Invalid or expired OTP'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            # Delete OTP after successful verification
            cache.delete(cache_key)
        
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        reset_token = create_password_reset_token(user)
        
        return Response({
            'message': 'OTP verified successfully',
            'reset_token': reset_token,
            'token_expires_in': 900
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
        
        token_user_id = get_token_user_id(reset_token)
        if token_user_id != user_id:
            return Response(
                {'error': 'Invalid or expired reset token'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(id=user_id)
            user.set_password(new_password)
            user.save()
            
            invalidate_password_reset_token(reset_token)
            
            return Response({
                'message': 'Password reset successfully'
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        


class ProfileView(generics.RetrieveUpdateAPIView):
    """Profil utilisateur complet"""
    serializer_class = UserCompleteSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['User Profile'],
        summary='Obtenir le profil complet',
        description='Récupère le profil détaillé de l\'utilisateur connecté avec toutes ses données.',
        responses={200: UserCompleteSerializer}
    )
    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        tags=['User Profile'],
        summary='Mettre à jour le profil',
        description='Modifier les informations du profil utilisateur',
        responses={200: UserCompleteSerializer}
    )
    def put(self, request, *args, **kwargs):
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def get_object(self):
        return self.request.user


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet complet pour la gestion des utilisateurs
    
    Permet de lister, rechercher, filtrer et obtenir les détails de tous les utilisateurs.
    Inclut la pagination et des statistiques détaillées.
    """
    queryset = User.objects.all().select_related(
        'customer_profile', 'driver_profile', 'owner_profile', 'admin_profile'
    )
    serializer_class = UserCompleteSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_verified', 'is_active']
    search_fields = ['email', 'phone']
    ordering_fields = ['created_at', 'email', 'role']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='Liste de tous les utilisateurs',
        description='''
        Récupère la liste complète des utilisateurs avec pagination.
        
        **Filtres disponibles:**
        - role: CUSTOMER, DRIVER, OWNER, ADMIN
        - is_verified: true/false
        - is_active: true/false
        
        **Recherche:**
        - Rechercher par email ou téléphone
        
        **Tri:**
        - created_at, email, role (préfixer par - pour ordre décroissant)
        
        **Pagination:**
        - page: Numéro de page
        - page_size: Nombre d'éléments par page (max 100)
        ''',
        parameters=[
            OpenApiParameter(name='role', description='Filtrer par rôle', required=False, type=str),
            OpenApiParameter(name='is_verified', description='Filtrer par statut de vérification', required=False, type=bool),
            OpenApiParameter(name='is_active', description='Filtrer par statut actif', required=False, type=bool),
            OpenApiParameter(name='search', description='Rechercher par email ou téléphone', required=False, type=str),
            OpenApiParameter(name='ordering', description='Trier par champ', required=False, type=str),
            OpenApiParameter(name='page', description='Numéro de page', required=False, type=int),
            OpenApiParameter(name='page_size', description='Éléments par page', required=False, type=int),
        ],
        responses={200: UserCompleteSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=['User Management'],
        summary='Détails d\'un utilisateur',
        description='Récupère toutes les informations détaillées d\'un utilisateur spécifique',
        responses={200: UserCompleteSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques globales des utilisateurs',
        description='''
        Statistiques complètes sur tous les utilisateurs du système.
        
        **Inclut:**
        - Nombre total d'utilisateurs par rôle
        - Utilisateurs actifs vs inactifs
        - Utilisateurs vérifiés vs non vérifiés
        - Nouveaux utilisateurs (7 derniers jours)
        - Nouveaux utilisateurs (30 derniers jours)
        - Taux de croissance
        ''',
        responses={
            200: OpenApiResponse(description='Statistiques des utilisateurs')
        }
    )

    def stats(self, request):
        """Statistiques globales des utilisateurs"""
        now = timezone.now()
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)
        
        total_users = User.objects.count()
        
        stats = {
            'total_users': total_users,
            'by_role': {
                'customers': User.objects.filter(role='CUSTOMER').count(),
                'drivers': User.objects.filter(role='DRIVER').count(),
                'owners': User.objects.filter(role='OWNER').count(),
                'admins': User.objects.filter(role='ADMIN').count(),
            },
            'by_status': {
                'active': User.objects.filter(is_active=True).count(),
                'inactive': User.objects.filter(is_active=False).count(),
                'verified': User.objects.filter(is_verified=True).count(),
                'unverified': User.objects.filter(is_verified=False).count(),
            },
            'growth': {
                'last_7_days': User.objects.filter(created_at__gte=week_ago).count(),
                'last_30_days': User.objects.filter(created_at__gte=month_ago).count(),
            }
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des clients',
        description='''
        Statistiques détaillées sur les clients.
        
        **Inclut:**
        - Nombre total de clients
        - Total des courses effectuées
        - Moyenne de courses par client
        - Rating moyen des clients
        - Clients les plus actifs (top 10)
        ''',
        responses={200: OpenApiResponse(description='Statistiques des clients')}
    )

    def customer_stats(self, request):
        """Statistiques des clients"""
        customers = Customer.objects.all()
        
        stats = {
            'total_customers': customers.count(),
            'total_rides': customers.aggregate(total=Sum('total_rides'))['total'] or 0,
            'average_rides_per_customer': customers.aggregate(avg=Avg('total_rides'))['avg'] or 0,
            'average_rating': customers.aggregate(avg=Avg('rating'))['avg'] or 0,
            'top_customers': list(
                customers.order_by('-total_rides')[:10].values(
                    'user__email', 'total_rides', 'rating'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des chauffeurs',
        description='''
        Statistiques détaillées sur les chauffeurs.
        
        **Inclut:**
        - Nombre total de chauffeurs
        - Chauffeurs disponibles/indisponibles
        - Chauffeurs avec/sans moto
        - Chauffeurs auto-gérés
        - Total des courses effectuées
        - Moyenne de courses par chauffeur
        - Rating moyen
        - Top 10 chauffeurs les plus actifs
        - Top 10 chauffeurs les mieux notés
        ''',
        responses={200: OpenApiResponse(description='Statistiques des chauffeurs')}
    )
    
    def driver_stats(self, request):
        """Statistiques des chauffeurs"""
        drivers = Driver.objects.all()
        
        stats = {
            'total_drivers': drivers.count(),
            'available_drivers': drivers.filter(is_available=True).count(),
            'unavailable_drivers': drivers.filter(is_available=False).count(),
            'drivers_with_motorcycle': drivers.filter(motorcycle__isnull=False).count(),
            'drivers_without_motorcycle': drivers.filter(motorcycle__isnull=True).count(),
            'self_managed_drivers': drivers.filter(is_self_managed=True).count(),
            'total_rides': drivers.aggregate(total=Sum('total_rides'))['total'] or 0,
            'average_rides_per_driver': drivers.aggregate(avg=Avg('total_rides'))['avg'] or 0,
            'average_rating': drivers.aggregate(avg=Avg('rating'))['avg'] or 0,
            'top_drivers_by_rides': list(
                drivers.order_by('-total_rides')[:10].values(
                    'user__email', 'total_rides', 'rating', 'is_available'
                )
            ),
            'top_drivers_by_rating': list(
                drivers.filter(total_rides__gte=5).order_by('-rating')[:10].values(
                    'user__email', 'rating', 'total_rides'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des propriétaires',
        description='''
        Statistiques détaillées sur les propriétaires.
        
        **Inclut:**
        - Nombre total de propriétaires
        - Total des motos enregistrées
        - Moyenne de motos par propriétaire
        - Propriétaires avec le plus de motos (top 10)
        - Motos actives vs inactives
        - Motos assignées vs disponibles
        ''',
        responses={200: OpenApiResponse(description='Statistiques des propriétaires')}
    )
    def owner_stats(self, request):
        """Statistiques des propriétaires"""
        owners = Owner.objects.all()
        motorcycles = Motorcycle.objects.filter(owner__isnull=False)
        
        stats = {
            'total_owners': owners.count(),
            'total_motorcycles': motorcycles.count(),
            'average_motorcycles_per_owner': motorcycles.count() / owners.count() if owners.count() > 0 else 0,
            'active_motorcycles': motorcycles.filter(is_active=True).count(),
            'inactive_motorcycles': motorcycles.filter(is_active=False).count(),
            'assigned_motorcycles': motorcycles.filter(assigned_driver__isnull=False).count(),
            'available_motorcycles': motorcycles.filter(assigned_driver__isnull=True).count(),
            'top_owners': list(
                owners.annotate(
                    motorcycle_count=Count('motorcycles')
                ).order_by('-motorcycle_count')[:10].values(
                    'user__email', 'company_name', 'motorcycle_count'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques d\'activité',
        description='''
        Statistiques d\'activité du système.
        
        **Inclut:**
        - Courses totales (toutes/terminées/en cours/annulées)
        - Livraisons totales par statut
        - Revenus totaux générés
        - Activité par jour de la semaine
        - Activité par heure de la journée
        ''',
        responses={200: OpenApiResponse(description='Statistiques d\'activité')}
    )
    def activity_stats(self, request):
        """Statistiques d'activité"""
        rides = Ride.objects.all()
        deliveries = Delivery.objects.all()
        
        stats = {
            'rides': {
                'total': rides.count(),
                'completed': rides.filter(status='COMPLETED').count(),
                'in_progress': rides.filter(status='IN_PROGRESS').count(),
                'pending': rides.filter(status='PENDING').count(),
                'cancelled': rides.filter(status='CANCELLED').count(),
            },
            'deliveries': {
                'total': deliveries.count(),
                'delivered': deliveries.filter(status='DELIVERED').count(),
                'in_transit': deliveries.filter(status='IN_TRANSIT').count(),
                'picked_up': deliveries.filter(status='PICKED_UP').count(),
                'pending': deliveries.filter(status='PENDING').count(),
                'cancelled': deliveries.filter(status='CANCELLED').count(),
            }
        }
        
        return Response(stats)


# Driver Self-Management Functions

@extend_schema(
    tags=['Driver - Self Management'],
    summary='Enregistrer sa propre moto',
    description='Permet à un chauffeur d\'enregistrer sa propre moto sans passer par un propriétaire.',
    request=DriverSelfManageSerializer,
    examples=[
        OpenApiExample(
            'Register Own Motorcycle',
            value={
                "plate_number": "KIN-999",
                "brand": "Yamaha",
                "color": "Blue"
            }
        )
    ],
    responses={
        201: OpenApiResponse(description='Moto enregistrée avec succès'),
        400: OpenApiResponse(description='Le chauffeur a déjà une moto'),
        403: OpenApiResponse(description='Seuls les chauffeurs peuvent enregistrer leur moto')
    }
)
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
    
    if hasattr(driver, 'motorcycle') and driver.motorcycle:
        return Response(
            {"error": "Vous avez déjà une moto assignée"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = DriverSelfManageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    motorcycle = Motorcycle.objects.create(
        plate_number=serializer.validated_data['plate_number'],
        brand=serializer.validated_data['brand'],
        color=serializer.validated_data.get('color'),
        is_self_owned=True,
        assigned_driver=driver
    )
    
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


@extend_schema(
    tags=['Driver - Self Management'],
    summary='Mettre à jour sa moto',
    description='Modifier les informations de la moto auto-gérée (marque, couleur)',
    request=DriverSelfManageSerializer,
    responses={
        200: OpenApiResponse(description='Moto mise à jour'),
        403: OpenApiResponse(description='Cette moto n\'est pas auto-gérée')
    }
)
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_own_motorcycle(request):
    """Driver met à jour sa moto"""
    if request.user.role != 'DRIVER':
        return Response({"error": "Accès refusé"}, status=status.HTTP_403_FORBIDDEN)
    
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
    except Motorcycle.DoesNotExist:
        return Response({"error": "Moto introuvable"}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(
    tags=['Driver - Self Management'],
    summary='Supprimer sa moto',
    description='Supprime la moto auto-gérée du chauffeur.',
    responses={
        200: OpenApiResponse(description='Moto supprimée'),
        403: OpenApiResponse(description='Cette moto n\'est pas auto-gérée')
    }
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_own_motorcycle(request):
    """Driver supprime sa moto"""
    if request.user.role != 'DRIVER':
        return Response({"error": "Accès refusé"}, status=status.HTTP_403_FORBIDDEN)
    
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
        
        return Response({"message": "Moto supprimée avec succès"})
    except Motorcycle.DoesNotExist:
        return Response({"error": "Moto introuvable"}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(
    tags=['Driver - Location & Availability'],
    summary='Mettre à jour la position GPS',
    description='Met à jour la position GPS en temps réel du chauffeur.',
    request=UpdateLocationSerializer,
    examples=[
        OpenApiExample(
            'Update Location',
            value={
                "latitude": -4.3276,
                "longitude": 15.3136
            }
        )
    ],
    responses={
        200: OpenApiResponse(description='Position mise à jour'),
        403: OpenApiResponse(description='Seuls les chauffeurs peuvent mettre à jour leur position')
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_location(request):
    """Mettre à jour la position GPS du chauffeur"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Seuls les chauffeurs peuvent mettre à jour leur position"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = UpdateLocationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    driver = Driver.objects.get(user=request.user)
    driver.current_latitude = serializer.validated_data['latitude']
    driver.current_longitude = serializer.validated_data['longitude']
    driver.save()
    
    return Response({
        "message": "Position mise à jour",
        "location": {
            "latitude": str(driver.current_latitude),
            "longitude": str(driver.current_longitude)
        }
    })


@extend_schema(
    tags=['Driver - Location & Availability'],
    summary='Changer la disponibilité',
    description='Active ou désactive la disponibilité du chauffeur.',
    request=DriverAvailabilitySerializer,
    examples=[
        OpenApiExample(
            'Set Available',
            value={"is_available": True}
        )
    ],
    responses={200: OpenApiResponse(description='Disponibilité mise à jour')}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_availability(request):
    """Changer la disponibilité du chauffeur"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Seuls les chauffeurs peuvent changer leur disponibilité"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if user is active
    if not request.user.is_active:
        return Response(
            {"error": "Les chauffeurs inactifs ne peuvent pas être disponibles"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = DriverAvailabilitySerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    
    driver = Driver.objects.get(user=request.user)
    driver.is_available = serializer.validated_data['is_available']
    driver.save()
    
    status_text = "disponible" if driver.is_available else "indisponible"
    
    return Response({
        "message": f"Vous êtes maintenant {status_text}",
        "is_available": driver.is_available
    })
    @extend_schema(
        tags=['Authentication'],
        summary='Créer un nouveau compte utilisateur',
        description='Enregistrer un nouvel utilisateur dans le système WEWA.',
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
            201: OpenApiResponse(description='Utilisateur créé avec succès'),
            400: OpenApiResponse(description='Erreur de validation')
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': 'Compte créé avec succès'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Connexion utilisateur"""
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    @extend_schema(
        tags=['Authentication'],
        summary='Connexion utilisateur',
        description='Authentifier un utilisateur et obtenir les tokens JWT.',
        request=LoginSerializer,
        examples=[
            OpenApiExample(
                'Login Example',
                value={
                    "login": "driver@example.com",
                    "password": "SecurePass123!"
                }
            )
        ],
        responses={
            200: OpenApiResponse(description='Connexion réussie'),
            400: OpenApiResponse(description='Email ou mot de passe incorrect')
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
            'message': 'Connexion réussie'
        }, status=status.HTTP_200_OK)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet complet pour la gestion des utilisateurs
    
    Permet de lister, rechercher, filtrer et obtenir les détails de tous les utilisateurs.
    Inclut la pagination et des statistiques détaillées.
    """
    queryset = User.objects.all().select_related(
        'customer_profile', 'driver_profile', 'owner_profile', 'admin_profile'
    )
    serializer_class = UserCompleteSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_verified', 'is_active']
    search_fields = ['email', 'phone']
    ordering_fields = ['created_at', 'email', 'role']
    ordering = ['-created_at']

    @extend_schema(
        tags=['User Management'],
        summary='Liste de tous les utilisateurs',
        description='''
        Récupère la liste complète des utilisateurs avec pagination.
        
        **Filtres disponibles:**
        - role: CUSTOMER, DRIVER, OWNER, ADMIN
        - is_verified: true/false
        - is_active: true/false
        
        **Recherche:**
        - Rechercher par email ou téléphone
        
        **Tri:**
        - created_at, email, role (préfixer par - pour ordre décroissant)
        
        **Pagination:**
        - page: Numéro de page
        - page_size: Nombre d'éléments par page (max 100)
        ''',
        parameters=[
            OpenApiParameter(name='role', description='Filtrer par rôle', required=False, type=str),
            OpenApiParameter(name='is_verified', description='Filtrer par statut de vérification', required=False, type=bool),
            OpenApiParameter(name='is_active', description='Filtrer par statut actif', required=False, type=bool),
            OpenApiParameter(name='search', description='Rechercher par email ou téléphone', required=False, type=str),
            OpenApiParameter(name='ordering', description='Trier par champ', required=False, type=str),
            OpenApiParameter(name='page', description='Numéro de page', required=False, type=int),
            OpenApiParameter(name='page_size', description='Éléments par page', required=False, type=int),
        ],
        responses={200: UserCompleteSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        tags=['User Management'],
        summary='Détails d\'un utilisateur',
        description='Récupère toutes les informations détaillées d\'un utilisateur spécifique',
        responses={200: UserCompleteSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques globales des utilisateurs',
        description='''
        Statistiques complètes sur tous les utilisateurs du système.
        
        **Inclut:**
        - Nombre total d'utilisateurs par rôle
        - Utilisateurs actifs vs inactifs
        - Utilisateurs vérifiés vs non vérifiés
        - Nouveaux utilisateurs (7 derniers jours)
        - Nouveaux utilisateurs (30 derniers jours)
        - Taux de croissance
        ''',
        responses={
            200: OpenApiResponse(description='Statistiques des utilisateurs')
        }
    )

    def stats(self, request):
        """Statistiques globales des utilisateurs"""
        now = timezone.now()
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)
        
        total_users = User.objects.count()
        
        stats = {
            'total_users': total_users,
            'by_role': {
                'customers': User.objects.filter(role='CUSTOMER').count(),
                'drivers': User.objects.filter(role='DRIVER').count(),
                'owners': User.objects.filter(role='OWNER').count(),
                'admins': User.objects.filter(role='ADMIN').count(),
            },
            'by_status': {
                'active': User.objects.filter(is_active=True).count(),
                'inactive': User.objects.filter(is_active=False).count(),
                'verified': User.objects.filter(is_verified=True).count(),
                'unverified': User.objects.filter(is_verified=False).count(),
            },
            'growth': {
                'last_7_days': User.objects.filter(created_at__gte=week_ago).count(),
                'last_30_days': User.objects.filter(created_at__gte=month_ago).count(),
            }
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des clients',
        description='''
        Statistiques détaillées sur les clients.
        
        **Inclut:**
        - Nombre total de clients
        - Total des courses effectuées
        - Moyenne de courses par client
        - Rating moyen des clients
        - Clients les plus actifs (top 10)
        ''',
        responses={200: OpenApiResponse(description='Statistiques des clients')}
    )

    def customer_stats(self, request):
        """Statistiques des clients"""
        customers = Customer.objects.all()
        
        stats = {
            'total_customers': customers.count(),
            'total_rides': customers.aggregate(total=Sum('total_rides'))['total'] or 0,
            'average_rides_per_customer': customers.aggregate(avg=Avg('total_rides'))['avg'] or 0,
            'average_rating': customers.aggregate(avg=Avg('rating'))['avg'] or 0,
            'top_customers': list(
                customers.order_by('-total_rides')[:10].values(
                    'user__email', 'total_rides', 'rating'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des chauffeurs',
        description='''
        Statistiques détaillées sur les chauffeurs.
        
        **Inclut:**
        - Nombre total de chauffeurs
        - Chauffeurs disponibles/indisponibles
        - Chauffeurs avec/sans moto
        - Chauffeurs auto-gérés
        - Total des courses effectuées
        - Moyenne de courses par chauffeur
        - Rating moyen
        - Top 10 chauffeurs les plus actifs
        - Top 10 chauffeurs les mieux notés
        ''',
        responses={200: OpenApiResponse(description='Statistiques des chauffeurs')}
    )

    def driver_stats(self, request):
        """Statistiques des chauffeurs"""
        drivers = Driver.objects.all()
        
        stats = {
            'total_drivers': drivers.count(),
            'available_drivers': drivers.filter(is_available=True).count(),
            'unavailable_drivers': drivers.filter(is_available=False).count(),
            'drivers_with_motorcycle': drivers.filter(motorcycle__isnull=False).count(),
            'drivers_without_motorcycle': drivers.filter(motorcycle__isnull=True).count(),
            'self_managed_drivers': drivers.filter(is_self_managed=True).count(),
            'total_rides': drivers.aggregate(total=Sum('total_rides'))['total'] or 0,
            'average_rides_per_driver': drivers.aggregate(avg=Avg('total_rides'))['avg'] or 0,
            'average_rating': drivers.aggregate(avg=Avg('rating'))['avg'] or 0,
            'top_drivers_by_rides': list(
                drivers.order_by('-total_rides')[:10].values(
                    'user__email', 'total_rides', 'rating', 'is_available'
                )
            ),
            'top_drivers_by_rating': list(
                drivers.filter(total_rides__gte=5).order_by('-rating')[:10].values(
                    'user__email', 'rating', 'total_rides'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques des propriétaires',
        description='''
        Statistiques détaillées sur les propriétaires.
        
        **Inclut:**
        - Nombre total de propriétaires
        - Total des motos enregistrées
        - Moyenne de motos par propriétaire
        - Propriétaires avec le plus de motos (top 10)
        - Motos actives vs inactives
        - Motos assignées vs disponibles
        ''',
        responses={200: OpenApiResponse(description='Statistiques des propriétaires')}
    )
    def owner_stats(self, request):
        """Statistiques des propriétaires"""
        owners = Owner.objects.all()
        motorcycles = Motorcycle.objects.filter(owner__isnull=False)
        
        stats = {
            'total_owners': owners.count(),
            'total_motorcycles': motorcycles.count(),
            'average_motorcycles_per_owner': motorcycles.count() / owners.count() if owners.count() > 0 else 0,
            'active_motorcycles': motorcycles.filter(is_active=True).count(),
            'inactive_motorcycles': motorcycles.filter(is_active=False).count(),
            'assigned_motorcycles': motorcycles.filter(assigned_driver__isnull=False).count(),
            'available_motorcycles': motorcycles.filter(assigned_driver__isnull=True).count(),
            'top_owners': list(
                owners.annotate(
                    motorcycle_count=Count('motorcycles')
                ).order_by('-motorcycle_count')[:10].values(
                    'user__email', 'company_name', 'motorcycle_count'
                )
            )
        }
        
        return Response(stats)

    @action(detail=False, methods=['get'])
    @extend_schema(
        tags=['User Management - Statistics'],
        summary='Statistiques d\'activité',
        description='''
        Statistiques d\'activité du système.
        
        **Inclut:**
        - Courses totales (toutes/terminées/en cours/annulées)
        - Livraisons totales par statut
        - Revenus totaux générés
        - Activité par jour de la semaine
        - Activité par heure de la journée
        ''',
        responses={200: OpenApiResponse(description='Statistiques d\'activité')}
    )
    def activity_stats(self, request):
        """Statistiques d'activité"""
        rides = Ride.objects.all()
        deliveries = Delivery.objects.all()
        
        stats = {
            'rides': {
                'total': rides.count(),
                'completed': rides.filter(status='COMPLETED').count(),
                'in_progress': rides.filter(status='IN_PROGRESS').count(),
                'pending': rides.filter(status='PENDING').count(),
                'cancelled': rides.filter(status='CANCELLED').count(),
            },
            'deliveries': {
                'total': deliveries.count(),
                'delivered': deliveries.filter(status='DELIVERED').count(),
                'in_transit': deliveries.filter(status='IN_TRANSIT').count(),
                'picked_up': deliveries.filter(status='PICKED_UP').count(),
                'pending': deliveries.filter(status='PENDING').count(),
                'cancelled': deliveries.filter(status='CANCELLED').count(),
            }
        }
        
        return Response(stats)


# Driver Self-Management Functions

@extend_schema(
    tags=['Driver - Self Management'],
    summary='Enregistrer sa propre moto',
    description='Permet à un chauffeur d\'enregistrer sa propre moto sans passer par un propriétaire.',
    request=DriverSelfManageSerializer,
    examples=[
        OpenApiExample(
            'Register Own Motorcycle',
            value={
                "plate_number": "KIN-999",
                "brand": "Yamaha",
                "color": "Blue"
            }
        )
    ],
    responses={
        201: OpenApiResponse(description='Moto enregistrée avec succès'),
        400: OpenApiResponse(description='Le chauffeur a déjà une moto'),
        403: OpenApiResponse(description='Seuls les chauffeurs peuvent enregistrer leur moto')
    }
)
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
    
    if hasattr(driver, 'motorcycle') and driver.motorcycle:
        return Response(
            {"error": "Vous avez déjà une moto assignée"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = DriverSelfManageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    motorcycle = Motorcycle.objects.create(
        plate_number=serializer.validated_data['plate_number'],
        brand=serializer.validated_data['brand'],
        color=serializer.validated_data.get('color'),
        is_self_owned=True,
        assigned_driver=driver
    )
    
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


@extend_schema(
    tags=['Driver - Self Management'],
    summary='Mettre à jour sa moto',
    description='Modifier les informations de la moto auto-gérée (marque, couleur)',
    request=DriverSelfManageSerializer,
    responses={
        200: OpenApiResponse(description='Moto mise à jour'),
        403: OpenApiResponse(description='Cette moto n\'est pas auto-gérée')
    }
)
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_own_motorcycle(request):
    """Driver met à jour sa moto"""
    if request.user.role != 'DRIVER':
        return Response({"error": "Accès refusé"}, status=status.HTTP_403_FORBIDDEN)
    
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
    except Motorcycle.DoesNotExist:
        return Response({"error": "Moto introuvable"}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(
    tags=['Driver - Self Management'],
    summary='Supprimer sa moto',
    description='Supprime la moto auto-gérée du chauffeur.',
    responses={
        200: OpenApiResponse(description='Moto supprimée'),
        403: OpenApiResponse(description='Cette moto n\'est pas auto-gérée')
    }
)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_own_motorcycle(request):
    """Driver supprime sa moto"""
    if request.user.role != 'DRIVER':
        return Response({"error": "Accès refusé"}, status=status.HTTP_403_FORBIDDEN)
    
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
        
        return Response({"message": "Moto supprimée avec succès"})
    except Motorcycle.DoesNotExist:
        return Response({"error": "Moto introuvable"}, status=status.HTTP_404_NOT_FOUND)


@extend_schema(
    tags=['Driver - Location & Availability'],
    summary='Mettre à jour la position GPS',
    description='Met à jour la position GPS en temps réel du chauffeur.',
    request=UpdateLocationSerializer,
    examples=[
        OpenApiExample(
            'Update Location',
            value={
                "latitude": -4.3276,
                "longitude": 15.3136
            }
        )
    ],
    responses={
        200: OpenApiResponse(description='Position mise à jour'),
        403: OpenApiResponse(description='Seuls les chauffeurs peuvent mettre à jour leur position')
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_location(request):
    """Mettre à jour la position GPS du chauffeur"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Seuls les chauffeurs peuvent mettre à jour leur position"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = UpdateLocationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    driver = Driver.objects.get(user=request.user)
    driver.current_latitude = serializer.validated_data['latitude']
    driver.current_longitude = serializer.validated_data['longitude']
    driver.save()
    
    return Response({
        "message": "Position mise à jour",
        "location": {
            "latitude": str(driver.current_latitude),
            "longitude": str(driver.current_longitude)
        }
    })


@extend_schema(
    tags=['Driver - Location & Availability'],
    summary='Changer la disponibilité',
    description='Active ou désactive la disponibilité du chauffeur.',
    request=DriverAvailabilitySerializer,
    examples=[
        OpenApiExample(
            'Set Available',
            value={"is_available": True}
        )
    ],
    responses={200: OpenApiResponse(description='Disponibilité mise à jour')}
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_availability(request):
    """Changer la disponibilité du chauffeur"""
    if request.user.role != 'DRIVER':
        return Response(
            {"error": "Seuls les chauffeurs peuvent changer leur disponibilité"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = DriverAvailabilitySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    driver = Driver.objects.get(user=request.user)
    driver.is_available = serializer.validated_data['is_available']
    driver.save()
    
    status_text = "disponible" if driver.is_available else "indisponible"
    
    return Response({
        "message": f"Vous êtes maintenant {status_text}",
        "is_available": driver.is_available
    })


@extend_schema(
    tags=['Owner Profile'],
    summary='Obtenir le profil propriétaire avec statistiques',
    description='Récupère le profil détaillé du propriétaire connecté avec toutes ses statistiques de flotte.',
    responses={
        200: OwnerProfileSerializer,
        403: OpenApiResponse(description='Seuls les propriétaires peuvent accéder à ce endpoint')
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def owner_profile(request):
    """Récupérer le profil du propriétaire avec statistiques"""
    if request.user.role != 'OWNER':
        return Response(
            {"error": "Seuls les propriétaires peuvent accéder à ce endpoint"},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        owner = Owner.objects.get(user=request.user)
        serializer = OwnerProfileSerializer(owner)
        return Response(serializer.data)
    except Owner.DoesNotExist:
        return Response(
            {"error": "Profil propriétaire non trouvé"},
            status=status.HTTP_404_NOT_FOUND
        )


# =============================================
# USER NOTIFICATIONS, MESSAGES & SOS
# =============================================

@extend_schema(
    tags=['User Profile'],
    summary='Mes notifications',
    description='Récupérer toutes mes notifications avec statistiques',
    responses={200: OpenApiResponse(description='Liste des notifications')}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_notifications(request):
    """Get user's notifications"""
    from notifications.models import Notification
    from notifications.serializers import NotificationSerializer
    
    notifications = Notification.objects.filter(user=request.user).order_by('-sent_at')[:50]
    serializer = NotificationSerializer(notifications, many=True)
    
    return Response({
        'count': Notification.objects.filter(user=request.user).count(),
        'unread_count': Notification.objects.filter(user=request.user, is_read=False).count(),
        'notifications': serializer.data
    })


@extend_schema(
    tags=['User Profile'],
    summary='Mes alertes SOS',
    description='Récupérer toutes mes alertes SOS',
    responses={200: OpenApiResponse(description='Liste des alertes SOS')}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_sos_alerts(request):
    """Get user's SOS alerts"""
    from notifications.models import SOS
    from notifications.serializers import SOSSerializer
    
    sos_alerts = SOS.objects.filter(user=request.user).select_related(
        'location', 'responder__user'
    ).order_by('-triggered_at')
    
    serializer = SOSSerializer(sos_alerts, many=True)
    
    return Response({
        'count': sos_alerts.count(),
        'active_count': sos_alerts.filter(status='ACTIVE').count(),
        'resolved_count': sos_alerts.filter(status='RESOLVED').count(),
        'alerts': serializer.data
    })


@extend_schema(
    tags=['User Profile'],
    summary='Mes messages',
    description='Récupérer tous mes messages (envoyés et reçus)',
    responses={200: OpenApiResponse(description='Liste des messages')}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_messages(request):
    """Get user's messages"""
    from notifications.models import Message
    from notifications.serializers import MessageSerializer
    from django.db.models import Q
    
    messages = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user)
    ).select_related('sender', 'recipient').order_by('-sent_at')[:100]
    
    serializer = MessageSerializer(messages, many=True)
    
    sent_count = Message.objects.filter(sender=request.user).count()
    received_count = Message.objects.filter(recipient=request.user).count()
    unread_count = Message.objects.filter(recipient=request.user, is_read=False).count()
    
    return Response({
        'total_count': messages.count(),
        'sent_count': sent_count,
        'received_count': received_count,
        'unread_count': unread_count,
        'messages': serializer.data
    })


@extend_schema(
    tags=['User Profile'],
    summary='Envoyer un message',
    description='Envoyer un message à un autre utilisateur',
    request=inline_serializer(
        name='SendUserMessageRequest',
        fields={
            'recipient_id': serializers.IntegerField(),
            'content': serializers.CharField(),
            'ride_id': serializers.IntegerField(required=False, allow_null=True)
        }
    ),
    responses={
        201: inline_serializer(
            name='SendUserMessageResponse',
            fields={
                'message': serializers.CharField(),
                'data': inline_serializer(
                    name='MessageData',
                    fields={
                        'id': serializers.IntegerField(),
                        'sender': serializers.IntegerField(),
                        'recipient': serializers.IntegerField(),
                        'content': serializers.CharField(),
                        'ride': serializers.IntegerField(required=False, allow_null=True),
                        'created_at': serializers.DateTimeField(),
                        'is_read': serializers.BooleanField()
                    }
                )
            }
        )
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_user_message(request):
    """Send a message to another user"""
    from notifications.models import Message, Notification
    from notifications.serializers import MessageSerializer
    
    recipient_id = request.data.get('recipient_id')
    content = request.data.get('content')
    ride_id = request.data.get('ride_id')
    
    if not recipient_id or not content:
        return Response(
            {'error': 'recipient_id et content sont requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        recipient = User.objects.get(id=recipient_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'Destinataire non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if recipient == request.user:
        return Response(
            {'error': 'Vous ne pouvez pas vous envoyer un message à vous-même'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create message
    from rides.models import Ride
    message = Message.objects.create(
        sender=request.user,
        recipient=recipient,
        content=content,
        ride=Ride.objects.get(id=ride_id) if ride_id else None
    )
    
    # Create notification
    Notification.objects.create(
        user=recipient,
        type='NEW_MESSAGE',
        title='Nouveau message',
        message=f'Vous avez reçu un message de {request.user.email}'
    )
    
    return Response({
        'message': 'Message envoyé avec succès',
        'data': MessageSerializer(message).data
    }, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=['User Profile'],
    summary='Déclencher une alerte SOS',
    description='Créer une alerte SOS d\'urgence',
    request=inline_serializer(
        name='TriggerUserSosRequest',
        fields={
            'latitude': serializers.FloatField(),
            'longitude': serializers.FloatField(),
            'address': serializers.CharField(required=False, allow_null=True),
            'description': serializers.CharField(required=False, allow_null=True),
            'ride_id': serializers.IntegerField(required=False, allow_null=True),
            'delivery_id': serializers.IntegerField(required=False, allow_null=True)
        }
    ),
    responses={
        201: inline_serializer(
            name='TriggerUserSosResponse',
            fields={
                'message': serializers.CharField(),
                'sos': inline_serializer(
                    name='SosData',
                    fields={
                        'id': serializers.IntegerField(),
                        'user': serializers.IntegerField(),
                        'latitude': serializers.FloatField(),
                        'longitude': serializers.FloatField(),
                        'status': serializers.CharField(),
                        'created_at': serializers.DateTimeField()
                    }
                )
            }
        )
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_user_sos(request):
    """Trigger an SOS alert"""
    from notifications.models import SOS
    from notifications.serializers import SOSCreateSerializer, SOSSerializer
    
    serializer = SOSCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    sos = serializer.save(user=request.user)
    
    # Trigger alert to admins
    sos.trigger_alert()
    
    return Response({
        'message': 'Alerte SOS déclenchée avec succès. Les administrateurs ont été notifiés.',
        'sos': SOSSerializer(sos).data
    }, status=status.HTTP_201_CREATED)
