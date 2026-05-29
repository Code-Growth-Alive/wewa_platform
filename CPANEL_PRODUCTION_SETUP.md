# WEWA Platform - cPanel Production Deployment Guide

**Last Updated:** 2024-05-29  
**Environment:** cPanel/Shared Hosting  
**Django Version:** 3.2+  
**Python Version:** 3.8+

---

## Table of Contents

1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Server Preparation](#server-preparation)
3. [Application Setup](#application-setup)
4. [Database Configuration](#database-configuration)
5. [Static & Media Files](#static--media-files)
6. [Cron Jobs Setup](#cron-jobs-setup)
7. [SSL/HTTPS Configuration](#sslhttps-configuration)
8. [Production Settings](#production-settings)
9. [Monitoring & Maintenance](#monitoring--maintenance)
10. [Troubleshooting](#troubleshooting)

---

## Pre-Deployment Checklist

### Before You Start

- [ ] Domain name registered and pointing to cPanel server
- [ ] SSH access credentials ready
- [ ] cPanel admin access credentials
- [ ] All environment variables documented
- [ ] Database backup strategy planned
- [ ] SSL certificate ready (or auto-generate via AutoSSL)
- [ ] Backup of current production (if migration)

### Verify Server Specifications

```bash
# SSH to server
ssh user@yourdomain.com

# Check Python version
python3 --version  # Should be 3.8 or higher

# Check Redis availability
redis-cli ping  # Should return PONG

# Check disk space
df -h  # Ensure sufficient space

# Check available memory
free -h
```

---

## Server Preparation

### 1. Access cPanel

```
URL: https://yourdomain.com:2083
Username: cPanel username
Password: cPanel password
```

### 2. Setup SSH Access

From cPanel:
1. Go to **Advanced → SSH Access**
2. Generate or import your SSH key
3. Note your SSH command

### 3. Create Application Directory

```bash
# SSH to server
ssh user@yourdomain.com

# Navigate to web root
cd public_html

# Create project directory
mkdir -p wewa_platform
cd wewa_platform
```

### 4. Install Python Virtual Environment

```bash
# Check available Python versions
ls /opt/rh/rh-python*/root/usr/bin/python* 2>/dev/null

# Use the latest available (e.g., python3.11)
/opt/rh/rh-python38/root/usr/bin/python3 -m venv env

# Activate virtual environment
source env/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel
```

---

## Application Setup

### 1. Clone Repository

```bash
git clone https://github.com/Code-Growth-Alive/wewa_platform.git .
```

### 2. Install Dependencies

```bash
# Make sure venv is activated
source env/bin/activate

# Install from requirements.txt
pip install -r requirements.txt

# Verify installation
pip list | grep -E "Django|djangorestframework|django-q"
```

### 3. Create .env File

```bash
# Create .env from template
cp .env.example .env

# Edit with production values
nano .env
```

**Production .env Template:**

```env
# Django Core
DEBUG=False
SECRET_KEY=your-secret-key-generate-new-one-for-production
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True

# Database (PostgreSQL recommended for production)
DATABASE_URL=postgresql://username:password@localhost:5432/wewa_db

# Or SQLite (for smaller deployments)
# DATABASE_URL=sqlite:///db.sqlite3

# Authentication
JWT_SECRET_KEY=your-jwt-secret-key
BYPASS_OTP=False

# SMS / OTP
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=+1234567890

# Payment Gateway
FLEXPAY_API_TOKEN=your-production-token
FLEXPAY_MERCHANT_ID=your-merchant-id
FLEXPAY_MERCHANT_KEY=your-merchant-key
SITE_URL=https://yourdomain.com
PAYMENT_GATEWAY=flexpay
FLEXPAY_ENVIRONMENT=production
FLEXPAY_SANDBOX_AUTO_SUCCESS=False

# Redis
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Email (for notifications)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=your-api-key

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# AWS S3 (optional - for file storage)
USE_S3=False
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=us-east-1
```

### 4. Generate Secret Key

```bash
python manage.py shell
>>> from django.core.management.utils import get_random_secret_key
>>> print(get_random_secret_key())
>>> exit()

# Copy output to .env as SECRET_KEY
```

---

## Database Configuration

### Option A: SQLite (Simple, for smaller projects)

```bash
# Database is automatically created
python manage.py migrate
```

### Option B: PostgreSQL (Recommended for production)

```bash
# Via cPanel (if available)
# Or access from terminal if already configured

# Create database user and database
psql -U postgres
CREATE DATABASE wewa_db;
CREATE USER wewa_user WITH PASSWORD 'strong_password';
ALTER ROLE wewa_user SET client_encoding TO 'utf8';
ALTER ROLE wewa_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE wewa_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE wewa_db TO wewa_user;
\q

# Update .env with database URL
DATABASE_URL=postgresql://wewa_user:strong_password@localhost:5432/wewa_db

# Run migrations
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
# Follow prompts to create admin account
```

---

## Static & Media Files

### 1. Create Directories

```bash
mkdir -p static media logs
chmod 755 static media logs
```

### 2. Collect Static Files

```bash
python manage.py collectstatic --noinput --clear
```

### 3. Configure .htaccess (if using Apache)

Create `.htaccess` in project root:

```apache
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule ^ passenger_wsgi.py [QSA,L]
</IfModule>

# Static files
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/jpeg "access plus 1 month"
  ExpiresByType image/gif "access plus 1 month"
  ExpiresByType image/png "access plus 1 month"
  ExpiresByType text/css "access plus 1 week"
  ExpiresByType application/javascript "access plus 1 week"
</IfModule>
```

### 4. Configure Media Serving

```bash
# Ensure media directory has proper permissions
chmod 755 media
chmod 755 media/customers
chmod 755 media/drivers
```

---

## Cron Jobs Setup

### 1. Access cPanel Cron Jobs

1. Login to cPanel
2. Navigate to: **Advanced → Cron Jobs**
3. Set Email to: your-email@yourdomain.com

### 2. Add Cron Jobs

#### Job 1: Task Queue Worker (Every 5 minutes)

```bash
*/5 * * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py qcluster >> /home/username/public_html/wewa_platform/logs/qcluster.log 2>&1
```

#### Job 2: Verify FlexPay Payments (Every 10 minutes)

```bash
*/10 * * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py verify_flexpay_payments >> /home/username/public_html/wewa_platform/logs/verify_flexpay.log 2>&1
```

#### Job 3: Cleanup Old Notifications (Daily at 3 AM)

```bash
0 3 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py cleanup_old_notifications >> /home/username/public_html/wewa_platform/logs/cleanup.log 2>&1
```

#### Job 4: Archive Data (Every 48 hours)

```bash
0 */48 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py archive_important_data >> /home/username/public_html/wewa_platform/logs/archive.log 2>&1
```

#### Job 5: Check Active SOS Alerts (Every 30 minutes)

```bash
*/30 * * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py check_active_sos_alerts >> /home/username/public_html/wewa_platform/logs/sos.log 2>&1
```

### 3. Verify Cron Jobs

After adding, you should see output in the specified log files:

```bash
tail -f /home/username/public_html/wewa_platform/logs/qcluster.log
tail -f /home/username/public_html/wewa_platform/logs/verify_flexpay.log
```

---

## SSL/HTTPS Configuration

### 1. Auto SSL (via cPanel)

1. Go to **SSL/TLS → AutoSSL**
2. Check if enabled for your domain
3. If not, enable and wait for certificate generation (up to 24 hours)

### 2. Manual SSL Configuration

If AutoSSL is unavailable:

1. Generate certificate via **Let's Encrypt** or purchase one
2. Upload to cPanel: **SSL/TLS → Upload SSL Certificate**
3. Install certificate for your domain

### 3. Force HTTPS Redirect

In your `main/settings.py` or `.env`:

```python
# HTTPS enforcement
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'",),
    'script-src': ("'self'", "'unsafe-inline'"),
    'style-src': ("'self'", "'unsafe-inline'"),
}
```

---

## Production Settings

### 1. Optimize main/settings.py

```python
# Production optimizations
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
DEBUG = False
TEMPLATE_DEBUG = False

# Security headers
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Cache configuration
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'wewa',
        'TIMEOUT': 3600,
    }
}

# Database connection pooling
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'connect_timeout': 10,
        },
    }
}

# Log errors to file
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/path/to/logs/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

### 2. Configure Logging

```bash
# Create logs directory
mkdir -p logs
chmod 755 logs

# Create log files
touch logs/django.log logs/qcluster.log logs/error.log
chmod 644 logs/*.log
```

---

## Monitoring & Maintenance

### 1. Check Application Status

```bash
# SSH to server
ssh user@yourdomain.com
cd public_html/wewa_platform
source env/bin/activate

# Run Django checks
python manage.py check

# Test database connection
python manage.py dbshell
\q

# Check dependencies
pip list
```

### 2. View Logs

```bash
# Django errors
tail -f logs/django.log

# Task queue logs
tail -f logs/qcluster.log

# Cron job logs
tail -f logs/verify_flexpay.log

# System errors
tail -f /var/log/cPanel/cron/user.log
```

### 3. Database Maintenance

```bash
# Backup database
python manage.py dumpdata > backup_$(date +%Y%m%d_%H%M%S).json

# Clean old sessions
python manage.py clearsessions

# Optimize database
python manage.py dbshell
VACUUM;
ANALYZE;
\q
```

### 4. Clear Cache

```bash
source env/bin/activate
python manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()
>>> exit()
```

### 5. Monitor Cron Execution

```bash
# Check if cron jobs are running
ps aux | grep "python.*manage.py"

# View cPanel cron execution log
tail -f /var/log/cPanel/cron.log
```

---

## Troubleshooting

### Issue 1: 500 Internal Server Error

**Check logs:**
```bash
tail -f logs/django.log
tail -f /var/log/cPanel/error_log
```

**Common causes:**
- Missing environment variables
- Database connection error
- Missing migrations

**Solution:**
```bash
source env/bin/activate
python manage.py migrate
python manage.py check
```

### Issue 2: Static Files Not Loading

```bash
# Recollect static files
python manage.py collectstatic --clear --noinput

# Check permissions
ls -la static/
chmod 755 static
chmod -R 755 static/*
```

### Issue 3: Cron Jobs Not Running

```bash
# Check cron log
grep "manage.py" /var/log/cPanel/cron.log

# Test cron command manually
/home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py qcluster

# Check if task queue is working
python manage.py shell
>>> from django_q.models import Task
>>> Task.objects.count()
```

### Issue 4: Database Locked (SQLite)

```bash
# Remove lock files
rm db.sqlite3-wal
rm db.sqlite3-shm

# Restart application
python manage.py migrate
```

### Issue 5: Out of Memory

**Solution:**
```bash
# Reduce worker count in settings.py
Q_CLUSTER = {
    'workers': 1,  # Reduce from default
    'timeout': 60,
}

# Monitor memory usage
free -h
ps aux --sort=-%mem | head -20
```

### Issue 6: Redis Connection Error

```bash
# Check Redis status
redis-cli ping  # Should return PONG

# If Redis not running, contact hosting provider
# Verify Redis configuration
redis-cli info server
```

---

## Backup Strategy

### 1. Database Backup (Daily)

```bash
# Add to cron job
0 2 * * * /home/username/public_html/wewa_platform/env/bin/python /home/username/public_html/wewa_platform/manage.py dumpdata > /home/username/backups/db_$(date +\%Y\%m\%d).json
```

### 2. File Backup

```bash
# Backup media and documents
0 3 * * * tar -czf /home/username/backups/media_$(date +%Y%m%d).tar.gz /home/username/public_html/wewa_platform/media/
```

### 3. Restore from Backup

```bash
# Restore database
python manage.py loaddata backup_20240529_120000.json

# Restore media files
tar -xzf media_20240529.tar.gz -C /
```

---

## Performance Optimization

### 1. Enable Gzip Compression

In `.htaccess`:
```apache
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/plain text/xml
  AddOutputFilterByType DEFLATE text/css text/javascript
  AddOutputFilterByType DEFLATE application/javascript application/json
</IfModule>
```

### 2. Database Query Optimization

```python
# Use select_related for foreign keys
rides = Ride.objects.select_related('customer', 'driver').all()

# Use prefetch_related for reverse relations
customers = Customer.objects.prefetch_related('rides').all()

# Use only() to limit fields
users = User.objects.only('id', 'phone', 'role')
```

### 3. Cache Frequently Accessed Data

```python
from django.views.decorators.cache import cache_page

@cache_page(60 * 5)  # Cache for 5 minutes
def get_nearby_drivers(request):
    ...
```

---

## Support & Escalation

**Contact Support If:**
- Redis is not available
- PostgreSQL not installed
- Python 3.8+ not available
- SSH access issues
- Email issues (Postfix/Sendmail)

**Information to Provide:**
- Error messages and logs
- Steps to reproduce
- Server specifications
- Domain name
- cPanel username

---

**Last Updated:** 2024-05-29  
**Version:** 1.0  
**Maintained By:** Code-Growth-Alive Team

For questions, visit: https://github.com/Code-Growth-Alive/wewa_platform
