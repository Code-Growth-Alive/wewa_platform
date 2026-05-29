from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

class UserManager(BaseUserManager):
    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError('Phone number is required')
        
        # Normalize email if provided
        email = extra_fields.get('email')
        if email:
            extra_fields['email'] = self.normalize_email(email)
        
        # Set is_admin_verified to False for ADMIN role by default
        role = extra_fields.get('role')
        if role == 'ADMIN' and 'is_admin_verified' not in extra_fields:
            extra_fields['is_admin_verified'] = False
        
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        extra_fields.setdefault('is_admin_verified', True)  # Superusers are always verified
        # Username required for superuser
        if 'username' not in extra_fields:
            extra_fields['username'] = f'admin_{phone}'
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('CUSTOMER', 'Client'),
        ('DRIVER', 'Chauffeur'),
        ('OWNER', 'Propriétaire'),
        ('ADMIN', 'Administrateur'),
    ]

    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    is_verified = models.BooleanField(default=False)
    is_admin_verified = models.BooleanField(default=False, help_text="For admin users, indicates if verified by another admin")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['username', 'role']
    
    # History tracking
    history = HistoricalRecords(
        excluded_fields=['password', 'last_login'],  # Ne pas tracker les mots de passe
        history_user_id_field=models.IntegerField(null=True, blank=True),
    )

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.email} - {self.role}"


class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    national_id = models.CharField(max_length=50, unique=True)
    photo = models.ImageField(upload_to='customers/photos/', null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_rides = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return f"Customer: {self.user.email}"


class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='driver_profile')
    national_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    driver_license = models.CharField(max_length=50, unique=True, null=True, blank=True)
    photo = models.ImageField(upload_to='drivers/photos/', null=True, blank=True)
    plate_number = models.CharField(max_length=20, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    is_available = models.BooleanField(default=True)
    total_rides = models.IntegerField(default=0)
    current_latitude = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    
    # NOUVEAU: Gérer sa propre moto
    is_self_managed = models.BooleanField(default=False)
    own_motorcycle_brand = models.CharField(max_length=100, null=True, blank=True)
    own_motorcycle_color = models.CharField(max_length=50, null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        db_table = 'drivers'

    def __str__(self):
        return f"Driver: {self.user.email}"
    
    def clean(self):
        """Validate that inactive drivers cannot be available"""
        from django.core.exceptions import ValidationError
        
        if self.is_available and not self.user.is_active:
            raise ValidationError(
                'An inactive driver cannot be marked as available. '
                'Please activate the user account first.'
            )
    
    
class Owner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owner_profile')
    national_id = models.CharField(max_length=50, unique=True)
    photo = models.ImageField(upload_to='owners/photos/', null=True, blank=True)
    company_name = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        db_table = 'owners'

    def __str__(self):
        return f"Owner: {self.user.email}"


class OwnerDriverRelation(models.Model):
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name='driver_relations')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='owner_relations')
    accepted = models.BooleanField(default=False)
    moto_assigned = models.ForeignKey(
        'motorcycles.Motorcycle',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owner_driver_relations'
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'owner_driver_relation'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['owner', 'driver'], name='unique_owner_driver_relation')
        ]
        indexes = [
            models.Index(fields=['owner', 'accepted']),
            models.Index(fields=['driver', 'accepted']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.owner_id} -> {self.driver_id} ({'accepted' if self.accepted else 'pending'})"


class Admin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    permissions = models.JSONField(default=dict)
    created_at = models.DateTimeField(default=timezone.now)


    class Meta:
        db_table = 'admins'

    def __str__(self):
        return f"Admin: {self.user.email}"
