from django.conf import settings
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
import logging
import math
from decimal import Decimal
from django_q.tasks import async_task

logger = logging.getLogger(__name__)


def should_send_sms_for_notification(notification_type):
    sms_types = getattr(settings, 'SMS_NOTIFICATION_TYPES', [])
    return notification_type in sms_types


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two points using Haversine formula
    
    Args:
        lat1, lon1: First point coordinates
        lat2, lon2: Second point coordinates
    
    Returns:
        Distance in kilometers
    """
    R = 6371  # Earth radius in km
    
    dlat = math.radians(float(lat2) - float(lat1))
    dlon = math.radians(float(lon2) - float(lon1))
    
    a = math.sin(dlat/2)**2 + math.cos(math.radians(float(lat1))) * \
        math.cos(math.radians(float(lat2))) * math.sin(dlon/2)**2
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def get_nearest_drivers(pickup_latitude, pickup_longitude, max_drivers=5, max_distance_km=10):
    """
    Get nearest available drivers to a pickup location
    
    Args:
        pickup_latitude: Pickup location latitude
        pickup_longitude: Pickup location longitude
        max_drivers: Maximum number of drivers to return (default: 5)
        max_distance_km: Maximum distance in km to consider (default: 10km)
    
    Returns:
        List of (driver, distance) tuples sorted by distance
    """
    from users.models import Driver
    
    # Get all available drivers with location data
    available_drivers = Driver.objects.filter(
        is_available=True,
        user__is_active=True,
        current_latitude__isnull=False,
        current_longitude__isnull=False
    ).select_related('user')
    
    # Calculate distance for each driver
    drivers_with_distance = []
    for driver in available_drivers:
        distance = calculate_distance(
            pickup_latitude,
            pickup_longitude,
            driver.current_latitude,
            driver.current_longitude
        )
        
        # Only include drivers within max_distance_km
        if distance <= max_distance_km:
            drivers_with_distance.append((driver, distance))
    
    # Sort by distance and return top N
    drivers_with_distance.sort(key=lambda x: x[1])
    return drivers_with_distance[:max_drivers]


def notify_all_admins(notification_type, title, message, **kwargs):
    """
    Notify all platform admins of an event
    
    Args:
        notification_type: Type of notification
        title: Notification title
        message: Notification message
        **kwargs: Additional fields (ride_id, delivery_id, etc.)
    
    Note: Call this via async_task from async_handlers module
    """
    try:
        from users.models import User

        # Get all admin users
        admin_users = User.objects.filter(
            Q(role='ADMIN') | Q(is_staff=True) | Q(is_superuser=True)
        ).distinct()
        
        notifications_sent = 0
        for admin_user in admin_users:
            async_task(
                'notifications.tasks.send_notification_async',
                admin_user.id,
                notification_type,
                title,
                message,
                **kwargs
            )
            notifications_sent += 1
        
        logger.info(f"Notified {notifications_sent} admins: {notification_type} - {title}")
        return notifications_sent
        
    except Exception as e:
        logger.error(f"Error notifying admins: {e}")
        return 0


def send_notification_async(user_id, notification_type, title, message, **kwargs):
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
        #     async_task('notifications.tasks.send_push_notification', user.fcm_token, title, message)
        
        if should_send_sms_for_notification(notification_type) and user.phone:
            async_task('notifications.tasks.send_sms_notification', user.phone, f"{title}: {message}")
        
        return notification.id
        
    except Exception as exc:
        logger.error(f"Error sending notification: {exc}")
        return None


def trigger_sos_alert_async(sos_id):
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
        
        logger.warning(f"SOS ALERT triggered by {sos.user.email} at {sos.location.address}")
        
        # Notify all admins immediately
        notifications_created = 0
        for admin in admins:
            notification = Notification.objects.create(
                user=admin.user,
                type='SOS',
                title='ALERTE SOS URGENTE',
                message=f'Alerte SOS déclenchée par {sos.user.email} à {sos.location.address}. Description: {sos.description or "Non spécifiée"}',
            )
            notifications_created += 1
            
            # Push notifications - DISABLED FOR NOW
            # if hasattr(admin.user, 'fcm_token') and admin.user.fcm_token:
            #     async_task('notifications.tasks.send_push_notification', admin.user.fcm_token, 'ALERTE SOS', notification.message)
            
            if admin.user.phone:
                async_task('notifications.tasks.send_sms_notification', admin.user.phone, f"SOS: {sos.user.email} - {sos.location.address}")
        
        logger.info(f"SOS alert {sos_id}: {notifications_created} admins notified")
        
        return {
            'sos_id': sos_id,
            'admins_notified': notifications_created,
            'status': 'success'
        }
        
    except Exception as exc:
        logger.error(f"Error triggering SOS alert: {exc}")
        return None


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


def send_sms_notification(phone, message):
    """
    Send SMS notification
    
    Args:
        phone: Phone number in E.164 format
        message: SMS message body
    """
    try:
        from users.send_email_phone import send_sms

        sent = send_sms(phone, message)
        if sent:
            logger.info("SMS notification sent to %s", phone)
        else:
            logger.warning("SMS notification failed or skipped for %s", phone)
        return sent
    except Exception as e:
        logger.error(f"Error sending SMS notification: {e}")
        return False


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
        task_id = async_task('notifications.tasks.send_notification_async', user_id, notification_type, title, message)
        results.append(task_id)
    
    logger.info(f"Bulk notifications dispatched: {len(results)} tasks")
    return results


def cleanup_old_notifications():
    """
    Cleanup old read notifications (older than 30 days)
    Runs daily via cPanel cron job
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


