from django.db import models
from django.utils import timezone


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('RIDE_REQUEST', 'Demande de course'),
        ('RIDE_ACCEPTED', 'Course acceptée'),
        ('RIDE_STARTED', 'Course démarrée'),
        ('RIDE_COMPLETED', 'Course terminée'),
        ('RIDE_CANCELLED', 'Course annulée'),
        ('DELIVERY_REQUEST', 'Demande de livraison'),
        ('DELIVERY_ACCEPTED', 'Livraison acceptée'),
        ('DELIVERY_PICKED_UP', 'Colis récupéré'),
        ('DELIVERY_DELIVERED', 'Colis livré'),
        ('DRIVER_ASSIGNED', 'Chauffeur assigné'),
        ('DRIVER_UNASSIGNED', 'Chauffeur désassigné'),
        ('MOTORCYCLE_ASSIGNED', 'Moto assignée'),
        ('MOTORCYCLE_UNASSIGNED', 'Moto désassignée'),
        ('MOTORCYCLE_CREATED', 'Moto créée'),
        ('MOTORCYCLE_UPDATED', 'Moto modifiée'),
        ('MOTORCYCLE_DELETED', 'Moto supprimée'),
        ('MAINTENANCE_SCHEDULED', 'Maintenance planifiée'),
        ('MAINTENANCE_COMPLETED', 'Maintenance terminée'),
        ('REPORT_SUBMITTED', 'Rapport soumis'),
        ('REPORT_REVIEWED', 'Rapport traité'),
        ('PAYMENT', 'Paiement'),
        ('PAYMENT_RECEIVED', 'Paiement reçu'),
        ('PAYMENT_FAILED', 'Paiement échoué'),
        ('REVENUE_CREATED', 'Revenu généré'),
        ('USER_REGISTERED', 'Nouvel utilisateur'),
        ('USER_UPDATED', 'Utilisateur modifié'),
        ('DRIVER_REGISTERED', 'Nouveau chauffeur'),
        ('OWNER_REGISTERED', 'Nouveau propriétaire'),
        ('NEW_MESSAGE', 'Nouveau message'),
        ('PROMOTION', 'Promotion'),
        ('SOS', 'SOS'),
        ('SYSTEM', 'Système'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Références optionnelles
    ride = models.ForeignKey('rides.Ride', on_delete=models.SET_NULL, null=True, blank=True)
    delivery = models.ForeignKey('rides.Delivery', on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notifications'
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['sent_at']),
        ]

    def __str__(self):
        return f"{self.type} - {self.user.email}"

    def mark_as_read(self):
        """Marquer la notification comme lue"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()


class Message(models.Model):
    sender = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='received_messages')
    
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    
    ride = models.ForeignKey('rides.Ride', on_delete=models.SET_NULL, null=True, blank=True)
    
    sent_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'messages'
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['sender', 'recipient']),
            models.Index(fields=['sent_at']),
        ]

    def __str__(self):
        return f"Message from {self.sender.email} to {self.recipient.email}"


class SOS(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('RESOLVED', 'Résolue'),
        ('FALSE_ALARM', 'Fausse alerte'),
    ]

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='sos_alerts')
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    description = models.TextField(null=True, blank=True)
    
    triggered_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    ride = models.ForeignKey('rides.Ride', on_delete=models.SET_NULL, null=True, blank=True)
    delivery = models.ForeignKey('rides.Delivery', on_delete=models.SET_NULL, null=True, blank=True)
    
    responder = models.ForeignKey('users.Admin', on_delete=models.SET_NULL, null=True, blank=True)
    resolution_notes = models.TextField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sos_alerts'
        ordering = ['-triggered_at']
        indexes = [
            models.Index(fields=['status', 'triggered_at']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"SOS Alert #{self.id} - {self.user.email} - {self.status}"

    def trigger_alert(self):
        """Déclencher l'alerte SOS"""
        # Notifier les admins
        from users.models import Admin
        admins = Admin.objects.all()
        
        for admin in admins:
            Notification.objects.create(
                user=admin.user,
                type='SOS',
                title='ALERTE SOS',
                message=f'Alerte SOS déclenchée par {self.user.email} à {self.location}',
            )

    def resolve(self, admin, notes=''):
        """Résoudre l'alerte SOS"""
        self.status = 'RESOLVED'
        self.resolved_at = timezone.now()
        self.responder = admin
        self.resolution_notes = notes
        self.save()
        
        # Notifier l'utilisateur
        Notification.objects.create(
            user=self.user,
            type='SOS',
            title='SOS Résolue',
            message='Votre alerte SOS a été résolue',
        )


