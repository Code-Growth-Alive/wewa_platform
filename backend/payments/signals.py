from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging

from .models import Payment, Revenue, PricingConfig

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Payment)
def create_revenue_on_payment(sender, instance, created, **kwargs):
    """Create revenue when payment is completed"""
    
    if instance.status != 'COMPLETED':
        logger.debug(f"Payment {instance.id} status is {instance.status}, skipping")
        return
    
    # Check if revenue already exists
    try:
        if hasattr(instance, 'revenue') and instance.revenue:
            logger.debug(f"Payment {instance.id} already has revenue, skipping")
            return
    except Revenue.DoesNotExist:
        pass  # Revenue doesn't exist, continue
    
    try:
        # Get configuration
        config = PricingConfig.objects.filter(is_active=True).first()
        if not config:
            logger.error(f"No active PricingConfig found for payment {instance.id}")
            return
        
        driver_percentage = config.driver_revenue_percentage
        owner_percentage = config.owner_revenue_percentage
        platform_percentage = config.platform_revenue_percentage
        
        # Calculate amounts
        total_amount = instance.amount
        driver_amount = (total_amount * driver_percentage / 100).quantize(Decimal('0.01'))
        owner_amount = (total_amount * owner_percentage / 100).quantize(Decimal('0.01'))
        platform_amount = (total_amount * platform_percentage / 100).quantize(Decimal('0.01'))
        
        # Get driver and owner with validation
        driver = None
        owner = None
        ride = None
        delivery = None
        
        if instance.ride:
            ride = instance.ride
            if not hasattr(ride, 'driver') or not ride.driver:
                logger.error(f"Ride {ride.id} has no driver associated")
                return
            driver = ride.driver
            
            # Check for owner
            if hasattr(driver, 'owner'):
                owner = driver.owner
                
        elif instance.delivery:
            delivery = instance.delivery
            if not hasattr(delivery, 'driver') or not delivery.driver:
                logger.error(f"Delivery {delivery.id} has no driver associated")
                return
            driver = delivery.driver
            
            if hasattr(driver, 'owner'):
                owner = driver.owner
        else:
            logger.error(f"Payment {instance.id} has no ride or delivery associated")
            return
        
        # Create revenue
        revenue = Revenue.objects.create(
            payment=instance,
            driver=driver,
            owner=owner,
            driver_amount=driver_amount,
            owner_amount=owner_amount,
            platform_amount=platform_amount,
            total_amount=total_amount,
            driver_percentage=driver_percentage,
            owner_percentage=owner_percentage,
            platform_percentage=platform_percentage,
            amount=total_amount,
            period=timezone.now().date(),
            type='RIDE' if ride else 'DELIVERY',
            ride=ride,
            delivery=delivery
        )
        
        logger.info(
            f"✅ Revenue {revenue.id} created for payment {instance.id}: "
            f"Driver={driver_amount}FC ({driver_percentage}%), "
            f"Owner={owner_amount}FC ({owner_percentage}%), "
            f"Platform={platform_amount}FC ({platform_percentage}%)"
        )
        
        # Notify admins about revenue creation
        from notifications.tasks import notify_revenue_created
        notify_revenue_created.delay(revenue.id)
        
    except Exception as e:
        logger.error(f"❌ Error creating revenue for payment {instance.id}: {str(e)}", exc_info=True)
        # Consider sending alert to admins

@receiver(post_save, sender=Payment)
def log_payment_status_change(sender, instance, created, **kwargs):
    """Log payment status changes for debugging"""
    if created:
        logger.info(f"New payment created: ID={instance.id}, Amount={instance.amount}, Status={instance.status}")
    else:
        logger.info(f"Payment updated: ID={instance.id}, Status={instance.status}")
