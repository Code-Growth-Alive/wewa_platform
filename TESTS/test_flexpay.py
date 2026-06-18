"""
FlexPay integration test script.
Tests: initiate payment, verify transaction, merchant info.
"""
import os
import sys
import uuid
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

import django
django.setup()

from payments.flexpay_gateway import get_flexpay_gateway
from payments.models import Payment
from django.utils import timezone


def test_flexpay():
    phone = "243983728624"
    amount = Decimal("100")
    ref = f"TEST-{uuid.uuid4().hex[:8].upper()}"

    gw = get_flexpay_gateway()
    print(f"Merchant: {gw.merchant_code}")
    print(f"Environment: {gw.environment}")
    print(f"Endpoint: {gw._build_url('/paymentService')}")
    print()

    # 1. Initiate payment
    print(f"Initiating payment of {amount} CDF to {phone} (ref: {ref})...")
    success, order_id, data = gw.initiate_mobile_money_payment(
        amount=amount,
        phone_number=phone,
        transaction_id=ref,
        description="TEST FlexPay Integration"
    )
    print(f"Success: {success}")
    print(f"Order ID: {order_id}")
    print(f"Response: {data}")
    print()

    if success and order_id and "SANDBOX" not in str(order_id):
        # 2. Verify transaction
        print(f"Verifying transaction {order_id}...")
        v_success, status, v_data = gw.verify_transaction(order_id)
        print(f"Verify success: {v_success}")
        print(f"Status: {status}")
        print(f"Response: {v_data}")

    print("\nDone.")


if __name__ == "__main__":
    test_flexpay()
