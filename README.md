# WEWA Platform - Project Documentation Summary

**Project Name:** WEWA Platform (Ride-Hailing & Delivery)  
**Repository:** https://github.com/Code-Growth-Alive/wewa_platform  
**Current Branch:** feature/web-console-and-role-access  
**Last Updated:** 2024-05-29

---

## [DOCS] Complete Documentation Structure

This project now has a comprehensive, consolidated documentation system. Here's what was created/updated:

### 1. **BACKEND_DOCUMENTATION.md** [★] PRIMARY REFERENCE
   - **Purpose:** Complete backend reference guide
   - **Includes:**
     - Project overview and architecture
     - Installation & setup instructions
     - Database models & relationships
     - All API endpoints (70+ endpoints)
     - Authentication & OTP system
     - FlexPay payment integration
     - Django-Q task queue documentation
     - Environment variables reference
     - Troubleshooting guide
   - **Location:** `/BACKEND_DOCUMENTATION.md`
   - **Read Time:** 30-45 minutes

### 2. **CPANEL_PRODUCTION_SETUP.md** [DEPLOY] DEPLOYMENT GUIDE
   - **Purpose:** Step-by-step production deployment on cPanel
   - **Includes:**
     - Pre-deployment checklist
     - Server preparation
     - Application setup
     - Database configuration (SQLite/PostgreSQL)
     - Static & media files setup
     - Complete Cron jobs configuration (5 jobs)
     - SSL/HTTPS setup
     - Production settings optimization
     - Monitoring & maintenance
     - Troubleshooting common issues
     - Backup strategy
   - **Location:** `/CPANEL_PRODUCTION_SETUP.md`
     - **Read Time:** 20-30 minutes

### 3. **test.http** [TEST] API TESTING
   - **Purpose:** Complete API test collection for development/testing
   - **Includes:**
     - 70+ HTTP requests covering all endpoints
     - Authentication flows
     - User & profile management
     - Affiliation requests
     - Motorcycle management
     - Ride management (create, accept, track, complete)
     - Payment flows (cash, mobile money, card)
     - FlexPay integration tests
     - Delivery management
     - Ratings & reviews
     - Admin operations
     - SOS & emergency endpoints
   - **Location:** `/test.http`
   - **Usage:** Open in Postman, VS Code REST Client, or Insomnia
   - **Note:** All endpoints with parameter placeholders (@token, @rideId, etc.)

### 4. **seed_database_complete.py** [SEED] TEST DATA GENERATION
   - **Purpose:** Create realistic test data for development
   - **Creates:**
     - 15 test customers
     - 10 test drivers
     - 5 test owners
     - 2 test admins
     - 40+ motorcycles
     - 100+ rides with varied statuses
     - 80+ payments
     - 20+ deliveries
     - Notifications for testing
   - **Location:** `/seed_database_complete.py`
   - **Usage:** 
     ```bash
     python manage.py shell < seed_database_complete.py
     # Or
     python seed_database_complete.py
     ```
   - **Test Credentials Generated:**
     - Customer: `243901000001` / `testpass123`
     - Driver: `243902000001` / `testpass123`
     - Owner: `243903000001` / `testpass123`
     - Admin: `243904000001` / `admin123`

---

## [FOLDER] Deleted/Consolidated Files

The following files were consolidated into the new documentation and removed to reduce clutter:

