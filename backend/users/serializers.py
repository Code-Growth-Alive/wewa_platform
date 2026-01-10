from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Customer, Driver, Owner, Admin


class UserSerializer(serializers.ModelSerializer):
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
        
        # Validate driver-specific fields
        if role == 'DRIVER' and not data.get('driver_license'):
            raise serializers.ValidationError("Driver license is required for drivers")
        
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        national_id = validated_data.pop('national_id')
        photo = validated_data.pop('photo', None)
        driver_license = validated_data.pop('driver_license', None)
        company_name = validated_data.pop('company_name', None)
        
        # Create user
        user = User.objects.create_user(
            email=validated_data['email'],
            phone=validated_data['phone'],
            password=validated_data['password'],
            role=validated_data['role']
        )
        
        # Create role-specific profile
        if user.role == 'CUSTOMER':
            Customer.objects.create(
                user=user,
                national_id=national_id,
                photo=photo
            )
        elif user.role == 'DRIVER':
            Driver.objects.create(
                user=user,
                national_id=national_id,
                driver_license=driver_license,
                photo=photo
            )
        elif user.role == 'OWNER':
            Owner.objects.create(
                user=user,
                national_id=national_id,
                photo=photo,
                company_name=company_name
            )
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

class OwnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Owner
        fields = ['id', 'user', 'national_id', 'photo', 'company_name', 'created_at']
        read_only_fields = ['id', 'created_at']

class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ['id', 'user', 'national_id', 'driver_license', 'photo', 'plate_number', 'is_available', 'rating', 'total_rides', 'created_at']
        read_only_fields = ['id', 'created_at']

class DriverSelfManageSerializer(serializers.Serializer):
    plate_number = serializers.CharField(max_length=20)
    brand = serializers.CharField(max_length=100)
    color = serializers.CharField(max_length=50, required=False)

    def validate_plate_number(self, value):
        from motorcycles.models import Motorcycle
        if Motorcycle.objects.filter(plate_number=value.upper()).exists():
            raise serializers.ValidationError("Ce numéro de plaque existe déjà")
        return value.upper()