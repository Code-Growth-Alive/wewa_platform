from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Customer, Driver, Owner, Admin


class CustomerProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du client"""
    class Meta:
        model = Customer
        fields = ['id', 'national_id', 'photo', 'rating', 'total_rides', 'created_at']
        read_only_fields = ['id', 'rating', 'total_rides', 'created_at']


class DriverProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du chauffeur"""
    motorcycle_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Driver
        fields = [
            'id', 'national_id', 'driver_license', 'photo', 'plate_number',
            'rating', 'is_available', 'total_rides', 'is_self_managed',
            'own_motorcycle_brand', 'own_motorcycle_color', 'current_latitude',
            'current_longitude', 'motorcycle_info', 'created_at'
        ]
        read_only_fields = ['id', 'rating', 'total_rides', 'created_at']
    
    def get_motorcycle_info(self, obj):
        if hasattr(obj, 'motorcycle') and obj.motorcycle:
            return {
                'id': obj.motorcycle.id,
                'plate_number': obj.motorcycle.plate_number,
                'brand': obj.motorcycle.brand,
                'color': obj.motorcycle.color,
                'is_self_owned': obj.motorcycle.is_self_owned
            }
        return None


class OwnerProfileSerializer(serializers.ModelSerializer):
    """Profil détaillé du propriétaire"""
    fleet_stats = serializers.SerializerMethodField()
    
    class Meta:
        model = Owner
        fields = ['id', 'national_id', 'photo', 'company_name', 'fleet_stats', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_fleet_stats(self, obj):
        from motorcycles.models import Motorcycle
        motorcycles = Motorcycle.objects.filter(owner=obj)
        return {
            'total_motorcycles': motorcycles.count(),
            'active_motorcycles': motorcycles.filter(is_active=True).count(),
            'assigned_motorcycles': motorcycles.filter(assigned_driver__isnull=False).count()
        }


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
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'phone', 'role', 'is_verified', 'is_active',
            'created_at', 'profile', 'recent_rides', 'recent_deliveries',
            'notifications_unread'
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
        from rides.models import Ride
        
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
        from rides.models import Delivery
        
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
    
    def get_notifications_unread(self, obj):
        """Nombre de notifications non lues"""
        from notifications.models import Notification
        return Notification.objects.filter(user=obj, is_read=False).count()


class UserSerializer(serializers.ModelSerializer):
    """Serializer basique pour utilisateur"""
    class Meta:
        model = User
        fields = ['id', 'email', 'phone', 'role', 'is_verified', 'created_at']
        read_only_fields = ['id', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    # Role-specific fields
    national_id = serializers.CharField(required=True)
    photo = serializers.ImageField(required=False, allow_null=True)
    driver_license = serializers.CharField(required=False, allow_null=True)
    company_name = serializers.CharField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ['email', 'phone', 'password', 'password_confirm', 'role', 
                  'national_id', 'photo', 'driver_license', 'company_name']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        
        role = data.get('role')
        
        if role == 'DRIVER' and not data.get('driver_license'):
            raise serializers.ValidationError("Driver license is required for drivers")
        
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        national_id = validated_data.pop('national_id')
        photo = validated_data.pop('photo', None)
        driver_license = validated_data.pop('driver_license', None)
        company_name = validated_data.pop('company_name', None)
        
        user = User.objects.create_user(
            email=validated_data['email'],
            phone=validated_data['phone'],
            password=validated_data['password'],
            role=validated_data['role']
        )
        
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
        
        return user



class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        # Chercher l'utilisateur par email
        try:
            user = User.objects.get(email=email)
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
        
class DriverSelfManageSerializer(serializers.Serializer):
    """Serializer pour chauffeur gérant sa propre moto"""
    plate_number = serializers.CharField(max_length=20)
    brand = serializers.CharField(max_length=100)
    color = serializers.CharField(max_length=50, required=False)

    def validate_plate_number(self, value):
        from motorcycles.models import Motorcycle
        if Motorcycle.objects.filter(plate_number=value.upper()).exists():
            raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        return value.upper()


class UpdateLocationSerializer(serializers.Serializer):
    """Mettre à jour la position GPS du chauffeur"""
    latitude = serializers.DecimalField(max_digits=10, decimal_places=8)
    longitude = serializers.DecimalField(max_digits=11, decimal_places=8)


class DriverAvailabilitySerializer(serializers.Serializer):
    """Changer la disponibilité du chauffeur"""
    is_available = serializers.BooleanField()

""""
class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    phone = serializers.CharField(max_length=20, required=False)

    def validate(self, data):
        if not data.get('email') and not data.get('phone'):
            raise serializers.ValidationError('Email or phone is required')
        return data
"""