- [✗] `API_FINALIZATION_PHASE.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `CELERY_OPERATIONS.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `CPANEL_CRON_SETUP.md` → Consolidated into CPANEL_PRODUCTION_SETUP.md
- [✗] `DJANGOQ_MIGRATION.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `DJANGO_Q_COMPLETE_DOCUMENTATION.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `FLEXPAY_INTEGRATION.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `OTP_AUTH.md` → Consolidated into BACKEND_DOCUMENTATION.md
- [✗] `specs_v2/requirements.md` → Reference archived
- [✗] `specs_v2/tasks.md` → Reference archived

---

## [DEPLOY] Quick Start Guide

### For Development

1. **Setup Environment**
   ```bash
   python -m venv env
   source env/bin/activate
   pip install -r requirements.txt
   ```

2. **Create .env File**
   ```bash
   cp .env.example .env
   # Edit with your local settings
   ```

3. **Initialize Database**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. **Generate Test Data**
   ```bash
   python manage.py shell < seed_database_complete.py
   ```

5. **Run Development Server**
   ```bash
   python manage.py runserver
   # Access at http://localhost:8000
   ```

6. **Test APIs**
   - Open `/test.http` in VS Code or Postman
   - Update `@token` with your JWT token
   - Run test requests

### For Production (cPanel)

1. **Read:** `CPANEL_PRODUCTION_SETUP.md` (Section by section)
2. **Follow:** Step-by-step deployment checklist
3. **Configure:** Environment variables & cron jobs
4. **Monitor:** Via cPanel and log files

---

## [LIST] API Endpoint Categories

All endpoints are documented in `BACKEND_DOCUMENTATION.md`:

| Category | Count | Examples |
|----------|-------|----------|
| **Authentication** | 6 | Login, OTP, Password Reset |
| **Users & Profiles** | 4 | Get/Update Profile, Driver Profile |
| **Affiliations** | 5 | Search Owners, Request, Respond, Assign Moto |
| **Motorcycles** | 4 | Create, List, Update, Delete |
| **Rides** | 9 | Create, Accept, Track, Complete, Cancel |
| **Payments** | 8 | Create, Confirm, FlexPay Integration |
| **Deliveries** | 7 | Create, Accept, Track, Confirm |
| **Ratings** | 2 | Rate Driver, Get Ratings |
| **Notifications** | 3 | Get, Mark Read, Delete |
| **Analytics** | 4 | Revenue, Statistics, Reports |
| **Admin** | 6 | Archive, Verify, Suspend, SOS |
| **Support** | 3 | Tickets, Help |
| **Monitoring** | 3 | Health, Status, Schema |

---

## [⚙] Environment Variables

Essential `.env` variables are documented in both:
- `BACKEND_DOCUMENTATION.md` - Development focus
- `CPANEL_PRODUCTION_SETUP.md` - Production focus

Key sections:
- Django Core (DEBUG, SECRET_KEY, ALLOWED_HOSTS)
- Database (DATABASE_URL)
- Authentication (JWT, OTP/SMS)
- Payment Gateway (FlexPay)
- Redis (Task Queue)
- Email (Notifications)
- CORS & Security

---

## [DB] Database Models

All models documented in `BACKEND_DOCUMENTATION.md` including:

- **User** - Core authentication model with role-based access
- **Customer** - Ride requester profile
- **Driver** - Ride provider profile
- **Motorcycle** - Vehicle management
- **Ride** - Ride request & completion tracking
- **Payment** - Payment records & FlexPay integration
- **Delivery** - Package delivery management
- **Notification** - User notifications

---

## ⚙️ Django-Q Task Queue

Replaces Celery for cPanel compatibility:

**Configuration:**
- Located in `main/settings.py`
- Single worker on cPanel
- Redis-backed queue
- 90-second task timeout
- 3 retry attempts

**Common Tasks:**
- Send notifications
- Verify FlexPay payments
- Archive data
- Cleanup old records

**Monitoring:**
```bash
python manage.py qcluster  # Run task queue
```

---

## [PAYMENT] FlexPay Payment Integration

Complete documentation in `BACKEND_DOCUMENTATION.md`:

**Supported Payment Methods:**
- Mobile Money (VODACOM, AIRTEL, ORANGE) via FlexPay
- Cash Payment

**Mobile Endpoints:**
1. `POST /api/mobile/payments/create` — Create a payment record (CASH or MOBILE_MONEY)
2. `GET /api/mobile/payments/methods` — List available payment methods
3. `POST /api/mobile/payments/pay` — Initiate FlexPay mobile money payment
4. `PATCH /api/mobile/payments/{id}/confirm-cash` — Driver confirms cash receipt
5. `GET /api/mobile/payments` — List payment history
6. `GET /api/mobile/payments/{id}` — Payment detail

**FlexPay Admin Endpoints:**
1. `POST /api/payments/flexpay/initiate_mobile_money/`
2. `POST /api/payments/flexpay/verify_payment/`
3. `POST /api/payments/flexpay/refund/`

**Sandbox Testing:**
- Set `FLEXPAY_ENVIRONMENT=sandbox`
- Enable `FLEXPAY_SANDBOX_AUTO_SUCCESS=True`
- Payments complete automatically

---

## [LOCK] Authentication & OTP

**Flow:**
1. User calls `POST /api/mobile/auth/login` with phone & password
2. System sends OTP via SMS (Twilio)
3. User calls `POST /api/mobile/auth/verify-otp` with OTP
4. System returns JWT tokens (access + refresh)

**For Development:**
- Set `BYPASS_OTP=True` to skip SMS
- OTP is included in response for testing

**⚠️ PRODUCTION:** Always keep `BYPASS_OTP=False`

---

## [STATS] Cron Jobs (Production)

5 essential cron jobs configured:

1. **Task Queue Worker** - Every 5 min (processes async tasks)
2. **FlexPay Verification** - Every 10 min (checks payment status)
3. **Cleanup Notifications** - Daily at 3 AM (archive old data)
4. **Archive Data** - Every 48 hours (export reports)
5. **SOS Alert Monitor** - Every 30 min (emergency tracking)

See `CPANEL_PRODUCTION_SETUP.md` Section 6 for exact commands.

---

## [✎] Testing

### Run Tests
```bash
python manage.py test
python manage.py test users
pytest  # If using pytest
```

### Manual API Testing
- Use `/test.http` file with Postman or VS Code REST Client
- Update variables: `@baseUrl`, `@token`, `@userId`, etc.
- Execute requests to test each endpoint

### Test Data
```bash
python manage.py shell < seed_database_complete.py
```

---

## [FIND] Monitoring & Logs

**Log Locations:**
```
logs/
  ├── qcluster.log          # Task queue
  ├── verify_flexpay.log    # Payment verification
  ├── cleanup.log           # Cleanup tasks
  ├── archive.log           # Data archiving
  ├── sos.log               # Emergency alerts
  └── django.log            # Django errors
