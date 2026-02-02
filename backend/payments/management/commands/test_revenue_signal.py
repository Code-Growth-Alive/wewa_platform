"""
Management command to test revenue creation from payment signals.
Usage: python manage.py test_revenue_signal
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q
from payments.models import Payment, Revenue
from decimal import Decimal


class Command(BaseCommand):
    help = 'Test revenue creation signal and fix missing revenues'

    def add_arguments(self, parser):
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Automatically fix payments without revenues by re-saving them',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO("="*70))
        self.stdout.write(self.style.HTTP_INFO("REVENUE-PAYMENT CONNECTION TEST"))
        self.stdout.write(self.style.HTTP_INFO("="*70))
        
        # Statistics
        total_payments = Payment.objects.count()
        total_revenues = Revenue.objects.count()
        completed_payments = Payment.objects.filter(status='COMPLETED').count()
        
        self.stdout.write(f"\n📊 Statistics:")
        self.stdout.write(f"  • Total Payments: {total_payments}")
        self.stdout.write(f"  • Total Revenues: {total_revenues}")
        self.stdout.write(f"  • Completed Payments: {completed_payments}")
        
        # Find completed payments without revenue
        completed_without_revenue = Payment.objects.filter(
            status='COMPLETED'
        ).exclude(
            revenue__isnull=False
        )
        
        count_without_revenue = completed_without_revenue.count()
        
        self.stdout.write(f"  • Completed Payments WITHOUT Revenue: {count_without_revenue}")
        
        if count_without_revenue > 0:
            self.stdout.write(self.style.WARNING(f"\n⚠️  Found {count_without_revenue} completed payments without revenue!"))
            
            # Show details
            self.stdout.write("\nDetails of payments without revenue:")
            for payment in completed_without_revenue[:10]:  # Show first 10
                self.stdout.write(f"\n  Payment ID: {payment.id}")
                self.stdout.write(f"    • Amount: {payment.amount} FC")
                self.stdout.write(f"    • Status: {payment.status}")
                self.stdout.write(f"    • Date: {payment.payment_date}")
                self.stdout.write(f"    • Ride: {payment.ride.id if payment.ride else 'None'}")
                self.stdout.write(f"    • Delivery: {payment.delivery.id if payment.delivery else 'None'}")
                
                if payment.ride and hasattr(payment.ride, 'driver'):
                    self.stdout.write(f"    • Driver: {payment.ride.driver}")
                elif payment.delivery and hasattr(payment.delivery, 'driver'):
                    self.stdout.write(f"    • Driver: {payment.delivery.driver}")
                else:
                    self.stdout.write(self.style.ERROR("    • Driver: NOT FOUND (This is the problem!)"))
            
            if count_without_revenue > 10:
                self.stdout.write(f"\n  ... and {count_without_revenue - 10} more")
            
            # Option to fix
            if options['fix']:
                self.stdout.write(self.style.WARNING("\n🔧 Fixing payments by triggering signals..."))
                fixed_count = 0
                error_count = 0
                
                for payment in completed_without_revenue:
                    try:
                        # Re-save the payment to trigger the signal
                        payment.save()
                        
                        # Check if revenue was created
                        try:
                            revenue = payment.revenue
                            self.stdout.write(self.style.SUCCESS(f"  ✅ Fixed Payment {payment.id} -> Revenue {revenue.id}"))
                            fixed_count += 1
                        except Revenue.DoesNotExist:
                            self.stdout.write(self.style.ERROR(f"  ❌ Payment {payment.id} still has no revenue"))
                            error_count += 1
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f"  ❌ Error fixing Payment {payment.id}: {str(e)}"))
                        error_count += 1
                
                self.stdout.write(f"\n📈 Fix Results:")
                self.stdout.write(self.style.SUCCESS(f"  • Fixed: {fixed_count}"))
                if error_count > 0:
                    self.stdout.write(self.style.ERROR(f"  • Errors: {error_count}"))
            else:
                self.stdout.write(self.style.WARNING("\n💡 Run with --fix flag to automatically fix these payments"))
                self.stdout.write("   Example: python manage.py test_revenue_signal --fix")
        else:
            self.stdout.write(self.style.SUCCESS("\n✅ All completed payments have revenues!"))
        
        # Test with a pending payment
        self.stdout.write("\n" + "="*70)
        self.stdout.write("🧪 Testing signal with a pending payment...")
        self.stdout.write("="*70)
        
        pending_payment = Payment.objects.filter(status='PENDING').first()
        
        if pending_payment:
            self.stdout.write(f"\nFound pending payment: ID={pending_payment.id}, Amount={pending_payment.amount}")
            
            # Complete it to trigger signal
            self.stdout.write("Completing payment to trigger signal...")
            pending_payment.status = 'COMPLETED'
            pending_payment.payment_date = timezone.now()
            pending_payment.save()
            
            # Check if revenue was created
            try:
                revenue = pending_payment.revenue
                self.stdout.write(self.style.SUCCESS(f"\n✅ SUCCESS! Revenue created:"))
                self.stdout.write(f"  • Revenue ID: {revenue.id}")
                self.stdout.write(f"  • Driver Amount: {revenue.driver_amount} FC ({revenue.driver_percentage}%)")
                self.stdout.write(f"  • Owner Amount: {revenue.owner_amount} FC ({revenue.owner_percentage}%)")
                self.stdout.write(f"  • Platform Amount: {revenue.platform_amount} FC ({revenue.platform_percentage}%)")
                self.stdout.write(f"  • Total: {revenue.driver_amount + revenue.owner_amount + revenue.platform_amount} FC")
            except Revenue.DoesNotExist:
                self.stdout.write(self.style.ERROR("\n❌ FAILED! Revenue was NOT created"))
                self.stdout.write("Check logs for errors")
        else:
            self.stdout.write(self.style.WARNING("No pending payments available for testing"))
        
        self.stdout.write("\n" + "="*70)
        self.stdout.write(self.style.HTTP_INFO("TEST COMPLETED"))
        self.stdout.write("="*70 + "\n")