def check_active_sos_alerts():
    """
    Check for SOS alerts that have been active too long
    Runs every 5 minutes via cPanel cron job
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
                    async_task('notifications.tasks.send_notification_async', 
                        admin.user.id,
                        'SOS',
                        'SOS Non Résolue',
                        f'L\'alerte SOS de {alert.user.email} est toujours active depuis {alert.triggered_at}. Localisation: {alert.location.address}'
                    )
            
            logger.warning(f"Sent reminders for {stale_alerts.count()} stale SOS alerts")
            return stale_alerts.count()
        
        return 0
        
    except Exception as e:
        logger.error(f"Error checking SOS alerts: {e}")
        return 0


def archive_important_data():
    """Archive important data - runs every 48 hours via cPanel cron"""
    try:
        from core.archive_exports import generate_archives

        generated = generate_archives()
        logger.info("Generated archive exports: %s", generated)
        return generated
    except Exception as e:
        logger.error("Error generating archive exports: %s", e, exc_info=True)
        return []


def send_ride_notifications(ride_id, event_type, radius_meters=500):
    """
    Send notifications for ride events
    
    Args:
        ride_id: ID of the ride
        event_type: Type of event (requested, accepted, started, completed, cancelled, driver_arrived, payment_confirmed)
    """
    try:
        from rides.models import Ride
        
        ride = Ride.objects.select_related('customer__user', 'driver__user').get(id=ride_id)
        
        if event_type == 'requested':
            # CAS 1: Notifier les 5 motards les plus proches du lieu de départ
            try:
                max_distance_km = max(float(radius_meters), 0) / 1000
            except (TypeError, ValueError):
                max_distance_km = 0.5

            nearest_drivers = get_nearest_drivers(
                pickup_latitude=float(ride.pickup_location.latitude),
                pickup_longitude=float(ride.pickup_location.longitude),
                max_drivers=5,
                max_distance_km=max_distance_km
            )
            
            if nearest_drivers:
                logger.info(f"Found {len(nearest_drivers)} nearby drivers for ride {ride_id}")
                
                for driver, distance in nearest_drivers:
                    distance_text = f"{distance:.1f}km" if distance < 1 else f"{int(distance)}km"
                    async_task('notifications.tasks.send_notification_async', 
                        driver.user.id,
                        'RIDE_REQUEST',
                        f'Nouvelle course à {distance_text}',
                        f'Départ: {ride.pickup_location.address}\n'
                        f'Destination: {ride.destination.address}\n'
                        f'Distance: {ride.distance}km\n'
                        f'Prix estimé: {ride.estimated_price} CDF',
                        ride_id=ride_id
                    )
                    logger.info(f"Notified driver {driver.user.phone} ({distance:.2f}km away)")
            else:
                logger.warning(f"No nearby drivers found for ride {ride_id}")
                # Fallback: notify any available drivers
                from users.models import Driver
                fallback_drivers = Driver.objects.filter(
                    is_available=True,
                    user__is_active=True
                )[:5]
                
                for driver in fallback_drivers:
                    async_task('notifications.tasks.send_notification_async', 
                        driver.user.id,
                        'RIDE_REQUEST',
                        'Nouvelle demande de course',
                        f'Départ: {ride.pickup_location.address}\n'
                        f'Destination: {ride.destination.address}\n'
                        f'Distance: {ride.distance}km\n'
                        f'Prix estimé: {ride.estimated_price} CDF',
                        ride_id=ride_id
                    )
            
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'RIDE_REQUEST',
                'Nouvelle demande de course',
                f'Course #{ride_id} demandée par {ride.customer.user.phone}. '
                f'Trajet: {ride.pickup_location.address} → {ride.destination.address}',
                ride_id=ride_id
            )
            
        elif event_type == 'accepted':
            # CAS 2: Notifier le client qu'un chauffeur a accepté
            driver_name = ride.driver.user.get_full_name() or ride.driver.user.phone
            async_task('notifications.tasks.send_notification_async', 
                ride.customer.user.id,
                'RIDE_ACCEPTED',
                'Course acceptée',
                f'Votre course a été acceptée!\n'
                f'Chauffeur: {driver_name}\n'
                f'Téléphone: {ride.driver.user.phone}\n'
                f'Note: {ride.driver.rating}/5',
                ride_id=ride_id
            )
            
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'RIDE_ACCEPTED',
                'Course acceptée',
                f'Course #{ride_id} acceptée par {ride.driver.user.phone}',
                ride_id=ride_id
            )
            
        elif event_type == 'driver_arrived':
            # CAS 3: Notifier le client que le chauffeur est arrivé au point de départ
            driver_name = ride.driver.user.get_full_name() or ride.driver.user.phone
            async_task('notifications.tasks.send_notification_async', 
                ride.customer.user.id,
                'DRIVER_ARRIVED',
                'Chauffeur arrivé',
                f'{driver_name} est arrivé au point de rendez-vous!\n'
                f'Téléphone: {ride.driver.user.phone}\n'
                f'Préparez-vous à monter.',
                ride_id=ride_id
            )
            
            logger.info(f"Driver arrived notification sent for ride {ride_id}")
            
        elif event_type == 'started':
            # Notify customer
            async_task('notifications.tasks.send_notification_async', 
                ride.customer.user.id,
                'RIDE_STARTED',
                'Course démarrée',
                f'Votre course a démarré.\n'
                f'Destination: {ride.destination.address}\n'
                f'Bonne route!',
                ride_id=ride_id
            )
            
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'RIDE_STARTED',
                'Course en cours',
                f'Course #{ride_id} démarrée. '
                f'Trajet: {ride.pickup_location.address} → {ride.destination.address}',
                ride_id=ride_id
            )
            
        elif event_type == 'completed':
            # Notify customer
            async_task('notifications.tasks.send_notification_async', 
                ride.customer.user.id,
                'RIDE_COMPLETED',
                'Course terminée',
                f'Votre course est terminée.\n'
                f'Montant: {ride.final_price} CDF\n'
                f'Merci d\'avoir utilisé WEWA!',
                ride_id=ride_id
            )
            
            # Notify driver
            if ride.driver:
                async_task('notifications.tasks.send_notification_async', 
                    ride.driver.user.id,
                    'RIDE_COMPLETED',
                    'Course terminée',
                    f'Course #{ride_id} terminée.\n'
                    f'Montant: {ride.final_price} CDF',
                    ride_id=ride_id
                )
            
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'RIDE_COMPLETED',
                'Course terminée',
                f'Course #{ride_id} terminée. Montant: {ride.final_price} CDF',
                ride_id=ride_id
            )
            
        elif event_type == 'payment_confirmed':
            # CAS 4: Notifier le chauffeur que le paiement a été confirmé
            if ride.driver:
                customer_name = ride.customer.user.get_full_name() or ride.customer.user.phone
                async_task('notifications.tasks.send_notification_async', 
                    ride.driver.user.id,
                    'PAYMENT_CONFIRMED',
                    'Paiement confirmé',
                    f'Le paiement pour la course #{ride_id} a été confirmé!\n'
                    f'Client: {customer_name}\n'
                    f'Montant: {ride.final_price} CDF\n'
                    f'Votre part sera créditée sous peu.',
                    ride_id=ride_id
                )
                logger.info(f"Payment confirmed notification sent to driver for ride {ride_id}")
            
        elif event_type == 'cancelled':
            # Notify both parties
            if ride.driver:
                async_task('notifications.tasks.send_notification_async', 
                    ride.driver.user.id,
                    'RIDE_CANCELLED',
                    'Course annulée',
                    f'La course #{ride_id} a été annulée',
                    ride_id=ride_id
                )
            
            async_task('notifications.tasks.send_notification_async', 
                ride.customer.user.id,
                'RIDE_CANCELLED',
                'Course annulée',
                f'Votre course #{ride_id} a été annulée',
                ride_id=ride_id
            )
            
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'RIDE_CANCELLED',
                'Course annulée',
                f'Course #{ride_id} annulée. Client: {ride.customer.user.phone}',
                ride_id=ride_id
            )
        
        logger.info(f"Ride {ride_id} notifications sent for event: {event_type}")
        
    except Exception as e:
        logger.error(f"Error sending ride notifications for ride {ride_id}, event {event_type}: {e}", exc_info=True)


def send_delivery_notifications(delivery_id, event_type):
    """
    Send notifications for delivery events
    
    Args:
        delivery_id: ID of the delivery
        event_type: Type of event (requested, accepted, picked_up, delivered, cancelled)
    """
    try:
        from rides.models import Delivery
        
        delivery = Delivery.objects.select_related('customer__user', 'driver__user').get(id=delivery_id)
        
        if event_type == 'requested':
            # Notify available drivers
            from users.models import Driver
            available_drivers = Driver.objects.filter(is_available=True, user__is_active=True)
            
            for driver in available_drivers[:10]:
                async_task('notifications.tasks.send_notification_async', 
                    driver.user.id,
                    'DELIVERY_REQUEST',
                    'Nouvelle demande de livraison',
                    f'Nouvelle livraison de {delivery.pickup_point.address} vers {delivery.delivery_point.address}',
                    delivery_id=delivery_id
                )
                
        elif event_type == 'accepted':
            # Notify customer
            async_task('notifications.tasks.send_notification_async', 
                delivery.customer.user.id,
                'DELIVERY_ACCEPTED',
                'Livraison acceptée',
                f'Votre livraison a été acceptée par {delivery.driver.user.email}',
                delivery_id=delivery_id
            )            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'DELIVERY_ACCEPTED',
                'Livraison acceptée',
                f'Livraison #{delivery_id} acceptée par {delivery.driver.user.email}',
                delivery_id=delivery_id
            )            
        elif event_type == 'picked_up':
            # Notify customer
            async_task('notifications.tasks.send_notification_async', 
                delivery.customer.user.id,
                'DELIVERY_PICKED_UP',
                'Colis récupéré',
                f'Votre colis a été récupéré par {delivery.driver.user.email}',
                delivery_id=delivery_id
            )
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'DELIVERY_PICKED_UP',
                'Colis récupéré',
                f'Livrais on #{delivery_id} - Colis récupéré',
                delivery_id=delivery_id
            )
            
        elif event_type == 'delivered':
            # Notify customer
            async_task('notifications.tasks.send_notification_async', 
                delivery.customer.user.id,
                'DELIVERY_DELIVERED',
                'Colis livré',
                f'Votre colis a été livré avec succès. Coût: {delivery.cost} CDF',
                delivery_id=delivery_id
            )
            # Notify admins
            async_task('notifications.tasks.notify_all_admins', 
                'DELIVERY_DELIVERED',
                'Livraison terminée',
                f'Livraison #{delivery_id} terminée avec succès. Coût: {delivery.cost} CDF',
                delivery_id=delivery_id
            )
            
        logger.info(f"Delivery {delivery_id} notifications sent for event: {event_type}")
        
    except Exception as e:
        logger.error(f"Error sending delivery notifications: {e}")


def notify_driver_assignment(driver_id, motorcycle_id, action='assigned'):
    """
    Notify driver about motorcycle assignment or unassignment
    
    Args:
        driver_id: ID of the driver
        motorcycle_id: ID of the motorcycle
        action: 'assigned' or 'unassigned'
    """
    try:
        from users.models import Driver
        from motorcycles.models import Motorcycle
        
        driver = Driver.objects.select_related('user').get(id=driver_id)
        motorcycle = Motorcycle.objects.get(id=motorcycle_id)
        
        if action == 'assigned':
            async_task('notifications.tasks.send_notification_async', 
                driver.user.id,
                'MOTORCYCLE_ASSIGNED',
                'Moto assignée',
                f'La moto {motorcycle.brand} ({motorcycle.plate_number}) vous a été assignée',
            )
        else:
            async_task('notifications.tasks.send_notification_async', 
                driver.user.id,
                'MOTORCYCLE_UNASSIGNED',
                'Moto désassignée',
                f'La moto {motorcycle.plate_number} ne vous est plus assignée',
            )
            
        logger.info(f"Driver {driver_id} notified of motorcycle {action}")
        
    except Exception as e:
        logger.error(f"Error notifying driver assignment: {e}")


def notify_maintenance_scheduled(maintenance_id):
    """
    Notify driver about scheduled maintenance
    
    Args:
        maintenance_id: ID of the maintenance
    """
    try:
        from motorcycles.models import Maintenance
        
        maintenance = Maintenance.objects.select_related(
            'motorcycle__assigned_driver__user'
        ).get(id=maintenance_id)
        
        if maintenance.motorcycle.assigned_driver:
            driver = maintenance.motorcycle.assigned_driver
            async_task('notifications.tasks.send_notification_async', 
                driver.user.id,
                'MAINTENANCE_SCHEDULED',
                'Maintenance planifiée',
                f'Maintenance {maintenance.get_type_display()} planifiée pour votre moto {maintenance.motorcycle.plate_number} le {maintenance.scheduled_date.strftime("%d/%m/%Y à %H:%M")}',
            )
            
        logger.info(f"Maintenance {maintenance_id} notification sent")
        
    except Exception as e:
        logger.error(f"Error notifying maintenance: {e}")


def notify_maintenance_completed(maintenance_id):
    """
    Notify driver about completed maintenance
    
    Args:
        maintenance_id: ID of the maintenance
    """
    try:
        from motorcycles.models import Maintenance
        
        maintenance = Maintenance.objects.select_related(
            'motorcycle__assigned_driver__user'
        ).get(id=maintenance_id)
        
        if maintenance.motorcycle.assigned_driver:
            driver = maintenance.motorcycle.assigned_driver
            cost_info = f"Coût: {maintenance.cost} CDF" if maintenance.cost else ""
            async_task('notifications.tasks.send_notification_async', 
                driver.user.id,
                'MAINTENANCE_COMPLETED',
                'Maintenance terminée',
                f'La maintenance de votre moto {maintenance.motorcycle.plate_number} est terminée. {cost_info}',
            )
            
        logger.info(f"Maintenance {maintenance_id} completion notification sent")
        
    except Exception as e:
        logger.error(f"Error notifying maintenance completion: {e}")


def notify_payment_received(payment_id):
    """
    Notify users about payment received
    
    Args:
        payment_id: ID of the payment
    """
    try:
        from payments.models import Payment
        
        payment = Payment.objects.select_related(
            'ride__customer__user', 'ride__driver__user',
            'delivery__customer__user', 'delivery__driver__user'
        ).get(id=payment_id)
        
        ride = payment.ride
        delivery = payment.delivery
        ride_id = ride.id if ride else None
        delivery_id = delivery.id if delivery else None
        ref = f"#{ride_id}" if ride else f"#{delivery_id}" if delivery else f"#{payment_id}"
        
        # Notify customer
        customer = (ride.customer if ride else delivery.customer) if (ride or delivery) else None
        if customer and customer.user:
            async_task('notifications.tasks.send_notification_async', 
                customer.user.id,
                'PAYMENT_RECEIVED',
                'Paiement confirmé',
                f'Votre paiement de {payment.amount} CDF a été confirmé',
                ride_id=ride_id,
                delivery_id=delivery_id,
            )
        
        # Notify driver
        driver = ride.driver if ride else delivery.driver if delivery else None
        if driver and driver.user:
            async_task('notifications.tasks.send_notification_async', 
                driver.user.id,
                'PAYMENT_RECEIVED',
                'Paiement reçu',
                f'Paiement de {payment.amount} CDF reçu pour {ref}',
                ride_id=ride_id,
                delivery_id=delivery_id,
            )
        
        # Notify admins about payment
        async_task('notifications.tasks.notify_all_admins', 
            'PAYMENT_RECEIVED',
            'Paiement reçu',
            f'Paiement de {payment.amount} CDF confirmé pour {ref}. Méthode: {payment.get_method_display()}',
            ride_id=ride_id,
            delivery_id=delivery_id,
        )
            
        logger.info(f"Payment {payment_id} notifications sent")
        
    except Exception as e:
        logger.error(f"Error notifying payment: {e}")


def notify_user_registration(user_id, user_role):
    """
    Notify admins about new user registration
    
    Args:
        user_id: ID of the new user
        user_role: Role of the user (CUSTOMER, DRIVER, OWNER)
    """
    try:
        from users.models import User
        
        user = User.objects.get(id=user_id)
        
        role_icons = {
            'CUSTOMER': 'Client',
            'DRIVER': 'Driver',
            'OWNER': 'Owner',
            'ADMIN': 'Admin'
        }
        
        role_titles = {
            'CUSTOMER': 'Nouveau client',
            'DRIVER': 'Nouveau chauffeur',
            'OWNER': 'Nouveau propriétaire',
            'ADMIN': 'Nouvel administrateur'
        }
        
        icon = role_icons.get(user_role, 'Utilisateur')
        title = role_titles.get(user_role, 'Nouvel utilisateur')
        
        # Notify all admins
        async_task('notifications.tasks.notify_all_admins', 
            f'USER_REGISTERED',
            f'{icon} {title}',
            f'Nouvel utilisateur inscrit: {user.email} (Téléphone: {user.phone})',
        )
        
        logger.info(f"Admin notifications sent for new user {user_id}")
        
    except Exception as e:
        logger.error(f"Error notifying user registration: {e}")


def notify_motorcycle_action(motorcycle_id, action, user_email=None):
    """
    Notify admins about motorcycle CRUD operations
    
    Args:
        motorcycle_id: ID of the motorcycle
        action: Action performed (created, updated, deleted, assigned, unassigned)
        user_email: Email of user who performed action
    """
    try:
        from motorcycles.models import Motorcycle
        
        action_details = {
            'created': ('Nouvelle moto', 'MOTORCYCLE_CREATED'),
            'updated': ('Moto mise à jour', 'MOTORCYCLE_UPDATED'),
            'deleted': ('Moto supprimée', 'MOTORCYCLE_DELETED'),
            'assigned': ('Moto assignée', 'MOTORCYCLE_ASSIGNED'),
            'unassigned': ('Moto désassignée', 'MOTORCYCLE_UNASSIGNED'),
        }
        
        title, notif_type = action_details.get(action, ('Moto modifiée', 'SYSTEM'))
        
        try:
            motorcycle = Motorcycle.objects.get(id=motorcycle_id)
            message = f'{title}: {motorcycle.brand} ({motorcycle.plate_number})'
            if user_email:
                message += f' par {user_email}'
        except Motorcycle.DoesNotExist:
            message = f'{title}: Moto #{motorcycle_id}'
            if user_email:
                message += f' par {user_email}'
        
        # Notify all admins
        async_task('notifications.tasks.notify_all_admins', 
            notif_type,
            title,
            message
        )
        
        logger.info(f"Admin notifications sent for motorcycle {action}")
        
    except Exception as e:
        logger.error(f"Error notifying motorcycle action: {e}")


def notify_revenue_created(revenue_id):
    """
    Notify admins about new revenue generated
    
    Args:
        revenue_id: ID of the revenue
    """
    try:
        from payments.models import Revenue
        
        revenue = Revenue.objects.select_related('driver', 'owner', 'payment').get(id=revenue_id)
        
        message_parts = [
            f'Revenu généré: {revenue.total_amount} CDF',
            f'Driver: {revenue.driver_amount} CDF' if revenue.driver else '',
            f'Owner: {revenue.owner_amount} CDF' if revenue.owner else '',
            f'Plateforme: {revenue.platform_amount} CDF'
        ]
        message = ' | '.join([p for p in message_parts if p])
        
        # Notify all admins
        async_task('notifications.tasks.notify_all_admins', 
            'REVENUE_CREATED',
            'Nouveau revenu',
            message,
            ride_id=revenue.ride.id if revenue.ride else None,
            delivery_id=revenue.delivery.id if revenue.delivery else None
        )
        
        logger.info(f"Admin notifications sent for revenue {revenue_id}")
        
    except Exception as e:
        logger.error(f"Error notifying revenue creation: {e}")
