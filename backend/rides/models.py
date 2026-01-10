from django.db import models
from django.utils import timezone
from decimal import Decimal


class Ride(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('IN_PROGRESS', 'En cours'),
        ('COMPLETED', 'Terminée'),
        ('CANCELLED', 'Annulée'),
    ]

    customer = models.ForeignKey('users.Customer', on_delete=models.CASCADE, related_name='rides')
    driver = models.ForeignKey('users.Driver', on_delete=models.SET_NULL, null=True, related_name='rides')
    pickup_location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='pickup_rides')
    destination = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='destination_rides')
    
    estimated_price = models.DecimalField(max_digits=10, decimal_places=2)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # en km
    
    request_time = models.DateTimeField(default=timezone.now)
    accepted_time = models.DateTimeField(null=True, blank=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    cancellation_reason = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rides'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', 'status']),
            models.Index(fields=['driver', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Ride #{self.id} - {self.status}"

    def calculate_price(self):
        """Calculer le prix basé sur la distance"""
        if self.distance:
            base_price = Decimal('1.5')  # Prix de base
            price_per_km = Decimal('0.5')  # Prix par km
            self.estimated_price = base_price + (self.distance * price_per_km)
            return self.estimated_price
        return Decimal('0')


class Delivery(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('PICKED_UP', 'Récupérée'),
        ('IN_TRANSIT', 'En transit'),
        ('DELIVERED', 'Livrée'),
        ('CANCELLED', 'Annulée'),
    ]

    customer = models.ForeignKey('users.Customer', on_delete=models.CASCADE, related_name='deliveries')
    driver = models.ForeignKey('users.Driver', on_delete=models.SET_NULL, null=True, related_name='deliveries')
    pickup_point = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='pickup_deliveries')
    delivery_point = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='destination_deliveries')
    
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    order_time = models.DateTimeField(default=timezone.now)
    accepted_time = models.DateTimeField(null=True, blank=True)
    pickup_time = models.DateTimeField(null=True, blank=True)
    delivery_time = models.DateTimeField(null=True, blank=True)
    estimated_delivery_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    package_description = models.TextField(null=True, blank=True)
    recipient_name = models.CharField(max_length=200)
    recipient_phone = models.CharField(max_length=20)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'deliveries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', 'status']),
            models.Index(fields=['driver', 'status']),
        ]

    def __str__(self):
        return f"Delivery #{self.id} - {self.status}"