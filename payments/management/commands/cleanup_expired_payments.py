"""
Management command to cleanup expired FlexPay payments
Usage: python manage.py cleanup_expired_payments
Recommended cron: 0 2 * * * (daily at 2 AM)
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Mark expired FlexPay payments as failed'

    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Verbose output for debugging'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be cleaned up without making changes'
        )

    def handle(self, *args, **options):
        from payments.flexpay_tasks import cleanup_expired_flespay_payments
        from payments.models import Payment
        from datetime import timedelta
        
        verbose = options.get('verbose', False)
        dry_run = options.get('dry_run', False)
        
        self.stdout.write(
            self.style.WARNING('🧹 Starting cleanup of expired FlexPay payments...')
        )
        self.stdout.write(f'Timestamp: {timezone.now()}')
        
        if dry_run:
            self.stdout.write(self.style.WARNING('⚠️  DRY RUN MODE - No changes will be made'))
            
            threshold_time = timezone.now() - timedelta(hours=24)
            expired_count = Payment.objects.filter(
                payment_gateway='flespay',
                status='PENDING',
                flespay_order_id__isnull=False,
                created_at__lt=threshold_time,
                last_flexpay_check__isnull=True
            ).count()
            
            self.stdout.write(f'Would clean up: {expired_count} payment(s)')
            return
        
        try:
            cleanup_expired_flespay_payments()
            
            self.stdout.write(
                self.style.SUCCESS('✅ Cleanup completed successfully')
            )
            
            if verbose:
                logger.info("Expired payments cleanup completed")
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error during cleanup: {str(e)}')
            )
            logger.error(f"Cleanup error: {str(e)}", exc_info=True)
            
            raise
