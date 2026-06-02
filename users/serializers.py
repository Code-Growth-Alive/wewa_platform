from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from django.contrib.auth import authenticate
from django.db.models import Sum, Q, Count
from django.db.utils import IntegrityError
from .models import User, Customer, Driver, Owner, OwnerDriverRelation, Admin
from motorcycles.models import Motorcycle
from rides.models import Ride, Delivery
from payments.models import Revenue
from notifications.models import Notification, SOS, Message


class CustomerProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du client"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'username', 'email', 'phone', 'national_id', 'photo', 'rating', 'total_rides', 'created_at']
        read_only_fields = ['id', 'rating', 'total_rides', 'created_at']


class DriverProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du chauffeur"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    motorcycle_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Driver
        fields = [
            'id', 'username', 'email', 'phone', 'national_id', 'driver_license', 'photo', 'plate_number',
            'rating', 'is_available', 'total_rides', 'is_self_managed',
            'own_motorcycle_brand', 'own_motorcycle_color', 'current_latitude',
            'current_longitude', 'motorcycle_info', 'created_at'
        ]
        read_only_fields = ['id', 'rating', 'total_rides', 'created_at']
    
    def get_motorcycle_info(self, obj):
        # If driver is self-managed, return their own motorcycle info
        if obj.is_self_managed:
            return {
                'brand': obj.own_motorcycle_brand,
                'color': obj.own_motorcycle_color,
                'plate_number': obj.plate_number,
                'is_self_owned': True,
                'owner': None
            }
        
        # Otherwise return assigned motorcycle info
        if hasattr(obj, 'motorcycle') and obj.motorcycle:
            motorcycle = obj.motorcycle
            owner_info = None
            if motorcycle.owner:
                owner_info = {
                    'id': motorcycle.owner.id,
                    'name': motorcycle.owner.user.username,
                    'company_name': motorcycle.owner.company_name,
                    'phone': motorcycle.owner.user.phone
                }
            
            return {
                'id': motorcycle.id,
                'plate_number': motorcycle.plate_number,
                'brand': motorcycle.brand,
                'color': motorcycle.color,
                'is_self_owned': motorcycle.is_self_owned,
                'owner': owner_info
            }
        return None


class OwnerProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du propriétaire"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    fleet_stats = serializers.SerializerMethodField()
    
    class Meta:
        model = Owner
        fields = ['id', 'username', 'email', 'phone', 'national_id', 'photo', 'company_name', 'fleet_stats', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    # stats = assigned_drivers, assigned_motorcycles, total rides, total earnings, fleet number, drivers number, assigned_rides, assigned_deliveries, total deliveries
    def get_fleet_stats(self, obj):
        # Get all motorcycles owned by this owner
        motorcycles = Motorcycle.objects.filter(owner=obj, is_active=True)
        fleet_number = motorcycles.count()
        
        # Get drivers assigned to the owner's motorcycles
        assigned_drivers = motorcycles.filter(assigned_driver__isnull=False).values_list('assigned_driver', flat=True).distinct()
        drivers_number = len(assigned_drivers)
        
        # Get all rides done by drivers using owner's motorcycles
        total_rides = Ride.objects.filter(
            driver__in=assigned_drivers,
            status='COMPLETED'
        ).count()
        
        # Get all deliveries done by drivers using owner's motorcycles
        total_deliveries = Delivery.objects.filter(
            driver__in=assigned_drivers,
            status='DELIVERED'
        ).count()
        
        # Get currently assigned rides (not completed)
        assigned_rides = Ride.objects.filter(
            driver__in=assigned_drivers,
            status__in=['PENDING', 'ACCEPTED', 'IN_PROGRESS']
        ).count()
        
        # Get currently assigned deliveries (not delivered)
        assigned_deliveries = Delivery.objects.filter(
            driver__in=assigned_drivers,
            status__in=['PENDING', 'ACCEPTED', 'PICKED_UP', 'IN_TRANSIT']
        ).count()
        
        # Get total earnings for this owner
        total_earnings = Revenue.objects.filter(
            owner=obj
        ).aggregate(total=Sum('owner_amount'))['total'] or 0
        
        # Number of motorcycles with assigned drivers
        assigned_motorcycles = motorcycles.filter(assigned_driver__isnull=False).count()
        
        return {
            'fleet_number': fleet_number,
            'assigned_motorcycles': assigned_motorcycles,
            'drivers_number': drivers_number,
            'assigned_drivers': drivers_number,  # Same as drivers_number
            'total_rides': total_rides,
            'total_deliveries': total_deliveries,
            'assigned_rides': assigned_rides,
            'assigned_deliveries': assigned_deliveries,
            'total_earnings': str(total_earnings)
        }


class OwnerSearchSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = Owner
        fields = ['id', 'username', 'email', 'phone', 'company_name', 'photo']


class OwnerDriverRelationSerializer(serializers.ModelSerializer):
    owner = OwnerSearchSerializer(read_only=True)
    driver_id = serializers.IntegerField(source='driver.id', read_only=True)
    driver_name = serializers.CharField(source='driver.user.username', read_only=True)
    driver_phone = serializers.CharField(source='driver.user.phone', read_only=True)
    moto_assigned_id = serializers.IntegerField(source='moto_assigned.id', read_only=True, allow_null=True)

    class Meta:
        model = OwnerDriverRelation
        fields = [
            'id', 'owner', 'driver_id', 'driver_name', 'driver_phone',
            'accepted', 'moto_assigned_id', 'created_at', 'updated_at'
        ]
        read_only_fields = fields



class AdminProfileSerializer(serializers.ModelSerializer):
    """Profil administrateur"""
    class Meta:
        model = Admin
        fields = ['id', 'permissions', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserCompleteSerializer(serializers.ModelSerializer):
    """Serializer complet avec toutes les relations"""
    profile = serializers.SerializerMethodField()
    recent_rides = serializers.SerializerMethodField()
    recent_deliveries = serializers.SerializerMethodField()
    notifications_unread = serializers.SerializerMethodField()
    all_notifications = serializers.SerializerMethodField()
    all_sos_alerts = serializers.SerializerMethodField()
    recent_messages = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'phone', 'role', 'is_verified', 'is_active',
            'created_at', 'profile', 'recent_rides', 'recent_deliveries',
            'notifications_unread', 'all_notifications', 'all_sos_alerts',
            'recent_messages'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_profile(self, obj):
        """Récupérer le profil selon le rôle"""
        if obj.role == 'CUSTOMER':
            try:
                return CustomerProfileSerializer(obj.customer_profile).data
            except:
                return None
        elif obj.role == 'DRIVER':
            try:
                return DriverProfileSerializer(obj.driver_profile).data
            except:
                return None
        elif obj.role == 'OWNER':
            try:
                return OwnerProfileSerializer(obj.owner_profile).data
            except:
                return None
        elif obj.role == 'ADMIN':
            try:
                return AdminProfileSerializer(obj.admin_profile).data
            except:
                return None
        return None
    
    def get_recent_rides(self, obj):
        """Récupérer les 5 dernières courses"""
        if obj.role == 'CUSTOMER':
            rides = Ride.objects.filter(customer__user=obj).order_by('-created_at')[:5]
        elif obj.role == 'DRIVER':
            rides = Ride.objects.filter(driver__user=obj).order_by('-created_at')[:5]
        else:
            return []
        
        return [{
            'id': r.id,
            'status': r.status,
            'estimated_price': str(r.estimated_price),
            'distance': str(r.distance) if r.distance else None,
            'created_at': r.created_at,
            'pickup_address': r.pickup_location.address if r.pickup_location else None,
            'destination_address': r.destination.address if r.destination else None
        } for r in rides]
    
    def get_recent_deliveries(self, obj):
        """Récupérer les 5 dernières livraisons"""
        if obj.role == 'CUSTOMER':
            deliveries = Delivery.objects.filter(customer__user=obj).order_by('-created_at')[:5]
        elif obj.role == 'DRIVER':
            deliveries = Delivery.objects.filter(driver__user=obj).order_by('-created_at')[:5]
        else:
            return []
        
        return [{
            'id': d.id,
            'status': d.status,
            'cost': str(d.cost),
            'recipient_name': d.recipient_name,
            'created_at': d.created_at
        } for d in deliveries]
    
    def get_all_notifications(self, obj):
        """Récupérer toutes les notifications de l'utilisateur"""
        notifications = Notification.objects.filter(user=obj).order_by('-sent_at')[:20]
        return [{
            'id': n.id,
            'type': n.type,
            'title': n.title,
            'message': n.message,
            'is_read': n.is_read,
            'sent_at': n.sent_at,
            'read_at': n.read_at,
            'ride_id': n.ride.id if n.ride else None,
            'delivery_id': n.delivery.id if n.delivery else None
        } for n in notifications]
    
    def get_all_sos_alerts(self, obj):
        """Récupérer toutes les alertes SOS de l'utilisateur"""
        sos_alerts = SOS.objects.filter(user=obj).select_related(
            'location', 'responder__user'
        ).order_by('-triggered_at')[:10]
        return [{
            'id': s.id,
            'status': s.status,
            'description': s.description,
            'triggered_at': s.triggered_at,
            'resolved_at': s.resolved_at,
            'location': {
                'latitude': str(s.location.latitude),
                'longitude': str(s.location.longitude),
                'address': s.location.address
            } if s.location else None,
            'responder': s.responder.user.email if s.responder else None,
            'resolution_notes': s.resolution_notes,
            'ride_id': s.ride.id if s.ride else None,
            'delivery_id': s.delivery.id if s.delivery else None
        } for s in sos_alerts]
    
    def get_recent_messages(self, obj):
        """Récupérer les messages récents (envoyés et reçus)"""
        sent = Message.objects.filter(sender=obj).select_related('recipient')[:5]
        received = Message.objects.filter(recipient=obj).select_related('sender')[:5]
        
        messages = list(sent) + list(received)
        messages.sort(key=lambda x: x.sent_at, reverse=True)
        
        return [{
            'id': m.id,
            'sender_email': m.sender.email,
            'recipient_email': m.recipient.email,
            'content': m.content,
            'is_read': m.is_read,
            'sent_at': m.sent_at,
            'direction': 'sent' if m.sender == obj else 'received'
        } for m in messages[:10]]
    
    def get_notifications_unread(self, obj):
        """Nombre de notifications non lues"""
        return Notification.objects.filter(user=obj, is_read=False).count()


class UserSerializer(serializers.ModelSerializer):
    """Serializer basique pour utilisateur"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'role', 'is_verified', 'created_at']
        read_only_fields = ['id', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    # Role-specific fields
    national_id = serializers.CharField(required=True)
    photo = serializers.ImageField(required=False, allow_null=True)
    driver_license = serializers.CharField(required=False, allow_null=True)
    company_name = serializers.CharField(required=False, allow_null=True)
    email = serializers.EmailField(required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'password', 'password_confirm', 'role', 
                  'national_id', 'photo', 'driver_license', 'company_name']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        
        role = data.get('role')
        
        # Username is required for CUSTOMER and DRIVER
        if role in ['CUSTOMER', 'DRIVER'] and not data.get('username'):
            raise serializers.ValidationError("Username is required for customers and drivers")
        
        # Email is optional for CUSTOMER and DRIVER, but required for OWNER and ADMIN
        if role in ['OWNER', 'ADMIN'] and not data.get('email'):
            raise serializers.ValidationError("Email is required for owners and admins")
        
        if role == 'DRIVER' and not data.get('driver_license'):
            raise serializers.ValidationError("Driver license is required for drivers")
        
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        national_id = validated_data.pop('national_id')
        photo = validated_data.pop('photo', None)
        driver_license = validated_data.pop('driver_license', None)
        company_name = validated_data.pop('company_name', None)
        
        # Extract email (optional for customers/drivers)
        email = validated_data.get('email') or None
        
        user = User.objects.create_user(
            phone=validated_data['phone'],
            username=validated_data['username'],
            email=email,
            password=validated_data['password'],
            role=validated_data['role']
        )
        
        try:
            if user.role == 'CUSTOMER':
                Customer.objects.create(user=user, national_id=national_id, photo=photo)
            elif user.role == 'DRIVER':
                Driver.objects.create(user=user, national_id=national_id, 
                                    driver_license=driver_license, photo=photo)
            elif user.role == 'OWNER':
                Owner.objects.create(user=user, national_id=national_id, 
                                   photo=photo, company_name=company_name)
            elif user.role == 'ADMIN':
                Admin.objects.create(user=user)
        except IntegrityError:
            user.delete()
            raise serializers.ValidationError(
                {'national_id': 'Ce numéro d\'identité nationale est déjà utilisé.'}
            )
        
        return user



class LoginSerializer(serializers.Serializer):
    login = serializers.CharField()  # Can be username, phone, or email
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        login = data.get('login')
        password = data.get('password')
        
        # Try to find user by phone, username, or email
        user = None
        try:
            # Try phone first
            user = User.objects.get(phone=login)
        except User.DoesNotExist:
            try:
                # Try username
                user = User.objects.get(username=login)
            except User.DoesNotExist:
                try:
                    # Try email
                    user = User.objects.get(email=login)
                except User.DoesNotExist:
                    raise serializers.ValidationError("Invalid credentials")
        
        # Vérifier le mot de passe
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials")
        
        # Vérifier si le compte est actif
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        
        data['user'] = user
        return data


class AdminOwnerLoginSerializer(serializers.Serializer):
    """Login serializer for ADMIN and OWNER - email or phone based authentication"""
    login = serializers.CharField(help_text="Email or phone number")
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        login = data.get('login')
        password = data.get('password')
        
        # Find user by email or phone
        user = None
        try:
            user = User.objects.get(email=login)
        except User.DoesNotExist:
            try:
                user = User.objects.get(phone=login)
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid credentials")
        
        # Verify user role is ADMIN or OWNER
        if user.role not in ['ADMIN', 'OWNER']:
            raise serializers.ValidationError("This login method is only for administrators and owners")
        
        # Verify password
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials")
        
        # Verify account is active
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        
        # Check admin verification status (only for ADMIN role)
        if user.role == 'ADMIN' and not user.is_admin_verified:
            raise serializers.ValidationError("Admin account is not verified. Please contact a superuser to verify your account.")
        
        data['user'] = user
        return data


class CustomerDriverLoginSerializer(serializers.Serializer):
    """Login serializer for CUSTOMER and DRIVER - username or phone based authentication"""
    login = serializers.CharField(help_text="Username or phone number")
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        login = data.get('login')
        password = data.get('password')
        
        # Try to find user by username or phone
        user = None
        try:
            # Try username first
            user = User.objects.get(username=login)
        except User.DoesNotExist:
            try:
                # Try phone
                user = User.objects.get(phone=login)
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid username/phone or password")
        
        # Verify user role is CUSTOMER or DRIVER
        if user.role not in ['CUSTOMER', 'DRIVER']:
            raise serializers.ValidationError("This login method is only for customers and drivers")
        
        # Verify password
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid username/phone or password")
        
        # Verify account is active
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        
        data['user'] = user
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return data
    
class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(max_length=20, required=False)

    def validate(self, data):
        if not data.get('email') and not data.get('phone'):
            raise serializers.ValidationError('Email or phone is required')
        return data


class VerifyOTPSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    otp = serializers.CharField(max_length=6, min_length=6)


class ResetPasswordSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    reset_token = serializers.CharField()
    new_password = serializers.CharField(min_length=8, write_only=True)
    confirm_password = serializers.CharField(min_length=8, write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError('Passwords do not match')
        return data


class AdminVerificationSerializer(serializers.Serializer):
    """Serializer for verifying/unverifying admin users"""
    admin_id = serializers.IntegerField()
    is_verified = serializers.BooleanField()
    
    def validate_admin_id(self, value):
        try:
            user = User.objects.get(id=value)
            if user.role != 'ADMIN':
                raise serializers.ValidationError('User is not an admin')
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError('Admin user not found')
        
class DriverSelfManageSerializer(serializers.Serializer):
    """Serializer pour chauffeur gérant sa propre moto"""
    plate_number = serializers.CharField(max_length=20)
    brand = serializers.CharField(max_length=100)
    color = serializers.CharField(max_length=50, required=False)

    def validate_plate_number(self, value):
        if Motorcycle.objects.filter(plate_number=value.upper()).exists():
            raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        return value.upper()


class UpdateLocationSerializer(serializers.Serializer):
    """
    Mettre à jour la position GPS du chauffeur
    Inclut validation des coordonnées géographiques
    """
    latitude = serializers.DecimalField(
        max_digits=10, 
        decimal_places=8,
        min_value=-90,
        max_value=90,
        help_text="Latitude between -90 and 90"
    )
    longitude = serializers.DecimalField(
        max_digits=11, 
        decimal_places=8,
        min_value=-180,
        max_value=180,
        help_text="Longitude between -180 and 180"
    )
    altitude = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=False,
        allow_null=True,
        help_text="Altitude in meters (optional)"
    )
    heading = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        required=False,
        allow_null=True,
        min_value=0,
        max_value=360,
        help_text="Direction in degrees (0-360, optional)"
    )
    speed = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        required=False,
        allow_null=True,
        min_value=0,
        help_text="Speed in km/h (optional)"
    )
    accuracy = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=False,
        allow_null=True,
        min_value=0,
        help_text="GPS accuracy in meters (optional)"
    )
    
    def validate(self, data):
        """
        Validate that coordinates are within reasonable range for DRC/Kinshasa
        This is a soft validation - logs warning but doesn't reject
        """
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        
        # Kinshasa approximate bounds: lat -5 to -3, lon 14 to 16
        # DRC bounds: lat -13 to 5, lon 12 to 31
        if not (-13 <= latitude <= 5 and 12 <= longitude <= 31):
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(
                f"Location outside DRC bounds: lat={latitude}, lon={longitude}. "
                "This might be an error or the driver is outside DRC."
            )
        
        return data


class DriverAvailabilitySerializer(serializers.Serializer):
    """Changer la disponibilité du chauffeur"""
    is_available = serializers.BooleanField()
    
    def validate_is_available(self, value):
        """Ensure inactive drivers cannot be marked as available"""
        if value:  # Only validate if trying to set available to True
            request = self.context.get('request')
            if request and request.user:
                if not request.user.is_active:
                    raise serializers.ValidationError(
                        'An inactive driver cannot be marked as available.'
                    )
        return value


class RequestOTPSerializer(serializers.Serializer):
    """Request OTP for login"""
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(max_length=20, required=False)
    
    def validate(self, data):
        if not data.get('email') and not data.get('phone'):
            raise serializers.ValidationError('Email or phone is required')
        return data


class VerifyOTPLoginSerializer(serializers.Serializer):
    """Verify OTP and login"""
    identifier = serializers.CharField(help_text="Email or phone number")
    otp = serializers.CharField(max_length=6, min_length=6)
    
    def validate_otp(self, value):
        if not value.isdigit():
            raise serializers.ValidationError('OTP must contain only digits')
        return value


# Mobile Passenger (Customer) Serializers
class PassengerProfileUpdateSerializer(serializers.ModelSerializer):
    """Update passenger profile"""
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'username', 'email', 'phone', 'national_id', 'photo', 'rating', 'total_rides']
        read_only_fields = ['id', 'rating', 'total_rides']


class PassengerActivitySerializer(serializers.Serializer):
    """Serializer for passenger rides and deliveries"""
    id = serializers.IntegerField()
    type = serializers.CharField()  # 'ride' or 'delivery'
    status = serializers.CharField()
    cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    created_at = serializers.DateTimeField()
    completed_at = serializers.DateTimeField(allow_null=True)
    driver_name = serializers.CharField(allow_null=True)
    driver_phone = serializers.CharField(allow_null=True)
    driver_photo = serializers.ImageField(allow_null=True)


class PassengerStatisticsSerializer(serializers.Serializer):
    """Passenger statistics"""
    total_rides = serializers.IntegerField()
    completed_rides = serializers.IntegerField()
    cancelled_rides = serializers.IntegerField()
    total_spent = serializers.DecimalField(max_digits=10, decimal_places=2)
    average_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    favorite_drivers = serializers.ListField()


class SOSAlertSerializer(serializers.ModelSerializer):
    """SOS Alert creation"""
    from notifications.models import SOS
    
    class Meta:
        model = SOS
        fields = ['id', 'location', 'description', 'ride', 'delivery', 'status', 'triggered_at']
        read_only_fields = ['id', 'status', 'triggered_at']




class ProblemReportSerializer(serializers.Serializer):
    """Problem report serializer - sends message to admins"""
    message = serializers.CharField()
    ride_id = serializers.IntegerField(required=False, allow_null=True)
    delivery_id = serializers.IntegerField(required=False, allow_null=True)