```

**Check Status:**
```bash
tail -f logs/qcluster.log
ps aux | grep "python.*manage.py"
redis-cli ping
```

---

## [BUG] Common Issues & Solutions

See `BACKEND_DOCUMENTATION.md` Section 13 for detailed troubleshooting:

- ❌ Django check fails → Missing variables/migrations
- ❌ OTP not sending → Check Twilio credentials
- ❌ Task queue not working → Check Redis connection
- ❌ FlexPay fails → Verify credentials & format
- ❌ Static files missing → Run collectstatic
- ❌ Out of memory → Reduce Q_CLUSTER workers

---

## [PKG] Project Structure

```
wewa_platform/
├── core/                          # Core utilities
├── users/                         # User management
├── rides/                         # Ride system
├── payments/                      # Payment processing
├── motorcycles/                   # Vehicle management
├── notifications/                 # Notifications & tasks
├── main/                          # Django configuration
├── BACKEND_DOCUMENTATION.md       # [DOCS] Complete backend guide
├── CPANEL_PRODUCTION_SETUP.md     # [DEPLOY] Deployment guide
├── test.http                      # [TEST] API tests
├── seed_database_complete.py      # [SEED] Test data
├── requirements.txt               # Dependencies
├── manage.py                      # Django CLI
└── .env.example                   # Environment template
```

---

## [TARGET] Next Steps

1. **Understand Architecture**
   - Read `BACKEND_DOCUMENTATION.md` sections 1-3

2. **Setup Development**
   - Follow Quick Start → For Development

3. **Test APIs**
   - Generate test data: `seed_database_complete.py`
   - Use `/test.http` to test endpoints

4. **Deploy to Production**
   - Read `CPANEL_PRODUCTION_SETUP.md` completely
   - Follow deployment checklist

5. **Monitor & Maintain**
   - Review logging & monitoring section
   - Setup backups & maintenance tasks

---

## [LINK] Additional Resources

- **Django Docs:** https://docs.djangoproject.com/
- **Django REST Framework:** https://www.django-rest-framework.org/
- **Django-Q:** https://django-q.readthedocs.io/
- **FlexPay API:** https://flexpay.cd/docs/
- **Twilio SMS:** https://www.twilio.com/docs/sms/

---

## [USER] Support

**Issues or Questions?**
1. Check documentation sections
2. Review troubleshooting guide
3. Check log files for errors
4. Contact development team

**Repository:** https://github.com/Code-Growth-Alive/wewa_platform

---

## [LIST] Documentation Files Reference

| File | Purpose | Length | Read Time |
|------|---------|--------|-----------|
| **BACKEND_DOCUMENTATION.md** | Complete backend reference | 500+ lines | 30-45 min |
| **CPANEL_PRODUCTION_SETUP.md** | Deployment guide | 400+ lines | 20-30 min |
| **test.http** | API test collection | 500+ lines | Reference |
| **seed_database_complete.py** | Test data generator | 510 lines | Reference |

---

**Created:** 2024-05-29  
**Status:** [✓] Production Ready  
**Maintained By:** Code-Growth-Alive Team
