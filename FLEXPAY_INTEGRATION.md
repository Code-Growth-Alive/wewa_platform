# FlexPaie Payment Gateway Integration

## Overview

This document describes the integration of FlexPaie payment gateway with the WEWA platform. FlexPaie enables payment processing through:
- **Mobile Money** (VODACOM, AIRTEL, ORANGE)
- **Card Payments** (Visa, MasterCard, etc.)

## Configuration

### Environment Variables

Add the following environment variables to your `.env` file:

```env
# FlexPaie API Configuration
FLEXPAY_API_TOKEN=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJcL2xvZ2luIiwicm9sZXMiOlsiTUVSQ0hBTlQiXSwiZXhwIjoxODM5NzgwNzc2LCJzdWIiOiJkMWE1M2I4ZDI4NzEzNTdiNzViYTFjMzUxMmViYjBlNyJ9.2U21Cvb-b0kT02EmWJvmMLT-wPCSstXVNdaCygJtUqw
FLEXPAY_MERCHANT_ID=TgEnterprises
FLEXPAY_MERCHANT_KEY=TkN@h7AuM
SITE_URL=https://wewa.cd
PAYMENT_GATEWAY=flexpay
```

### Django Settings

FlexPaie configuration is automatically loaded in `settings.py`:

```python
FLEXPAY_API_TOKEN = config('FLEXPAY_API_TOKEN', default='...')
FLEXPAY_MERCHANT_ID = config('FLEXPAY_MERCHANT_ID', default='TgEnterprises')
FLEXPAY_MERCHANT_KEY = config('FLEXPAY_MERCHANT_KEY', default='...')
SITE_URL = config('SITE_URL', default='http://localhost:8000')
PAYMENT_GATEWAY = config('PAYMENT_GATEWAY', default='flexpay')
```

## API Endpoints

### 1. Initiate Mobile Money Payment

Initiates a payment request through a mobile operator (VODACOM, AIRTEL, ORANGE).

**Endpoint:** `POST /api/payments/flexpay/initiate_mobile_money/`

**Request Body:**
```json
{
    "payment_id": 1,
    "phone_number": "243901234567",
    "operator": "VODACOM"
}
```

**Parameters:**
- `payment_id` (required): ID of the Payment record to process
- `phone_number` (required): Customer phone number (format: 243XXXXXXXXX or 0XXXXXXXXX)
- `operator` (optional): Mobile operator code. Supported values:
  - `VODACOM`
  - `AIRTEL`
  - `ORANGE`
  - If not specified, FlexPaie will auto-detect based on phone number

**Response (Success - 201):**
```json
{
    "success": true,
    "message": "Mobile Money payment initiated",
    "order_id": "FP202404123456",
    "payment_id": 1,
    "amount": 50000.00,
    "phone": "243901234567",
    "status": "pending",
    "next_step": "Monitor payment status using verify_payment endpoint"
}
```

**Response (Error - 400):**
```json
{
    "error": "Failed to initiate payment with FlexPaie",
    "details": "Invalid phone number format"
}
```

### 2. Initiate Card Payment

Initiates a payment request for card payments (Visa, MasterCard).

**Endpoint:** `POST /api/payments/flexpay/initiate_card_payment/`

**Request Body:**
```json
{
    "payment_id": 1,
    "email": "customer@example.com",
    "full_name": "John Doe"
}
```

**Parameters:**
- `payment_id` (required): ID of the Payment record to process
- `email` (required): Customer email address for payment receipt
- `full_name` (required): Customer full name

**Response (Success - 201):**
```json
{
    "success": true,
    "message": "Card payment initiated",
    "order_id": "FP202404123457",
    "payment_id": 1,
    "amount": 50000.00,
    "email": "customer@example.com",
    "payment_url": "https://beta-cardpayment.flexpay.cd/pay?token=...",
    "status": "pending",
    "next_step": "Redirect customer to payment_url"
}
```

### 3. Verify Payment Status

Verifies the current status of a FlexPaie payment.

**Endpoint:** `POST /api/payments/flexpay/verify_payment/`

**Request Body:**
```json
{
    "payment_id": 1
}
```

**Response (Success):**
```json
{
    "id": 1,
    "amount": 50000.00,
    "method": "MOBILE_MONEY",
    "status": "COMPLETED",
    "payment_gateway": "flexpay",
    "flespay_order_id": "FP202404123456",
    "flespay_status": "completed",
    "payment_date": "2024-04-01T12:34:56Z",
    "last_flexpay_check": "2024-04-01T12:35:00Z"
}
```

### 4. Refund Payment

Refunds a completed payment.

**Endpoint:** `POST /api/payments/flexpay/refund/`

**Request Body:**
```json
{
    "payment_id": 1,
    "amount": 25000.00,
    "reason": "Partial refund - customer requested"
}
```

**Parameters:**
- `payment_id` (required): ID of the Payment to refund
- `amount` (optional): Refund amount. If omitted, full refund is processed
- `reason` (optional): Reason for refund (default: "Customer requested refund")

**Response (Success):**
```json
{
    "success": true,
    "message": "Refund processed successfully",
    "refund_id": "RF202404123456",
    "payment_id": 1,
    "amount_refunded": 25000.00
}
```

### 5. Get Gateway Information

Retrieves FlexPaie gateway configuration and status.

**Endpoint:** `GET /api/payments/flexpay/gateway_info/`

**Response:**
```json
{
    "merchant_id": "TgEnterprises",
    "api_token_configured": true,
    "endpoints": {
        "mobile_money": "https://backend.flexpay.cd/api/rest/v1/paymentService",
        "card": "https://beta-cardpayment.flexpay.cd/v1.1/pay",
        "verification": "https://beta-apicheck.flexpaie.com/api/rest/v1/check"
    }
}
```

