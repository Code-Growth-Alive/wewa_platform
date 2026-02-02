"""
Signals for automatic revenue creation when payments are completed.
"""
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
    """
    Créer automatiquement un revenu quand un paiement est complété.
    Signal déclenché après la sauvegarde d'un Payment.
    """
    
    # Only process COMPLETED payments
    if instance.status != 'COMPLETED':
        logger.debug(f"Payment {instance.id} status is {instance.status}, skipping revenue creation")
        return
    
    # Check if revenue already exists to avoid duplicates
    if hasattr(instance, 'revenue') and instance.revenue:
        logger.debug(f"Payment {instance.id} already has revenue, skipping")
        return
    
    try:
        # Check again with query to be sure
        existing_revenue = Revenue.objects.filter(payment=instance).first()
        if existing_revenue:
            logger.debug(f"Payment {instance.id} already has revenue (ID: {existing_revenue.id}), skipping")
            return
    except Exception as e:
        logger.warning(f"Error checking existing revenue for payment {instance.id}: {e}")
    
    logger.info(f"Creating revenue for payment {instance.id} (Amount: {instance.amount})")
    
    try:
        # Get percentages from active PricingConfig
        config = PricingConfig.objects.filter(is_active=True).first()
        if config:
            driver_percentage = config.driver_revenue_percentage
            owner_percentage = config.owner_revenue_percentage
            platform_percentage = config.platform_revenue_percentage
            logger.debug(f"Using percentages from config '{config.name}': Driver={driver_percentage}%, Owner={owner_percentage}%, Platform={platform_percentage}%")
        else:
            # Fallback to default percentages if no active config
            driver_percentage = Decimal('75.00')
            owner_percentage = Decimal('15.00')
            platform_percentage = Decimal('10.00')
            logger.warning(f"No active PricingConfig found, using default percentages")
        
        # Calculate amounts based on total payment
        total_amount = instance.amount
        driver_amount = (total_amount * driver_percentage / 100).quantize(Decimal('0.01'))
        owner_amount = (total_amount * owner_percentage / 100).quantize(Decimal('0.01'))
        platform_amount = (total_amount * platform_percentage / 100).quantize(Decimal('0.01'))
        
        # Get driver and owner from ride or delivery
        driver = None
        owner = None
        ride = None
        delivery = None
        revenue_type = 'RIDE'
        
        if instance.ride:
            ride = instance.ride
            driver = instance.ride.driver
            revenue_type = 'RIDE'
            logger.debug(f"Found driver from ride: {driver}")
            
            # Check if driver has an owner
            if hasattr(driver, 'owner') and driver.owner:
                owner = driver.owner
                logger.debug(f"Found owner: {owner}")
        elif instance.delivery:
            delivery = instance.delivery
            driver = instance.delivery.driver
            revenue_type = 'DELIVERY'
            logger.debug(f"Found driver from delivery: {driver}")
            
            if hasattr(driver, 'owner') and driver.owner:
                owner = driver.owner
                logger.debug(f"Found owner: {owner}")
        
        # Only create revenue if we have a driver
        if not driver:
            logger.warning(f"Cannot create revenue for payment {instance.id}: No driver found")
            return
        
        # Create the revenue record
        revenue = Revenue.objects.create(
            payment=instance,
            driver=driver,
            owner=owner,
            driver_amount=driver_amount,
            owner_amount=owner_amount,
            platform_amount=platform_amount,
            driver_percentage=driver_percentage,
            owner_percentage=owner_percentage,
            platform_percentage=platform_percentage,
            amount=driver_amount,  # Legacy field - store driver amount
            period=timezone.now().date(),
            type=revenue_type,
            ride=ride,
            delivery=delivery
        )
        
        logger.info(
            f"✅ Revenue {revenue.id} created for payment {instance.id}: "
            f"Driver={driver_amount}FC ({driver_percentage}%), "
            f"Owner={owner_amount}FC ({owner_percentage}%), "
            f"Platform={platform_amount}FC ({platform_percentage}%)"
        )
        
    except Exception as e:
        logger.error(f"❌ Error creating revenue for payment {instance.id}: {str(e)}", exc_info=True)
        # Don't raise - log the error but don't break payment processing


@receiver(post_save, sender=Payment)
def log_payment_status_change(sender, instance, created, **kwargs):
    """Log payment status changes for debugging"""
    if created:
        logger.info(f"New payment created: ID={instance.id}, Amount={instance.amount}, Status={instance.status}")
    else:
        logger.info(f"Payment updated: ID={instance.id}, Status={instance.status}")
