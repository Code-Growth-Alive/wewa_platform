from django.db import models
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import time
from decimal import Decimal
from simple_history.models import HistoricalRecords


class PricingConfig(models.Model):
    # Prix de base
    base_fare = models.DecimalField(max_digits=10, decimal_places=2, default=2000, 
                                    help_text="Prix de base (CDF)")
    price_per_km = models.DecimalField(max_digits=10, decimal_places=2, default=500,
                                       help_text="Prix par km (CDF)")
    price_per_min = models.DecimalField(max_digits=10, decimal_places=2, default=100,
                                        help_text="Prix par minute (CDF)")
    
    # Limite de surge pricing
    surge_cap_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.15,
                                               help_text="Multiplicateur maximum (ex: 1.15 = +15%)")
    
    # Coûts d'exploitation
    fuel_cost_per_km = models.DecimalField(max_digits=10, decimal_places=2, default=70,
                                           help_text="Coût carburant par km (CDF)")
    time_cost_per_min = models.DecimalField(max_digits=10, decimal_places=2, default=21,
                                           help_text="Coût temps par minute (CDF)")
    
    # Vitesse moyenne
    average_speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, default=25,
                                           help_text="Vitesse moyenne (km/h)")
    
    # Marges de profit par palier de distance
    margin_tier_1_3_km = models.DecimalField(max_digits=4, decimal_places=2, default=0.10,
                                             help_text="Marge pour 1-3 km (ex: 0.10 = 10%)")
    margin_tier_4_6_km = models.DecimalField(max_digits=4, decimal_places=2, default=0.15,
                                             help_text="Marge pour 4-6 km")
    margin_tier_7_10_km = models.DecimalField(max_digits=4, decimal_places=2, default=0.20,
                                              help_text="Marge pour 7-10 km")
    margin_tier_11_15_km = models.DecimalField(max_digits=4, decimal_places=2, default=0.25,
                                               help_text="Marge pour 11-15 km")
    margin_tier_16_plus_km = models.DecimalField(max_digits=4, decimal_places=2, default=0.28,
                                                  help_text="Marge pour 16+ km")
    
    # Multiplicateurs de trafic
    traffic_light = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    traffic_normal = models.DecimalField(max_digits=4, decimal_places=2, default=1.15)
    traffic_moderate = models.DecimalField(max_digits=4, decimal_places=2, default=1.25)
    traffic_heavy = models.DecimalField(max_digits=4, decimal_places=2, default=1.35)
    traffic_peak = models.DecimalField(max_digits=4, decimal_places=2, default=1.4)
    
    # Multiplicateurs de demande
    demand_low = models.DecimalField(max_digits=4, decimal_places=2, default=0.9)
    demand_normal = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    demand_medium = models.DecimalField(max_digits=4, decimal_places=2, default=1.15)
    demand_high = models.DecimalField(max_digits=4, decimal_places=2, default=1.3)
    demand_surge = models.DecimalField(max_digits=4, decimal_places=2, default=1.5)
    
    # Pourcentages de répartition des revenus
    driver_revenue_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=75.00,
        help_text="Pourcentage du revenu pour le chauffeur (ex: 75.00 = 75%)"
    )
    owner_revenue_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=15.00,
        help_text="Pourcentage du revenu pour le propriétaire (ex: 15.00 = 15%)"
    )
    platform_revenue_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=10.00,
        help_text="Pourcentage de commission pour la plateforme (ex: 10.00 = 10%)"
    )
    
    # Métadonnées
    is_active = models.BooleanField(default=True, help_text="Configuration active")
    name = models.CharField(max_length=100, default="Configuration par défaut")
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pricing_configs'
        ordering = ['-created_at']
        verbose_name = "Configuration de tarification"
        verbose_name_plural = "Configurations de tarification"
    
    def __str__(self):
        return f"{self.name} {'(Active)' if self.is_active else '(Inactive)'}"
    
    def clean(self):
        """Validation pour s'assurer que les pourcentages de revenus totalisent 100%"""
        from django.core.exceptions import ValidationError
        
        total_percentage = (
            self.driver_revenue_percentage + 
            self.owner_revenue_percentage + 
            self.platform_revenue_percentage
        )
        
        if total_percentage != Decimal('100.00'):
            raise ValidationError({
                'driver_revenue_percentage': f'La somme des pourcentages de revenus doit être 100%. Actuellement: {total_percentage}%'
            })
    
    def save(self, *args, **kwargs):
        """Override save to call clean()"""
        self.clean()
        super().save(*args, **kwargs)
    
    def get_margin_for_distance(self, distance_km: float) -> Decimal:
        """Obtenir la marge de profit pour une distance donnée"""
        if 1 <= distance_km <= 3:
            return self.margin_tier_1_3_km
        elif 4 <= distance_km <= 6:
            return self.margin_tier_4_6_km
        elif 7 <= distance_km <= 10:
            return self.margin_tier_7_10_km
        elif 11 <= distance_km <= 15:
            return self.margin_tier_11_15_km
        else:
            return self.margin_tier_16_plus_km
    
    def get_traffic_multiplier(self, traffic_condition: str) -> Decimal:
        """Obtenir le multiplicateur de trafic"""
        multipliers = {
            'light': self.traffic_light,
            'normal': self.traffic_normal,
            'moderate': self.traffic_moderate,
            'heavy': self.traffic_heavy,
            'peak': self.traffic_peak,
        }
        return multipliers.get(traffic_condition, self.traffic_normal)
    
    def get_demand_multiplier(self, demand_level: str) -> Decimal:
        """Obtenir le multiplicateur de demande"""
        multipliers = {
            'low': self.demand_low,
            'normal': self.demand_normal,
            'medium': self.demand_medium,
            'high': self.demand_high,
            'surge': self.demand_surge,
        }
        return multipliers.get(demand_level, self.demand_normal)


