from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal


class Location(models.Model):
    latitude = models.DecimalField(
        max_digits=9, 
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal('-90')),
            MaxValueValidator(Decimal('90'))
        ],
        help_text="Latitude between -90 and 90"
    )
    longitude = models.DecimalField(
        max_digits=9, 
        decimal_places=6,
        validators=[
            MinValueValidator(Decimal('-180')),
            MaxValueValidator(Decimal('180'))
        ],
        help_text="Longitude between -180 and 180"
    )
    address = models.CharField(max_length=500, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'locations'

    def __str__(self):
        return f"Location: ({self.latitude}, {self.longitude})"


class Rating(models.Model):
    rider = models.ForeignKey('users.Customer', on_delete=models.CASCADE, related_name='ratings_given')
    driver = models.ForeignKey('users.Driver', on_delete=models.CASCADE, related_name='ratings_received')
    ride = models.ForeignKey('rides.Ride', on_delete=models.CASCADE, related_name='rating', null=True)
    score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'ratings'
        unique_together = ['rider', 'ride']

    def __str__(self):
        return f"Rating: {self.score} by {self.rider.user.email}"


class Promotion(models.Model):
    PROMO_TYPES = [
        ('DISCOUNT', 'Réduction'),
        ('BONUS', 'Bonus'),
        ('LOYALTY', 'Fidélité'),
    ]

    code = models.CharField(max_length=50, unique=True)
    discount = models.DecimalField(max_digits=5, decimal_places=2)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    type = models.CharField(max_length=10, choices=PROMO_TYPES)
    is_active = models.BooleanField(default=True)
    max_uses = models.IntegerField(default=100)
    current_uses = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'promotions'

    def __str__(self):
        return f"Promo: {self.code} - {self.discount}%"

    def is_valid(self):
        now = timezone.now()
        return (
            self.is_active and 
            self.valid_from <= now <= self.valid_to and
            self.current_uses < self.max_uses
        )