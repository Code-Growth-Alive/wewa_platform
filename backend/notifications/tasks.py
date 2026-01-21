"""
Celery tasks for asynchronous notification and SOS processing
"""
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_async(self, user_id, notification_type, title, message, **kwargs):
    """
    Send notification asynchronously
    
    Args:
        user_id: ID of the user to notify
        notification_type: Type of notification
        title: Notification title
        message: Notification message
        **kwargs: Additional fields (ride_id, delivery_id, etc.)
    """
    try:
        from .models import Notification
        from users.models import User
        
        user = User.objects.get(id=user_id)
        
        # Create notification
        notification = Notification.objects.create(
            user=user,
            type=notification_type,
            title=title,
            message=message,
            ride_id=kwargs.get('ride_id'),
            delivery_id=kwargs.get('delivery_id')
        )
        
        logger.info(f"Notification {notification.id} sent to user {user_id}")
        
        # Push notifications - DISABLED FOR NOW
        # if hasattr(user, 'fcm_token') and user.fcm_token:
        #     send_push_notification.delay(user.fcm_token, title, message)
        
        # SMS notifications - DISABLED FOR NOW
        # if notification_type in ['SOS', 'PAYMENT'] and user.phone:
        #     send_sms_notification.delay(user.phone, message)
        
        return notification.id
        
    except Exception as exc:
        logger.error(f"Error sending notification: {exc}")
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@shared_task(bind=True, max_retries=3)
def trigger_sos_alert_async(self, sos_id):
    """
    Trigger SOS alert asynchronously and notify all admins
    
    Args:
        sos_id: ID of the SOS alert
    """
    try:
        from .models import SOS, Notification
        from users.models import Admin
        
        sos = SOS.objects.select_related('user', 'location').get(id=sos_id)
        
        # Get all admins
        admins = Admin.objects.select_related('user').all()
        
        logger.warning(f"🚨 SOS ALERT triggered by {sos.user.email} at {sos.location.address}")
        
        # Notify all admins immediately
        notifications_created = 0
        for admin in admins:
            notification = Notification.objects.create(
                user=admin.user,
                type='SOS',
                title='🚨 ALERTE SOS URGENTE',
                message=f'Alerte SOS déclenchée par {sos.user.email} à {sos.location.address}. Description: {sos.description or "Non spécifiée"}',
            )
            notifications_created += 1
            
            # Push notifications - DISABLED FOR NOW
            # if hasattr(admin.user, 'fcm_token') and admin.user.fcm_token:
            #     send_push_notification.apply_async(
            #         args=[admin.user.fcm_token, '🚨 ALERTE SOS', notification.message],
            #         priority=10  # Highest priority
            #     )
            
            # SMS notifications - DISABLED FOR NOW
            # if admin.user.phone:
            #     send_sms_notification.apply_async(
            #         args=[admin.user.phone, f"SOS: {sos.user.email} - {sos.location.address}"],
            #         priority=10
            #     )
        
        logger.info(f"SOS alert {sos_id}: {notifications_created} admins notified")
        
        return {
            'sos_id': sos_id,
            'admins_notified': notifications_created,
            'status': 'success'
        }
        
    except Exception as exc:
        logger.error(f"Error triggering SOS alert: {exc}")
        raise self.retry(exc=exc, countdown=30 * (2 ** self.request.retries))


@shared_task
def send_push_notification(fcm_token, title, message):
    """
    Send push notification via Firebase Cloud Messaging
    DISABLED FOR NOW - Firebase is not configured
    
    Args:
        fcm_token: Firebase Cloud Messaging token
        title: Notification title
        message: Notification body
    """
    logger.info(f"Push notification skipped (Firebase disabled): {title}")
    return None
    
    # COMMENTED OUT - Firebase not used for now
    # try:
    #     # Import Firebase Admin SDK
    #     import firebase_admin
    #     from firebase_admin import messaging
    #     
    #     # Initialize Firebase if not already done
    #     if not firebase_admin._apps:
    #         # You'll need to add your Firebase credentials
    #         # firebase_admin.initialize_app()
    #         logger.warning("Firebase not initialized. Push notification skipped.")
    #         return
    #     
    #     # Create message
    #     fcm_message = messaging.Message(
    #         notification=messaging.Notification(
    #             title=title,
    #             body=message,
    #         ),
    #         token=fcm_token,
    #     )
    #     
    #     # Send message
    #     response = messaging.send(fcm_message)
    #     logger.info(f"Push notification sent: {response}")
    #     return response
    #     
    # except Exception as e:
    #     logger.error(f"Error sending push notification: {e}")
    #     return None


