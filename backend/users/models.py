from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email est requis')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('CUSTOMER', 'Client'),
        ('DRIVER', 'Chauffeur'),
        ('OWNER', 'Propriétaire'),
        ('ADMIN', 'Administrateur'),
    ]

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone', 'role']
    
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
    thumbnail = models.ImageField(upload_to='customers/thumbnails/', null=True, blank=True)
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
    national_id = models.CharField(max_length=50, unique=True)
    driver_license = models.CharField(max_length=50, unique=True)
    photo = models.ImageField(upload_to='drivers/photos/', null=True, blank=True)
    thumbnail = models.ImageField(upload_to='drivers/thumbnails/', null=True, blank=True)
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
    
    
class Owner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owner_profile')
    national_id = models.CharField(max_length=50, unique=True)
    photo = models.ImageField(upload_to='owners/photos/', null=True, blank=True)
    thumbnail = models.ImageField(upload_to='owners/thumbnails/', null=True, blank=True)
    company_name = models.CharField(max_length=200, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        db_table = 'owners'

    def __str__(self):
        return f"Owner: {self.user.email}"


class Admin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    permissions = models.JSONField(default=dict)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'admins'

    def __str__(self):
        return f"Admin: {self.user.email}"