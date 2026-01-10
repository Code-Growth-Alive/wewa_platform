from django.db import models
from django.utils import timezone


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('RIDE_REQUEST', 'Demande de course'),
        ('RIDE_ACCEPTED', 'Course acceptée'),
        ('RIDE_STARTED', 'Course démarrée'),
        ('RIDE_COMPLETED', 'Course terminée'),
        ('PAYMENT', 'Paiement'),
        ('PROMOTION', 'Promotion'),
        ('SOS', 'SOS'),
        ('SYSTEM', 'Système'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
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