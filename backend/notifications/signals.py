"""
Signals for automatic notifications in Wewa Platform
Automatically creates notifications for important events
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Message, Notification


@receiver(post_save, sender=Message)
def create_notification_on_new_message(sender, instance, created, **kwargs):
    """
    Automatically create a notification when a new message is sent
    Notifies the recipient about the new message
    """
    # Only create notification for new messages
    if created:
        # Get sender name/email for notification
        sender_name = instance.sender.email.split('@')[0].title()
        
        # Create preview of message (first 50 chars)
        message_preview = instance.content[:50]
        if len(instance.content) > 50:
            message_preview += "..."
        
        # Create notification for recipient
        Notification.objects.create(
            user=instance.recipient,
            type='NEW_MESSAGE',
            title=f'💬 Nouveau message de {sender_name}',
            message=f'{sender_name} vous a envoyé un message: "{message_preview}"',
            ride=instance.ride if instance.ride else None
        )
        
        print(f"✅ Notification created: New message from {instance.sender.email} to {instance.recipient.email}")
