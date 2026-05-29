"""
Management command to verify pending FlexPay payments
Usage: python manage.py verify_flexpay_payments
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Verify pending FlexPay payments and update their status'

    def add_arguments(self, parser):
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Verbose output for debugging'
        )

    def handle(self, *args, **options):
        from payments.flexpay_tasks import verify_pending_flexpay_payments
        
        verbose = options.get('verbose', False)
        
        self.stdout.write(
            self.style.WARNING('🔄 Starting FlexPay payment verification...')
        )
        self.stdout.write(f'Timestamp: {timezone.now()}')
        
        try:
            result = verify_pending_flexpay_payments()
            
            self.stdout.write(
                self.style.SUCCESS('✅ FlexPay verification completed successfully')
            )
            
            if verbose:
                self.stdout.write(f'Result: {result}')
                logger.info(f"FlexPay verification completed: {result}")
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Error during FlexPay verification: {str(e)}')
            )
            logger.error(f"FlexPay verification error: {str(e)}", exc_info=True)
            
            raise
