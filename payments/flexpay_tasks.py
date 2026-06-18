"""
FlexPaie Payment Tasks and Signals
Handles asynchronous operations and automatic payment processing for FlexPaie
"""

from celery import shared_task
from django.utils import timezone
import logging

from .models import Payment
from .flexpay_gateway import get_flexpay_gateway

logger = logging.getLogger(__name__)


@shared_task
def verify_pending_flexpay_payments():
    """
    Verify the status of all pending FlexPaie payments
    This task should run periodically (e.g., every 5-10 minutes)
    """
    # Get all pending FlexPaie payments
    pending_payments = Payment.objects.filter(
        payment_gateway='flexpay',
        status='PENDING',
        flexpay_order_id__isnull=False
    )
    
    logger.info(f"Checking status of {pending_payments.count()} pending FlexPaie payments")
    
    gateway = get_flexpay_gateway()
    
    for payment in pending_payments:
        try:
            success, flexpay_status, response_data = gateway.verify_transaction(
                payment.flexpay_order_id
            )
            
            if success:
                payment.last_flexpay_check = timezone.now()
                payment.flexpay_status = flexpay_status
                payment.flexpay_response = response_data
                
                # Update payment status based on FlexPaie status
                if flexpay_status == 'completed':
                    payment.status = 'COMPLETED'
                    payment.payment_date = timezone.now()
                    logger.info(f"Payment {payment.id} automatically marked as completed")

                elif flexpay_status in ['failed', 'cancelled']:
                    payment.status = 'FAILED'
                    logger.warning(f"Payment {payment.id} failed: {flexpay_status}")
                
                payment.save()

                if flexpay_status == 'completed':
                    from notifications.tasks import notify_payment_received
                    notify_payment_received(payment.id)
            else:
                logger.error(f"Failed to verify payment {payment.id} with FlexPaie")
        
        except Exception as e:
            logger.error(f"Error verifying payment {payment.id}: {str(e)}")
            continue


@shared_task
def refund_payment_task(payment_id, amount=None, reason=None):
    """
    Process a payment refund asynchronously
    
    Args:
        payment_id: ID of payment to refund
        amount: Refund amount (None for full refund)
        reason: Reason for refund
    """
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        logger.error(f"Payment {payment_id} not found for refund")
        return
    
    if not payment.flexpay_order_id:
        logger.error(f"Payment {payment_id} has no FlexPaie order to refund")
        return
    
    gateway = get_flexpay_gateway()
    success, refund_id, response_data = gateway.refund_transaction(
        order_number=payment.flexpay_order_id,
        amount=amount,
        reason=reason or "Refund initiated by platform"
    )
    
    if success:
        payment.status = 'REFUNDED'
        payment.flexpay_response = response_data
        payment.save()
        logger.info(f"Payment {payment_id} refunded successfully: {refund_id}")
    else:
        logger.error(f"Failed to refund payment {payment_id}: {response_data}")


@shared_task
def cleanup_expired_flexpay_payments():
    """
    Mark FlexPaie payments as failed if they haven't been verified in 24+ hours
    This prevents stuck pending payments
    """
    from datetime import timedelta
    
    threshold_time = timezone.now() - timedelta(hours=24)
    
    expired_payments = Payment.objects.filter(
        payment_gateway='flexpay',
        status='PENDING',
        flexpay_order_id__isnull=False,
        created_at__lt=threshold_time,
        last_flexpay_check__isnull=True
    )
    
    count = expired_payments.count()
    
    if count > 0:
        expired_payments.update(
            status='FAILED'
        )
        logger.warning(f"Marked {count} expired FlexPaie payments as failed")


