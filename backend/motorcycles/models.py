from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords


class Motorcycle(models.Model):
    owner = models.ForeignKey('users.Owner', on_delete=models.CASCADE, related_name='motorcycles')
    assigned_driver = models.OneToOneField('users.Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='motorcycle')
    
    plate_number = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=100)
    color = models.CharField(max_length=50, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    # NOUVEAU: Moto gérée par le chauffeur lui-même
    is_self_owned = models.BooleanField(default=False)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # History tracking - track driver assignments, status changes
    history = HistoricalRecords()

    class Meta:
        db_table = 'motorcycles'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner']),
            models.Index(fields=['plate_number']),
        ]

    def __str__(self):
        return f"{self.brand} {self.model} - {self.plate_number}"

    def assign_driver(self, driver):
        """Assigner un chauffeur à la moto"""
        self.assigned_driver = driver
        driver.plate_number = self.plate_number
        driver.save()
        self.save()
        return True

class Maintenance(models.Model):
    MAINTENANCE_TYPES = [
        ('ROUTINE', 'Entretien de routine'),
        ('REPAIR', 'Réparation'),
        ('INSPECTION', 'Inspection'),
        ('EMERGENCY', 'Urgence'),
    ]

    STATUS_CHOICES = [
        ('SCHEDULED', 'Planifiée'),
        ('IN_PROGRESS', 'En cours'),
        ('COMPLETED', 'Terminée'),
        ('CANCELLED', 'Annulée'),
    ]

    motorcycle = models.ForeignKey(Motorcycle, on_delete=models.CASCADE, related_name='maintenances')
    type = models.CharField(max_length=20, choices=MAINTENANCE_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    scheduled_date = models.DateTimeField()
    completed_date = models.DateTimeField(null=True, blank=True)
    
    mechanic_name = models.CharField(max_length=200, null=True, blank=True)
    garage_name = models.CharField(max_length=200, null=True, blank=True)
    
    notes = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # History tracking - track maintenance status changes
    history = HistoricalRecords()

    class Meta:
        db_table = 'maintenances'
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"Maintenance {self.type} - {self.motorcycle.plate_number}"

    def complete_maintenance(self):
        #Marquer la maintenance comme terminée
        self.status = 'COMPLETED'
        self.completed_date = timezone.now()
        self.motorcycle.last_maintenance = self.completed_date
        self.motorcycle.save()
        self.save()