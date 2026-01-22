# Wewa Platform

A comprehensive ride-hailing and delivery platform with intelligent pricing, real-time notifications, and driver management.

## Features

- **Ride Management**: Book rides, track drivers, real-time updates
- **Delivery Service**: Package delivery with tracking
- **Smart Pricing**: Dynamic pricing engine that beats competitors by 1-6%
- **Payment Processing**: Multiple payment methods (Cash, Mobile Money, Card, Wallet)
- **Notifications**: Real-time push notifications via FCM and email
- **Peer-to-Peer Messaging**: In-app messaging between customers and drivers
- **SOS System**: Emergency alert system for safety
- **Rating System**: Multi-criteria rating for service quality
- **Admin Dashboard**: Complete management interface

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL (production) or SQLite (development)
- Redis (for Celery/async tasks)

### Installation

```bash
# Clone the repository
cd wewa_platform

# Create virtual environment
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
cd backend
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

### Configuration

Create a `.env` file in the `backend` directory:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3

# Email settings (optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# FCM settings (optional)
FCM_SERVER_KEY=your-fcm-server-key
```

## Deployment

### cPanel Deployment (Current Setup)

The platform is currently configured for cPanel hosting with:
- **Shared Python environment** (`~/env`) used across all projects
- **SQLite database** for testing and development
- **Redis app** managed via cPanel
- **Passenger WSGI** for serving the application

Simply run the deployment script:

```bash
./deploy.sh
```

This will:
1. Pull latest code from Git
2. Install dependencies to shared environment
3. Run migrations on SQLite database
4. Collect static files
5. Restart application via Passenger

### Migration to Customer Server

When moving to the customer's server, you'll migrate to:
- **PostgreSQL** database
- **Dedicated Redis** instance
- Update `.env` with production database credentials

### Manual deployment with Passenger

The `passenger_wsgi.py` file is configured for cPanel/Passenger deployment.

## API Documentation

Complete API documentation is available in [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

Interactive API docs (Swagger):
- Development: `http://localhost:8000/api/docs/`
- OpenAPI Schema: `http://localhost:8000/api/schema/`

## Project Structure

```
wewa_platform/
├── backend/
│   ├── core/           # Core app (history tracking)
│   ├── users/          # User management and authentication
│   ├── rides/          # Ride booking and management
│   ├── motorcycles/    # Vehicle management
│   ├── payments/       # Payment processing and pricing
│   ├── notifications/  # Push notifications and messaging
│   └── main/           # Project settings
├── API_DOCUMENTATION.md
├── requirements.txt
└── deploy.sh
```

## Technology Stack

- **Backend**: Django 5.1.5, Django REST Framework
- **Database**: SQLite (testing), PostgreSQL (production)
- **Async Tasks**: Celery + Redis (via cPanel App)
- **Authentication**: JWT (Simple JWT)
- **Notifications**: Firebase Cloud Messaging (FCM)
- **API Documentation**: drf-spectacular (OpenAPI 3.0)
- **Server**: Passenger WSGI (cPanel)

## License

See [LICENSE](LICENSE) file for details.