@shared_task
def send_sms_notification(phone, message):
    """
    Send SMS notification via Twilio
    DISABLED FOR NOW - Twilio is not configured
    
    Args:
        phone: Phone number in E.164 format
        message: SMS message body
    """
    logger.info(f"SMS notification skipped (Twilio disabled) to {phone}: {message[:50]}...")
    return None
    
    # COMMENTED OUT - Twilio not used for now
    # try:
    #     from twilio.rest import Client
    #     from django.conf import settings
    #     
    #     # Check if Twilio is configured
    #     if not hasattr(settings, 'TWILIO_ACCOUNT_SID'):
    #         logger.warning("Twilio not configured. SMS notification skipped.")
    #         return
    #     
    #     client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    #     
    #     sms = client.messages.create(
    #         body=message,
    #         from_=settings.TWILIO_PHONE_NUMBER,
    #         to=phone
    #     )
    #     
    #     logger.info(f"SMS sent to {phone}: {sms.sid}")
    #     return sms.sid
    #     
    # except Exception as e:
    #     logger.error(f"Error sending SMS: {e}")
    #     return None


@shared_task
def send_bulk_notifications(user_ids, notification_type, title, message):
    """
    Send notifications to multiple users asynchronously
    
    Args:
        user_ids: List of user IDs
        notification_type: Type of notification
        title: Notification title
        message: Notification message
    """
    results = []
    for user_id in user_ids:
        task = send_notification_async.delay(user_id, notification_type, title, message)
        results.append(task.id)
    
    logger.info(f"Bulk notifications dispatched: {len(results)} tasks")
    return results


@shared_task
def cleanup_old_notifications():
    """
    Cleanup old read notifications (older than 30 days)
    Runs daily via Celery Beat
    """
    try:
        from .models import Notification
        
        cutoff_date = timezone.now() - timedelta(days=30)
        
        deleted_count, _ = Notification.objects.filter(
            is_read=True,
            read_at__lt=cutoff_date
        ).delete()
        
        logger.info(f"Cleaned up {deleted_count} old notifications")
        return deleted_count
        
    except Exception as e:
        logger.error(f"Error cleaning up notifications: {e}")
        return 0


@shared_task
def check_active_sos_alerts():
    """
    Check for SOS alerts that have been active too long
    Runs every 5 minutes via Celery Beat
    """
    try:
        from .models import SOS
        from users.models import Admin
        
        # Find SOS alerts active for more than 10 minutes
        cutoff_time = timezone.now() - timedelta(minutes=10)
        
        stale_alerts = SOS.objects.filter(
            status='ACTIVE',
            triggered_at__lt=cutoff_time
        )
        
        if stale_alerts.exists():
            # Send reminder to admins
            admins = Admin.objects.select_related('user').all()
            
            for alert in stale_alerts:
                for admin in admins:
                    send_notification_async.delay(
                        admin.user.id,
                        'SOS',
                        '⚠️ SOS Non Résolue',
                        f'L\'alerte SOS de {alert.user.email} est toujours active depuis {alert.triggered_at}. Localisation: {alert.location.address}'
                    )
            
            logger.warning(f"Sent reminders for {stale_alerts.count()} stale SOS alerts")
            return stale_alerts.count()
        
        return 0
        
    except Exception as e:
        logger.error(f"Error checking SOS alerts: {e}")
        return 0


@shared_task
def send_ride_notifications(ride_id, event_type):
    """
    Send notifications for ride events
    
    Args:
        ride_id: ID of the ride
        event_type: Type of event (accepted, started, completed, cancelled)
    """
    try:
        from rides.models import Ride
        
        ride = Ride.objects.select_related('customer__user', 'driver__user').get(id=ride_id)
        
        if event_type == 'accepted':
            # Notify customer
            send_notification_async.delay(
                ride.customer.user.id,
                'RIDE_ACCEPTED',
                'Course acceptée',
                f'Votre course a été acceptée par {ride.driver.user.first_name}',
                ride_id=ride_id
            )
            
        elif event_type == 'started':
            # Notify customer
            send_notification_async.delay(
                ride.customer.user.id,
                'RIDE_STARTED',
                'Course démarrée',
                f'Votre course a démarré. Chauffeur: {ride.driver.user.first_name}',
                ride_id=ride_id
            )
            
        elif event_type == 'completed':
            # Notify both customer and driver
            send_notification_async.delay(
                ride.customer.user.id,
                'RIDE_COMPLETED',
                'Course terminée',
                f'Votre course est terminée. Montant: {ride.final_price} CDF',
                ride_id=ride_id
            )
            
        elif event_type == 'cancelled':
            # Notify both parties
            if ride.driver:
                send_notification_async.delay(
                    ride.driver.user.id,
                    'SYSTEM',
                    'Course annulée',
                    f'La course #{ride_id} a été annulée',
                    ride_id=ride_id
                )
        
        logger.info(f"Ride {ride_id} notifications sent for event: {event_type}")
        
    except Exception as e:
        logger.error(f"Error sending ride notifications: {e}")