class Payment(models.Model):
    PAYMENT_METHODS = [
        ('CASH', 'Espèces'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Carte bancaire'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('COMPLETED', 'Complété'),
        ('FAILED', 'Échoué'),
        ('REFUNDED', 'Remboursé'),
    ]

    ride = models.OneToOneField('rides.Ride', on_delete=models.CASCADE, null=True, blank=True, related_name='payment')
    delivery = models.OneToOneField('rides.Delivery', on_delete=models.CASCADE, null=True, blank=True, related_name='payment')
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    
    promotion = models.ForeignKey('core.Promotion', on_delete=models.SET_NULL, null=True, blank=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # FlexPaie Payment Gateway Integration
    payment_gateway = models.CharField(
        max_length=50,
        default='cash',
        choices=[
            ('cash', 'Espèces'),
            ('flexpay', 'FlexPaie'),
        ],
        help_text='Payment gateway used for processing'
    )
    flexpay_order_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
        help_text='Order ID from FlexPaie API'
    )
    flexpay_status = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=[
            ('pending', 'Pending'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
        ],
        help_text='Last known status from FlexPaie'
    )
    flexpay_response = models.JSONField(
        null=True,
        blank=True,
        help_text='Full response from FlexPaie API'
    )
    last_flexpay_check = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last time payment status was verified with FlexPaie'
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # History tracking - critical for financial audit trail
    history = HistoricalRecords()

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'payment_date']),
            models.Index(fields=['transaction_id']),
        ]

    def __str__(self):
        return f"Payment #{self.id} - {self.amount} USD - {self.status}"

    def process_payment(self):
        """Traiter le paiement"""
        if self.status == 'PENDING':
            # Logique de traitement de paiement
            self.status = 'COMPLETED'
            self.payment_date = timezone.now()
            self.save()
            return True
        return False


class Revenue(models.Model):
    REVENUE_TYPES = [
        ('RIDE', 'Course'),
        ('DELIVERY', 'Livraison'),
        ('BONUS', 'Bonus'),
    ]

    # Link to payment (OneToOne relationship)
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name='revenue',
        null=True,
        blank=True,
        help_text="Paiement associé à ce revenu"
    )
    
    driver = models.ForeignKey('users.Driver', on_delete=models.CASCADE, null=True, blank=True, related_name='revenues')
    owner = models.ForeignKey('users.Owner', on_delete=models.CASCADE, null=True, blank=True, related_name='revenues')
    
    # Revenue split amounts
    driver_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Montant pour le chauffeur")
    owner_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Montant pour le propriétaire")
    platform_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Commission de la plateforme")
    
    # Percentages used (for audit trail)
    driver_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=75, help_text="Pourcentage chauffeur")
    owner_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=15, help_text="Pourcentage propriétaire")
    platform_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10, help_text="Pourcentage plateforme")
    
    # Legacy fields
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    period = models.DateField()
    type = models.CharField(max_length=20, choices=REVENUE_TYPES)
    
    ride = models.ForeignKey('rides.Ride', on_delete=models.SET_NULL, null=True, blank=True)
    delivery = models.ForeignKey('rides.Delivery', on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'revenues'
        ordering = ['-period', '-created_at']
        indexes = [
            models.Index(fields=['driver', 'period']),
            models.Index(fields=['owner', 'period']),
            models.Index(fields=['payment']),
            models.Index(fields=['period']),
            models.Index(fields=['driver', 'period', 'type']),
            models.Index(fields=['owner', 'period', 'type']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Revenue: {self.amount} USD - {self.period}"

    @staticmethod
    def calculate_daily(driver=None, owner=None, date=None):
        """Calculer le revenu journalier"""
        if date is None:
            date = timezone.now().date()
        
        query = Q(period=date)
        if driver:
            query &= Q(driver=driver)
        if owner:
            query &= Q(owner=owner)
        
        return Revenue.objects.filter(query).aggregate(total=Sum('amount'))['total'] or 0

    @staticmethod
    def calculate_weekly(driver=None, owner=None, start_date=None):
        """Calculer le revenu hebdomadaire"""
        if start_date is None:
            start_date = timezone.now().date()
        end_date = start_date + timezone.timedelta(days=7)
        
        query = Q(period__gte=start_date, period__lt=end_date)
        if driver:
            query &= Q(driver=driver)
        if owner:
            query &= Q(owner=owner)
        
        return Revenue.objects.filter(query).aggregate(total=Sum('amount'))['total'] or 0

    @staticmethod
    def calculate_monthly(driver=None, owner=None, year=None, month=None):
        """Calculer le revenu mensuel"""
        if year is None:
            year = timezone.now().year
        if month is None:
            month = timezone.now().month
        
        query = Q(period__year=year, period__month=month)
        if driver:
            query &= Q(driver=driver)
        if owner:
            query &= Q(owner=owner)
        
        return Revenue.objects.filter(query).aggregate(total=Sum('amount'))['total'] or 0