class Rating(models.Model):
    """
    Système d'évaluation pour les courses
    """
    RATING_TYPES = [
        ('DRIVER_TO_CUSTOMER', 'Chauffeur évalue Client'),
        ('CUSTOMER_TO_DRIVER', 'Client évalue Chauffeur'),
    ]
    
    # Qui évalue qui
    rater = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='ratings_given')
    rated = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='ratings_received')
    
    rating_type = models.CharField(max_length=30, choices=RATING_TYPES)
    
    # Note de 1 à 5
    score = models.IntegerField()
    
    # Commentaire optionnel
    comment = models.TextField(blank=True, null=True)
    
    # Course ou livraison associée
    ride = models.ForeignKey('rides.Ride', on_delete=models.CASCADE, null=True, blank=True, related_name='ratings')
    delivery = models.ForeignKey('rides.Delivery', on_delete=models.CASCADE, null=True, blank=True, related_name='ratings')
    
    # Critères d'évaluation (optionnels)
    punctuality = models.IntegerField(null=True, blank=True, help_text="Ponctualité (1-5)")
    courtesy = models.IntegerField(null=True, blank=True, help_text="Courtoisie (1-5)")
    safety = models.IntegerField(null=True, blank=True, help_text="Sécurité (1-5)")
    vehicle_condition = models.IntegerField(null=True, blank=True, help_text="État du véhicule (1-5)")
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_ratings'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['rater', 'rated']),
            models.Index(fields=['ride']),
            models.Index(fields=['created_at']),
        ]
        # Une seule évaluation par utilisateur par course
        unique_together = [['rater', 'ride'], ['rater', 'delivery']]
    
    def __str__(self):
        return f"Rating {self.score}/5 from {self.rater.email} to {self.rated.email}"
    
    def clean(self):
        from django.core.exceptions import ValidationError
        
        # Valider le score
        if not 1 <= self.score <= 5:
            raise ValidationError({'score': 'Le score doit être entre 1 et 5'})
        
        # Valider les critères optionnels
        for field in ['punctuality', 'courtesy', 'safety', 'vehicle_condition']:
            value = getattr(self, field)
            if value is not None and not 1 <= value <= 5:
                raise ValidationError({field: f'{field} doit être entre 1 et 5'})
        
        # Vérifier qu'il y a une course ou livraison
        if not self.ride and not self.delivery:
            raise ValidationError('Une course ou livraison doit être associée')
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
        
        # Mettre à jour la moyenne de l'utilisateur évalué
        self.update_user_average_rating()
    
    def update_user_average_rating(self):
        """Mettre à jour la note moyenne de l'utilisateur évalué"""
        from django.db.models import Avg
        
        avg_rating = Rating.objects.filter(rated=self.rated).aggregate(Avg('score'))['score__avg']
        
        if hasattr(self.rated, 'driver'):
            self.rated.driver.average_rating = avg_rating or 0
            self.rated.driver.total_ratings = Rating.objects.filter(rated=self.rated).count()
            self.rated.driver.save()
        elif hasattr(self.rated, 'customer'):
            self.rated.customer.average_rating = avg_rating or 0
            self.rated.customer.total_ratings = Rating.objects.filter(rated=self.rated).count()
            self.rated.customer.save()            self.rated.customer.save()


class Problem(models.Model):
    """
    Système de signalement de problèmes
    """
    PROBLEM_TYPES = [
        ('DRIVER_BEHAVIOR', 'Comportement du chauffeur'),
        ('VEHICLE_CONDITION', 'État du véhicule'),
        ('ROUTE_ISSUE', 'Problème de trajet'),
        ('PAYMENT_ISSUE', 'Problème de paiement'),
        ('APP_BUG', 'Bug de l\'application'),
        ('SAFETY_CONCERN', 'Préoccupation de sécurité'),
        ('OTHER', 'Autre'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('IN_REVIEW', 'En cours d\'examen'),
        ('RESOLVED', 'Résolu'),
        ('CLOSED', 'Fermé'),
    ]
    
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='reported_problems')
    problem_type = models.CharField(max_length=30, choices=PROBLEM_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Références optionnelles
    ride = models.ForeignKey('rides.Ride', on_delete=models.SET_NULL, null=True, blank=True)
    delivery = models.ForeignKey('rides.Delivery', on_delete=models.SET_NULL, null=True, blank=True)
    driver = models.ForeignKey('users.Driver', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Réponse de l'admin
    admin_response = models.TextField(null=True, blank=True)
    resolved_by = models.ForeignKey('users.Admin', on_delete=models.SET_NULL, null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'problems'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Problem #{self.id} - {self.problem_type} - {self.user.username}"
