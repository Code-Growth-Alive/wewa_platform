#!/usr/bin/env python3
"""
Test script to verify revenue percentage configuration
"""
import os
import sys
import django

# Setup Django environment
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from decimal import Decimal
from payments.models import PricingConfig, Payment, Revenue
from django.utils import timezone


def test_pricing_config_percentages():
    """Test that pricing config has revenue percentages"""
    print("\n" + "="*60)
    print("TEST 1: Pricing Config Revenue Percentages")
    print("="*60)
    
    # Get or create active config
    config = PricingConfig.objects.filter(is_active=True).first()
    if not config:
        config = PricingConfig.objects.create(
            name="Test Configuration",
            is_active=True
        )
    
    print(f"✓ Active Config: {config.name}")
    print(f"  Driver Revenue: {config.driver_revenue_percentage}%")
    print(f"  Owner Revenue: {config.owner_revenue_percentage}%")
    print(f"  Platform Revenue: {config.platform_revenue_percentage}%")
    
    total = (
        config.driver_revenue_percentage + 
        config.owner_revenue_percentage + 
        config.platform_revenue_percentage
    )
    print(f"  Total: {total}%")
    
    if total == Decimal('100.00'):
        print("✅ Total percentages = 100% (Valid)")
    else:
        print(f"❌ Total percentages = {total}% (Invalid)")
    
    return config


def test_revenue_creation():
    """Test that revenues are created with correct percentages"""
    print("\n" + "="*60)
    print("TEST 2: Revenue Creation with Custom Percentages")
    print("="*60)
    
    # Find a completed payment
    payments = Payment.objects.filter(status='COMPLETED')
    
    if not payments.exists():
        print("⚠️  No completed payments found to test")
        return
    
    payment = payments.first()
    print(f"✓ Found Payment ID: {payment.id}")
    print(f"  Amount: {payment.amount} FC")
    
    # Check if revenue exists
    try:
        revenue = payment.revenue
        print(f"✓ Revenue exists (ID: {revenue.id})")
        print(f"  Driver Amount: {revenue.driver_amount} FC ({revenue.driver_percentage}%)")
        print(f"  Owner Amount: {revenue.owner_amount} FC ({revenue.owner_percentage}%)")
        print(f"  Platform Amount: {revenue.platform_amount} FC ({revenue.platform_percentage}%)")
        print(f"  Total: {revenue.total_amount} FC")
        
        # Verify percentages
        total_pct = (
            revenue.driver_percentage + 
            revenue.owner_percentage + 
            revenue.platform_percentage
        )
        
        if total_pct == Decimal('100.00'):
            print("✅ Revenue percentages are valid (100%)")
        else:
            print(f"❌ Revenue percentages invalid: {total_pct}%")
        
        # Verify amounts
        calculated_total = (
            revenue.driver_amount + 
            revenue.owner_amount + 
            revenue.platform_amount
        )
        
        if abs(calculated_total - revenue.total_amount) < Decimal('0.10'):
            print("✅ Revenue amounts add up correctly")
        else:
            print(f"❌ Revenue amounts don't match: {calculated_total} vs {revenue.total_amount}")
            
    except Revenue.DoesNotExist:
        print("❌ No revenue found for this payment")


def test_validation():
    """Test percentage validation"""
    print("\n" + "="*60)
    print("TEST 3: Percentage Validation")
    print("="*60)
    
    # Test invalid percentages (total != 100)
    try:
        invalid_config = PricingConfig(
            name="Invalid Config",
            driver_revenue_percentage=Decimal('80.00'),
            owner_revenue_percentage=Decimal('15.00'),
            platform_revenue_percentage=Decimal('10.00'),  # Total = 105%
            is_active=False
        )
        invalid_config.save()
        print("❌ Validation failed - allowed invalid percentages")
    except Exception as e:
        print("✅ Validation working - rejected invalid percentages")
        print(f"   Error: {str(e)[:100]}")
    
    # Test valid percentages
    try:
        valid_config = PricingConfig(
            name="Valid Test Config",
            driver_revenue_percentage=Decimal('70.00'),
            owner_revenue_percentage=Decimal('20.00'),
            platform_revenue_percentage=Decimal('10.00'),  # Total = 100%
            is_active=False
        )
        valid_config.save()
        print("✅ Valid percentages accepted")
        # Clean up
        valid_config.delete()
    except Exception as e:
        print(f"❌ Valid percentages rejected: {e}")


def main():
    """Run all tests"""
    print("\n" + "🔍 REVENUE PERCENTAGE CONFIGURATION TESTS")
    print("="*60)
    
    try:
        config = test_pricing_config_percentages()
        test_revenue_creation()
        test_validation()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
