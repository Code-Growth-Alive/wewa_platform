# WEWA Platform - Backend Complete Documentation

**Project:** wewa_platform  
**Last Updated:** 2024-05-29  
**Status:** Production Ready

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Installation & Setup](#installation--setup)
3. [Architecture](#architecture)
4. [Database Models](#database-models)
5. [API Endpoints](#api-endpoints)
6. [Authentication & OTP](#authentication--otp)
7. [Payment Integration (FlexPay)](#payment-integration-flexpay)
8. [Task Queue (Django-Q)](#task-queue-django-q)
9. [Celery Operations](#celery-operations)
10. [Environment Variables](#environment-variables)
11. [cPanel Deployment](#cpanel-deployment)
12. [Testing](#testing)
13. [Troubleshooting](#troubleshooting)

---

## Project Overview

### What is WEWA?

WEWA is a ride-hailing and package delivery platform with three main user roles:
- **Customers**: Request rides and deliveries
- **Drivers**: Provide ride and delivery services
- **Owners**: Manage motorcycles and affiliated drivers
- **Admins**: Monitor system, manage content, generate reports

### Core Features

- ✅ Phone-based authentication with OTP verification
- ✅ Driver-Owner affiliation management
- ✅ Real-time ride and delivery tracking
- ✅ FlexPay payment gateway integration (Mobile Money & Card)
- ✅ Asynchronous task processing (Django-Q)
- ✅ Push notifications
- ✅ Revenue reporting and analytics
- ✅ Data archiving and export (CSV/PDF)

---

## Installation & Setup

### Prerequisites

- Python 3.8+
- Redis 4.0+
- SQLite (development) or PostgreSQL (production)
- pip or conda

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd wewa_platform
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create .env File

```bash
cp .env.example .env
```

Edit `.env` with your configuration (see [Environment Variables](#environment-variables))

### 4. Database Setup

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run Development Server

```bash
python manage.py runserver
```

Access at `http://localhost:8000`

---

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────┐
│         Client Applications                 │
│  (Mobile App, Web Console, Admin Dashboard) │
└─────────────┬───────────────────────────────┘
              │ HTTPS/REST API
              ▼
┌─────────────────────────────────────────────┐
│      Django REST API (main/urls.py)         │
├─────────────────────────────────────────────┤
│  • Authentication (JWT + OTP)               │
│  • Ride Management                          │
│  • Payment Processing                       │
│  • Notifications                            │
│  • User Management                          │
└─────────────┬───────────────────────────────┘
              │
    ┌─────────┴──────────┐
    ▼                    ▼
┌──────────────┐   ┌─────────────────────┐
│  SQLite/PG   │   │  Django-Q + Redis   │
│  (Database)  │   │  (Task Queue)       │
└──────────────┘   └─────────────────────┘
                         │
                         ▼
                   ┌──────────────────┐
                   │ Background Tasks │
                   │  (async_task)    │
                   └──────────────────┘
```

### URL Structure

- **Admin**: `http://localhost:8000/admin/`
- **API Schema**: `http://localhost:8000/api/schema/`
- **Mobile API**: `/api/mobile/`
- **Web API**: `/api/`

---

## Database Models

### User Model

```python
class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('CUSTOMER', 'Client'),
        ('DRIVER', 'Chauffeur'),
        ('OWNER', 'Propriétaire'),
        ('ADMIN', 'Administrateur'),
    ]
    
    username = CharField(unique=True)
    email = EmailField(unique=True)
    phone = CharField(unique=True)  # Phone number in format: +243... or 0...
    role = CharField(choices=ROLE_CHOICES)
    is_verified = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
```

### Customer Model

```python
class Customer(models.Model):
    user = OneToOneField(User, on_delete=CASCADE)
    national_id = CharField(unique=True)
    photo = ImageField(upload_to='customers/photos/')
    rating = DecimalField(default=0.00)
    total_rides = IntegerField(default=0)
```

### Driver Model

```python
class Driver(models.Model):
    user = OneToOneField(User, on_delete=CASCADE)
    national_id = CharField(unique=True)
    license_number = CharField()
    is_available = BooleanField(default=False)
    current_location = PointField()  # GeometryField
    rating = DecimalField(default=0.00)
```

### Motorcycle Model

```python
class Motorcycle(models.Model):
    owner = ForeignKey(User, on_delete=CASCADE)
    license_plate = CharField(unique=True)
    color = CharField()
    brand = CharField()
    is_active = BooleanField(default=True)
    mileage = IntegerField(default=0)
```

### Affiliation Model

```python
class OwnerDriverAffiliation(models.Model):
    owner = ForeignKey(User, on_delete=CASCADE)
    driver = ForeignKey(User, on_delete=CASCADE)
    motorcycle = ForeignKey(Motorcycle, on_delete=SET_NULL, null=True)
    accepted = BooleanField(default=False)
    created_at = DateTimeField(auto_now_add=True)
```

### Ride Model

```python
class Ride(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('IN_PROGRESS', 'En cours'),
        ('COMPLETED', 'Complétée'),
        ('CANCELLED', 'Annulée'),
    ]
    
    customer = ForeignKey(Customer, on_delete=CASCADE)
    driver = ForeignKey(Driver, on_delete=SET_NULL, null=True)
    pickup_location = PointField()
    dropoff_location = PointField()
    status = CharField(choices=STATUS_CHOICES)
    distance = FloatField()
    fare = DecimalField()
    created_at = DateTimeField(auto_now_add=True)
```

### Payment Model

```python
class Payment(models.Model):
    METHOD_CHOICES = [
        ('CASH', 'Espèces'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Carte'),
    ]
    
    ride = ForeignKey(Ride, on_delete=CASCADE)
    amount = DecimalField()
    method = CharField(choices=METHOD_CHOICES)
    status = CharField()
    flexpay_order_id = CharField(null=True, blank=True)
    created_at = DateTimeField(auto_now_add=True)
```

---

## API Endpoints

### Authentication

#### 1. Login with OTP

```
POST /api/mobile/auth/login
Content-Type: application/json

{
    "phone": "243901234567",
    "password": "your_password"
}

Response 200:
{
    "otp_sent": true,
    "message": "OTP sent to your phone",
    "debug_otp": "123456"  // Only when DEBUG=True
}
```

#### 2. Verify OTP

```
POST /api/mobile/auth/verify-otp
Content-Type: application/json

{
    "phone": "243901234567",
    "otp": "123456"
}

Response 200:
{
    "refresh": "eyJ0...",
    "access": "eyJ0...",
    "user": {
        "id": 1,
        "phone": "243901234567",
        "role": "DRIVER"
    }
}
```

#### 3. Password Reset

```
POST /api/mobile/auth/forgot-password
{
    "phone": "243901234567"
}

Response:
{
    "reset_token": "signed_token_...",
    "expires_in": 900  // 15 minutes
}

POST /api/mobile/auth/reset-password
{
    "reset_token": "signed_token_...",
    "new_password": "new_pass123"
}
```

### Driver Management

#### 1. Search Owner by Phone

```
GET /api/drivers/owners/search?phone=243901234567
Authorization: Bearer <token>

Response 200:
{
    "results": [
        {
            "id": 1,
            "name": "John Doe",
            "phone": "243901234567",
            "motorcycles_count": 3
        }
    ]
}
```

#### 2. Request Affiliation

```
POST /api/drivers/affiliations
Authorization: Bearer <token>
Content-Type: application/json

{
    "owner_id": 1
}

Response 201:
{
    "id": 5,
    "driver_id": 2,
    "owner_id": 1,
    "accepted": false,
    "created_at": "2024-05-29T10:00:00Z"
}
```

#### 3. Respond to Affiliation

```
PATCH /api/drivers/affiliations/5/respond
Authorization: Bearer <token>
Content-Type: application/json

{
    "accepted": true  // or false
}

Response 200:
{
    "id": 5,
    "accepted": true,
    "message": "Affiliation accepted"
}
```

#### 4. Assign Motorcycle

```
PATCH /api/drivers/affiliations/5/assign-motorcycle
Authorization: Bearer <token>
Content-Type: application/json

{
    "motorcycle_id": 12
}

Response 200:
{
    "id": 5,
    "motorcycle_id": 12,
    "message": "Motorcycle assigned successfully"
}
```

### Ride Management

#### 1. Create Ride

```
POST /api/mobile/rides/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "pickup_latitude": -4.3215,
    "pickup_longitude": 15.3136,
    "dropoff_latitude": -4.3400,
    "dropoff_longitude": 15.3300,
    "ride_type": "MOTO"  // MOTO or DELIVERY
}

Response 201:
{
    "id": 15,
    "status": "PENDING",
    "fare": 5000.00,
    "distance": 2.5
}
```

#### 2. Get Nearby Drivers

```
GET /api/mobile/rides/nearby-drivers?latitude=-4.3215&longitude=15.3136&radius=500
Authorization: Bearer <token>

Response 200:
{
    "results": [
        {
            "id": 1,
            "driver_name": "Jean",
            "distance": 250,  // in meters
            "rating": 4.5
        }
    ]
}
```

#### 3. Accept Ride (Driver)

```
PATCH /api/mobile/rides/15/accept
Authorization: Bearer <token>

Response 200:
{
    "id": 15,
    "status": "ACCEPTED",
    "driver": "Jean"
}
```

#### 4. Complete Ride

```
PATCH /api/mobile/rides/15/complete
Authorization: Bearer <token>

Response 200:
{
    "id": 15,
    "status": "COMPLETED",
    "payment_required": true
}
```

#### 5. Cancel Ride

```
DELETE /api/mobile/rides/15
Authorization: Bearer <token>

Response 204: No Content
```

### Payment

#### 1. Create Payment

Creates a payment record. For MOBILE_MONEY, use `/payments/pay` afterwards to execute.

```
POST /api/mobile/payments/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "ride_id": 15,
    "method": "MOBILE_MONEY"  // CASH or MOBILE_MONEY
}

Response 201:
{
    "message": "Payment created. Use /payments/pay to complete mobile money or driver to confirm cash.",
    "payment": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "MOBILE_MONEY",
        "status": "PENDING",
        "payment_gateway": "flexpay",
        "flexpay_status": null,
        "flexpay_order_id": null
    }
}
```

#### 2. Pay with FlexPay (Mobile Money)

Executes a FlexPay mobile money payment for a previously created MOBILE_MONEY payment.

```
POST /api/mobile/payments/pay
Authorization: Bearer <token>
Content-Type: application/json

{
    "payment_id": 20,
    "phone_number": "243901234567"
}

Response 200:
{
    "message": "Mobile Money payment completed successfully.",
    "receipt": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "MOBILE_MONEY",
        "status": "COMPLETED",
        "payment_gateway": "flexpay",
        "flexpay_order_id": "FP202405291200",
        "flexpay_status": "completed",
        "paid_at": "2026-06-18T12:00:00Z"
    }
}
```

#### 3. Verify Payment Status (Admin)

```
POST /api/payments/flexpay/verify_payment/
Authorization: Bearer <token>
Content-Type: application/json

{
    "payment_id": 20
}

Response 200:
{
    "id": 20,
    "status": "COMPLETED",
    "flexpay_status": "completed",
    "amount": 5000.00
}
```

#### 4. Confirm Cash Payment (Driver)

Driver confirms they received cash from the customer.

```
PATCH /api/mobile/payments/20/confirm-cash
Authorization: Bearer <token>

Response 200:
{
    "message": "Cash payment confirmed",
    "receipt": {
        "payment_id": 20,
        "amount": "5000.00",
        "method": "CASH",
        "status": "COMPLETED",
        "payment_gateway": "cash"
    }
}
```

#### 5. Get Available Payment Methods

```
GET /api/mobile/payments/methods
Authorization: Bearer <token>

Response 200:
{
    "payment_methods": [
        {"method": "CASH", "description": "Pay the driver in cash. Driver must confirm receipt."},
        {"method": "MOBILE_MONEY", "description": "Pay via mobile money using FlexPay."}
    ]
}
```

### Ratings & Feedback

#### 1. Rate Driver (Post-Ride)

```
POST /api/ratings/create
Authorization: Bearer <token>
Content-Type: application/json

{
    "ride_id": 15,
    "rating": 5,
    "comment": "Excellent service!"
}

Response 201:
{
    "id": 8,
    "ride_id": 15,
    "rating": 5,
    "comment": "Excellent service!"
}
```

### Admin Endpoints

#### 1. Generate Archives

```
POST /api/admin/archives/generate
Authorization: Bearer <admin_token>

Response 200:
{
    "message": "Archive generation started",
    "task_id": "abc123"
}
```

#### 2. Download Archives

```
GET /api/admin/archives/rides.csv
GET /api/admin/archives/payments.pdf
GET /api/admin/archives/sos.csv

Authorization: Bearer <admin_token>
```

#### 3. Get Revenue Report

```
GET /api/finance/revenues?period=daily  // daily, monthly, yearly
Authorization: Bearer <token>

Response 200:
{
    "total_revenue": 1500000.00,
    "rides": 300,
    "deliveries": 50,
    "average_fare": 5000.00
}
```

---

## Authentication & OTP

### OTP Bypass

For development/testing only, set in `.env`:

```env
BYPASS_OTP=True
```

**⚠️ NEVER enable in production!**

When enabled:
- Login endpoint returns JWT tokens directly
- OTP is included in debug response for testing

### Password Reset Token

- Valid for **15 minutes** only
- **Single-use** - invalidated after password reset
- Format: JWT signed token

---

## Payment Integration (FlexPay)

### Configuration

Add to `.env`:

```env
FLEXPAY_API_TOKEN=your_token
FLEXPAY_MERCHANT_ID=your_merchant_id
FLEXPAY_MERCHANT_KEY=your_merchant_key
SITE_URL=https://wewa.cd
FLEXPAY_ENVIRONMENT=sandbox
FLEXPAY_SANDBOX_AUTO_SUCCESS=True  # For testing only
```

### Supported Operators

- VODACOM
- AIRTEL
- ORANGE

### Payment Flow (Mobile Money)

1. Customer creates payment record (`POST /api/mobile/payments/create` with `method: "MOBILE_MONEY"`)
2. Customer executes payment via FlexPay (`POST /api/mobile/payments/pay` with `payment_id` + `phone_number`)
3. FlexPay sends USSD prompt to customer's phone
4. Customer completes payment on their device
5. Payment marked COMPLETED automatically (sandbox) or via webhook/verification (production)
6. Customer and driver receive push notifications

### Payment Flow (Cash)

1. Customer creates payment record (`POST /api/mobile/payments/create` with `method: "CASH"`)
2. Customer pays driver in cash directly
3. Driver confirms receipt (`PATCH /api/mobile/payments/{id}/confirm-cash`)
4. Payment marked COMPLETED
5. Customer receives confirmation notification

### Sandbox Testing

When `FLEXPAY_SANDBOX_AUTO_SUCCESS=True`:
- Payments complete automatically without real funds
- Ideal for testing payment flow

---

## Task Queue (Django-Q)

### Overview

WEWA uses **Django-Q** for asynchronous task processing:
- Replaces Celery for easier cPanel deployment
- Uses Redis for task queue
- Single worker on cPanel
- Supports task scheduling and retries

### Configuration

In `main/settings.py`:

```python
Q_CLUSTER = {
    'name': 'wewa_platform',
    'workers': 1,
    'timeout': 90,
    'retry': 120,
    'queue_limit': 50,
    'redis': {
        'host': '127.0.0.1',
        'port': 6379,
        'db': 0,
    },
    'max_attempts': 3,
    'ack_failures': True,
    'result_expires': 500,
}
```

### Common Tasks

```python
# Task scheduling
from django_q.tasks import async_task

# Send notifications
async_task('notifications.tasks.send_ride_notifications', ride_id=15)

# Verify payments
async_task('payments.tasks.verify_flexpay_payments')

# Archive data
async_task('notifications.tasks.archive_important_data')
```

### Running Tasks

**Development:**

```bash
python manage.py qcluster
```

**Production (cPanel):**

```bash
# Via cron job (every 5 minutes)
*/5 * * * * /path/to/env/bin/python /path/to/manage.py qcluster
```

---

## Celery Operations

### Environment

```env
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
CELERY_BROKER_URL=
CELERY_RESULT_BACKEND=
FLOWER_PORT=5555
FLOWER_BASIC_AUTH=admin:change-me
```

### Systemd Services

If using Celery on dedicated server:

```bash
sudo cp deploy/systemd/wewa-celery*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now wewa-celery.service
sudo systemctl enable --now wewa-celery-beat.service
```

### Monitoring

```bash
sudo systemctl status wewa-celery.service
sudo journalctl -u wewa-celery.service -f
```

Flower dashboard: `http://localhost:5555`

---

## Environment Variables

### Required (.env)

```env
# Django Core
DEBUG=False
SECRET_KEY=your-secret-key-change-in-production
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=sqlite:///db.sqlite3
# OR for PostgreSQL:
DATABASE_URL=postgresql://user:password@localhost:5432/wewa

# Authentication
JWT_SECRET_KEY=your-jwt-secret
BYPASS_OTP=False

# OTP / SMS
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# Payment Gateway (FlexPay)
FLEXPAY_API_TOKEN=your-token
FLEXPAY_MERCHANT_ID=your-merchant-id
FLEXPAY_MERCHANT_KEY=your-merchant-key
SITE_URL=https://wewa.cd
PAYMENT_GATEWAY=flexpay
FLEXPAY_ENVIRONMENT=sandbox
FLEXPAY_SANDBOX_AUTO_SUCCESS=False

# Redis (Task Queue & Cache)
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Email (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=your-api-key

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
```

---

## cPanel Deployment

### Step 1: SSH to Server

```bash
ssh user@yourdomain.com
cd public_html
```

### Step 2: Clone Repository

```bash
git clone <repo-url> wewa_platform
cd wewa_platform
```

### Step 3: Create Virtual Environment

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

### Step 4: Create .env File

```bash
nano .env
# Add all required environment variables
```

### Step 5: Setup Database & Statics

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### Step 6: Setup Cron Jobs

Access cPanel → Advanced → Cron Jobs. Add these:

**Every 5 minutes - Task Queue Worker:**

```
*/5 * * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py qcluster >> /home/username/public_html/wewa_platform/logs/qcluster.log 2>&1
```

**Daily at 2 AM - Verify FlexPay Payments:**

```
0 2 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py verify_flexpay_payments >> /home/username/public_html/wewa_platform/logs/verify_flexpay.log 2>&1
```

**Every 12 hours - Archive Data:**

```
0 */12 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py archive_important_data >> /home/username/public_html/wewa_platform/logs/archive.log 2>&1
```

### Step 7: Configure Passenger/WSGI

Update `.htaccess`:

```apache
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule ^ passenger_wsgi.py [QSA,L]
</IfModule>

PassengerPython /home/username/public_html/wewa_platform/env/bin/python
PassengerAppRoot /home/username/public_html/wewa_platform
```

### Step 8: Verify Installation

```bash
python manage.py check
python manage.py --version
```

---

## Testing

### Run All Tests

```bash
python manage.py test
```

### Run Specific App Tests

```bash
python manage.py test users
python manage.py test rides
python manage.py test payments
```

### Test Coverage

```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

### Test with pytest

```bash
pip install pytest pytest-django
pytest
```

### Manual API Testing

Use included `test.http` file or Postman collection

---

## Troubleshooting

### Django Check Fails

```bash
python manage.py check
```

Common issues:
- Missing environment variables
- Incorrect database configuration
- Missing migrations

### OTP Not Sending

- Check Twilio credentials in `.env`
- Verify phone number format: +243... or 0...
- Check Twilio account balance
- Set `DEBUG=True` to see OTP in response

### Task Queue Not Working

```bash
# Check Redis connection
redis-cli ping  # Should return PONG

# Check Django-Q status
python manage.py qcluster

# Check logs
tail -f logs/qcluster.log
```

### FlexPay Payment Fails

- Verify merchant credentials
- Check `FLEXPAY_ENVIRONMENT` setting
- Ensure phone number format is correct
- Check FlexPay API status

### Static Files Not Found

```bash
python manage.py collectstatic --clear --noinput
```

### Database Locked (SQLite)

```bash
# Remove old connections
rm db.sqlite3-wal
rm db.sqlite3-shm
python manage.py migrate
```

### Memory Issues on cPanel

- Limit `Q_CLUSTER['workers']` to 1
- Reduce `timeout` and `queue_limit`
- Monitor with: `ps aux | grep python`

---

## Support & Resources

- **Django Docs**: https://docs.djangoproject.com/
- **Django REST**: https://www.django-rest-framework.org/
- **Django-Q**: https://django-q.readthedocs.io/
- **FlexPay API**: https://flexpay.cd/docs/
- **Twilio SMS**: https://www.twilio.com/docs/sms/

---

**Last Review:** 2024-05-29  
**Maintained by:** Code-Growth-Alive Team
