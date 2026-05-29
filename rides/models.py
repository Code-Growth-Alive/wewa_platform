from django.db import models
from django.utils import timezone
from decimal import Decimal
from simple_history.models import HistoricalRecords


class Ride(models.Model):
    # Statuts de course (compatibilité maintenue)
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('IN_PROGRESS', 'En cours'),
        ('COMPLETED', 'Terminée'),
        ('CANCELLED', 'Annulée'),
    ]
    
    # Types de service
    SERVICE_TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('premium', 'Premium'),
        ('economique', 'Économique'),
    ]

    customer = models.ForeignKey('users.Customer', on_delete=models.CASCADE, related_name='rides')
    driver = models.ForeignKey('users.Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='rides')
    pickup_location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='pickup_rides')
    destination = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='destination_rides')
    
    # Prix et distance
    estimated_price = models.DecimalField(max_digits=10, decimal_places=2)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # en km
    duration_min = models.DecimalField(
        max_digits=6, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Durée estimée/réelle en minutes"
    )
    
    # Type de service
    service_type = models.CharField(
        max_length=20, 
        choices=SERVICE_TYPE_CHOICES, 
        default='standard',
        help_text="Type de service demandé"
    )
    
    request_time = models.DateTimeField(default=timezone.now)
    accepted_time = models.DateTimeField(null=True, blank=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    cancellation_reason = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # History tracking - track status changes, price changes, etc.
    history = HistoricalRecords()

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

    def calculate_price(self, traffic_condition=None, demand_level=None):
        """
        Calculer le prix basé sur la distance en utilisant le moteur de pricing dynamique.
        
        Args:
            traffic_condition: Condition du trafic (si None, détection automatique)
            demand_level: Niveau de demande (si None, utilise 'normal')
        
        Returns:
            Prix estimé en CDF
        """
        if not self.distance:
            return Decimal('0')
        
        # Import du moteur de pricing
        from payments.models import PricingConfig
        from payments.pricing_engine import DynamicPricingEngine
        
        # Récupérer la configuration active
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            config = PricingConfig.objects.create(
                name="Configuration par défaut",
                is_active=True
            )
        
        # Créer le moteur
        engine = DynamicPricingEngine(config)
        
        # Déterminer les conditions
        if traffic_condition is None:
            traffic_condition = engine.get_current_traffic_condition()
        
        if demand_level is None:
            demand_level = 'normal'
        
        # Calculer la durée estimée si nécessaire
        duration_min = None
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds() / 60
            duration_min = float(duration)
        
        # Calculer le prix
        result = engine.calculate_our_price(
            distance_km=float(self.distance),
            duration_min=duration_min,
            traffic_condition=traffic_condition,
            demand_level=demand_level
        )
        
        self.estimated_price = Decimal(str(result['our_price']))
        return self.estimated_price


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
    pickup_confirmed_by_customer = models.BooleanField(default=False)
    deposit_signaled_at = models.DateTimeField(null=True, blank=True)
    deposit_confirmed_by_customer = models.BooleanField(default=False)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    package_description = models.TextField(null=True, blank=True)
    recipient_name = models.CharField(max_length=200)
    recipient_phone = models.CharField(max_length=20)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # History tracking - track delivery status changes
    history = HistoricalRecords()

    class Meta:
        db_table = 'deliveries'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', 'status']),
            models.Index(fields=['driver', 'status']),
        ]

    def __str__(self):
        return f"Delivery #{self.id} - {self.status}"