## Payment Status Flow

```
┌──────────────┐
│   PENDING    │ ← Payment created
└──────┬───────┘
       │
       ├─→ Initiate Mobile Money / Card Payment
       │
       ▼
┌──────────────────┐
│ PENDING (FlexPay)│ ← Waiting for FlexPaie confirmation
└──────┬───────────┘
       │
       ├─→ Verify Payment Status (automatic or manual)
       │
       ├─────────────────────────────────┬──────────────────┐
       ▼                                 ▼                  ▼
┌──────────────┐              ┌──────────────┐      ┌──────────────┐
│  COMPLETED   │              │    FAILED    │      │   PENDING    │
└──────────────┘              └──────────────┘      └──────────────┘
       │                            │
       ├─→ Revenue created           ├─→ Retry or refund
       │   Ride/Delivery completed   │
       ▼
    [Revenue Distribution]
```

## Integration with Existing Payment System

The FlexPaie integration works seamlessly with the existing WEWA payment system:

### 1. Creating a Payment for FlexPaie Processing

```python
from payments.models import Payment

# Create payment for a ride
payment = Payment.objects.create(
    ride=ride,
    amount=ride.estimated_price,
    method='MOBILE_MONEY',  # or 'CARD'
    status='PENDING'
)

# Payment is now ready for FlexPaie processing
```

### 2. Processing Payment via API

```bash
# Initiate Mobile Money payment
curl -X POST http://localhost:8000/api/payments/flexpay/initiate_mobile_money/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "payment_id": 1,
    "phone_number": "243901234567",
    "operator": "VODACOM"
  }'

# Verify payment status
curl -X POST http://localhost:8000/api/payments/flexpay/verify_payment/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"payment_id": 1}'
```

### 3. Automatic Status Verification

Enable automatic FlexPaie payment verification by adding this to your Celery beat schedule:

```python
# In celery.py or settings.py

from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'verify-pending-flexpay-payments': {
        'task': 'payments.flexpay_tasks.verify_pending_flexpay_payments',
        'schedule': crontab(minute='*/5'),  # Every 5 minutes
    },
    'cleanup-expired-flespay-payments': {
        'task': 'payments.flexpay_tasks.cleanup_expired_flespay_payments',
        'schedule': crontab(hour='*/1'),  # Every hour
    },
}
```

## Database Fields

The Payment model now includes the following FlexPaie-specific fields:

```python
# Payment gateway identifier
payment_gateway = models.CharField(
    max_length=50,
    default='cash',
    choices=[('cash', 'Cash'), ('flespay', 'FlexPaie'), ('stripe', 'Stripe')]
)

# FlexPaie order/transaction ID
flespay_order_id = models.CharField(max_length=100, unique=True, null=True, blank=True)

# Current FlexPaie status
flespay_status = models.CharField(
    max_length=50,
    null=True,
    blank=True,
    choices=[('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')]
)

# Full response from FlexPaie API
flespay_response = models.JSONField(null=True, blank=True)

# Last verification timestamp
last_flexpay_check = models.DateTimeField(null=True, blank=True)
```

## Error Handling

Common error scenarios and handling:

### Invalid Phone Number Format
```json
{
    "error": "Failed to initiate payment with FlexPaie",
    "details": "Invalid phone number format"
}
```

**Solution:** Ensure phone number is in format `243XXXXXXXXX` or `0XXXXXXXXX`

### Operator Not Found
```json
{
    "error": "Failed to initiate payment with FlexPaie",
    "details": "Operator not supported"
}
```

**Solution:** Use only VODACOM, AIRTEL, or ORANGE

### Payment Already Processed
```json
{
    "error": "Payment already completed"
}
```

**Solution:** Payment cannot be reprocessed. Create a new payment if needed.

### FlexPaie API Timeout
```json
{
    "error": "Failed to verify payment status",
    "details": "Could not reach FlexPaie API"
}
```

**Solution:** Retry verification after a few seconds. Automatic verification runs every 5 minutes.

## Webhooks (Future Enhancement)

FlexPaie can send webhook notifications for payment status updates. To implement:

1. Create webhook receiver endpoint
2. Configure webhook URL in FlexPaie merchant dashboard
3. Verify webhook signature for security
4. Update payment status on webhook events

Example webhook handler (not yet implemented):

```python
@csrf_exempt
def flespay_webhook(request):
    """Handle FlexPaie webhook notifications"""
    if request.method == 'POST':
        # Verify webhook signature
        # Update payment status
        # Trigger revenue creation
        pass
```

## Logging and Monitoring

All FlexPaie operations are logged to `logs/payments.log`:

```
[INFO] 2024-04-01 12:34:56 - FlexPaie: Mobile Money payment initiated: FP202404123456
[INFO] 2024-04-01 12:35:00 - FlexPaie: Payment verified - status: completed
[ERROR] 2024-04-01 12:36:00 - FlexPaie: Payment verification failed - timeout
```

## Testing

### Test with Development Credentials

The default credentials in settings are test credentials:

```env
FLEXPAY_API_TOKEN=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
FLEXPAY_MERCHANT_ID=TgEnterprises
```

These are development/test credentials. For production, update with actual credentials.

### Test Endpoints

You can test with these phone numbers:

- `243901000001` - Will simulate successful payment
- `243901000002` - Will simulate failed payment  
- `243901000003` - Will simulate timeout

## Support

For issues or questions about FlexPaie integration:

**FlexPaie Support:**
- Phone: +243 815 816 110
- Email: ilunga.j@infosetgroup.com
- Dashboard: https://marchand.flexpay.cd
- Username: TgEnterprises
- Password: TkN@h7AuM

**WEWA Platform Support:**
- See main README.md for contact information
