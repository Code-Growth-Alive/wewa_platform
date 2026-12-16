# WEWA Platform — Backend API

Django REST backend for **WEWA**, a motorcycle ride-hailing and delivery platform. It serves two API surfaces: a **mobile API** for passengers, drivers and admins, and a **web API** for the admin and fleet-owner consoles.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-A30000)
![JWT](https://img.shields.io/badge/Auth-JWT-000000?logo=jsonwebtokens)
![Django-Q2](https://img.shields.io/badge/Tasks-Django--Q2%20%7C%20Celery-37814A)
![Redis](https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white)
![Twilio](https://img.shields.io/badge/SMS-Twilio-F22F46?logo=twilio&logoColor=white)
![FlexPay](https://img.shields.io/badge/Payments-FlexPay-0A66C2)

## Features

- **Accounts for four roles** — customers (passengers), drivers, fleet owners and admins, with phone or email login, JWT auth, token blacklist on logout and OTP verification by SMS (Twilio).
- **Rides** — request, accept/reject, driver-arrived, start with a confirmation code, complete, cancel; active ride and ride history.
- **Deliveries** — create and track parcel deliveries through their lifecycle.
- **Real-time location** — driver location updates, nearby drivers search, ride tracking.
- **Pricing engine** — fare estimate with configurable pricing and commission (`PricingConfig`).
- **Payments** — cash and mobile-money payments through **FlexPay**, payment confirmation, revenues and platform finance reports (daily / weekly / monthly).
- **Fleet management** — owners manage motorcycles and maintenance, and handle driver affiliation requests.
- **Notifications & safety** — in-app notifications, messages, SOS alerts, ratings and "cotations".
- **Admin tools** — driver verification, statistics, pricing and commission settings, dashboard and analytics, data archive exports.
- **Audit history** of core models with `django-simple-history`.
- **Background jobs** with Django-Q2 (cron-friendly `run_qcluster.sh` for cPanel) and Celery tasks for FlexPay.
- **OpenAPI docs** generated with drf-spectacular, split into mobile, web and combined schemas.

## Architecture

| App | Models | Responsibility |
|---|---|---|
| `main/` | — | Settings, root URLs, web URLs, Celery app, OpenAPI schema split |
| `users/` | `User`, `Customer`, `Driver`, `Owner`, `OwnerDriverRelation`, `Admin` | Accounts, auth, OTP, profiles, affiliations, tracking, mobile URL router |
| `rides/` | `Ride`, `Delivery` | Ride and delivery lifecycle |
| `payments/` | `PricingConfig`, `Payment`, `Revenue` | Pricing engine, FlexPay gateway, finance |
| `motorcycles/` | `Motorcycle`, `Maintenance` | Fleet and maintenance |
| `notifications/` | `Notification`, `Message`, `SOS`, `Rating` | Notifications, messaging, SOS, ratings |
| `core/` | `Location`, `Promotion` | Shared models, history views, archive exports |
| `deploy/systemd/` | — | systemd units for Celery worker, beat and Flower |
| `DOCS/`, `specs_v2/` | — | Deployment guide, API route documentation, specs |
| `TESTS/` | — | `.http` request collections and FlexPay test script |

## API

| Prefix | Audience | Examples |
|---|---|---|
| `/api/mobile/` | Mobile apps | `auth/register`, `auth/login`, `auth/verify-otp`, `passengers/me`, `drivers/me`, `drivers/requests`, `drivers/accept-ride`, `rides/create`, `rides/start`, `rides/complete`, `rides/history`, `deliveries/create`, `pricing/estimate`, `payments/pay`, `payments/confirm`, `notifications`, `location/update`, `drivers/nearby`, `finance/driver/daily`, `admin/statistics`, `admin/settings/pricing` |
| `/api/` | Web consoles | `auth/login/`, `auth/token/refresh/`, `profile/`, `driver/motorcycle/`, `owner/affiliations/`, `payments/create`, `finance/revenues`, `deliveries/create`, `archives/generate`, `dashboard/`, `analytics/`, `health/` |

| Docs | Mobile | Web | Combined |
|---|---|---|---|
| Swagger UI | `/api/mobile/docs/` | `/api/web/docs/` | `/api/docs/` (also `/`) |
| ReDoc | `/api/mobile/redoc/` | `/api/web/redoc/` | `/api/redoc/` |
| Schema | `/api/mobile/schema/` | `/api/web/schema/` | `/api/schema/` |

Detailed route documentation: [`DOCS/MOBILE_API_ROUTES_DOCUMENTATION.txt`](DOCS/MOBILE_API_ROUTES_DOCUMENTATION.txt) and [`DOCS/DOCS.md`](DOCS/DOCS.md).

## Getting started

```bash
git clone https://github.com/Code-Growth-Alive/wewa_platform.git
cd wewa_platform
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then fill in the values
```

Settings are read with `python-decouple` from `.env` or the environment:

| Variable | Purpose |
|---|---|
| `SECRET_KEY`, `DEBUG` | Django core settings |
| `GOOGLE_MAPS_API_KEY` | Google Maps (distance / geocoding) |
| `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`, `REDIS_DB` | Redis for Django-Q / Celery |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `BYPASS_OTP`, `SMS_NOTIFICATION_TYPES` | SMS / OTP |
| `FLEXPAY_API_TOKEN`, `FLEXPAY_MERCHANT_ID`, `FLEXPAY_MERCHANT_KEY`, `FLEXPAY_ENVIRONMENT`, `FLEXPAY_SANDBOX_AUTO_SUCCESS`, `FLEXPAY_CALLBACK_URL` | FlexPay payments |
| `SITE_URL`, `PAYMENT_GATEWAY` | Callback base URL and gateway selection |

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver          # http://127.0.0.1:8000/ → Swagger UI
python manage.py qcluster           # background tasks (separate terminal)
```

Test data can be loaded with `python seed_database.py` (local databases only).

## Deployment

The project targets cPanel (Passenger, `passenger_wsgi.py`) with Django-Q run from cron via `run_qcluster.sh`, and also ships systemd units for Celery in `deploy/systemd/`. See [`DOCS/CPANEL_PRODUCTION_SETUP.md`](DOCS/CPANEL_PRODUCTION_SETUP.md). Full project documentation: [`Documentation_WEWA.md`](Documentation_WEWA.md).

## License

Proprietary — © Code Growth Alive. All rights reserved.
