# WEWA Platform API v3 Documentation

## 🎯 Overview

The WEWA Platform API v3 introduces a **separated documentation structure** for better organization and clarity:

- **Mobile API**: Optimized endpoints for iOS/Android applications
- **Web/Admin API**: Full-featured REST API for web dashboards and admin panels
- **Combined API**: Access to all endpoints in one place

All v3 endpoints include **enhanced data** with complete information about drivers, customers, motorcycles, owners, and detailed statistics.

---

## 📚 Documentation URLs

### Production URLs

| Documentation Type | URL | Description |
|-------------------|-----|-------------|
| **Mobile API** | `/api/v3/mobile/docs/` | Swagger UI for mobile endpoints |
| **Web/Admin API** | `/api/v3/web/docs/` | Swagger UI for web/admin endpoints |
| **Combined API** | `/api/v3/docs/` | All endpoints in one documentation |
| **Mobile ReDoc** | `/api/v3/mobile/redoc/` | Alternative mobile documentation |
| **Web ReDoc** | `/api/v3/web/redoc/` | Alternative web documentation |

### Local Development URLs

When running locally on `http://localhost:8000`:

- Mobile Docs: http://localhost:8000/api/v3/mobile/docs/
- Web Docs: http://localhost:8000/api/v3/web/docs/
- Combined Docs: http://localhost:8000/api/v3/docs/

---

## 🔄 API Versions

### Version 3.0.0 (Current)

**Release Date**: February 2026

**Key Features**:
- ✅ Separated mobile and web documentation
- ✅ Enhanced serializers with complete data
- ✅ Motorcycle and owner information in ride responses
- ✅ Customer photos and ratings in driver views
- ✅ Optimized database queries (prevents N+1 problems)
- ✅ Backward compatible with v2

**Breaking Changes**: None - fully backward compatible

### Version 2.0.0 (Legacy)

Legacy endpoints remain available for backward compatibility:
- Legacy Docs: `/api/docs/`
- Legacy Endpoints: `/api/mobile/`, `/api/auth/`, etc.

---

## 📱 Mobile API Endpoints

Base URL: `/api/v3/mobile/`

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login with password (get OTP)
- `POST /auth/verify-otp` - Verify OTP and complete login
- `POST /auth/forgot-password` - Request password reset OTP
- `POST /auth/reset-password` - Reset password with OTP
- `POST /auth/logout` - Logout and blacklist token

### Passenger/Customer
- `GET /passengers/me` - Get customer profile
- `PUT /passengers/me` - Update customer profile
- `POST /passengers/upload-photo` - Upload profile photo
- `GET /passengers/activities` - Get ride/delivery history
- `GET /passengers/statistics` - Get customer statistics
- `POST /passengers/emergency-alert` - Create SOS alert
- `POST /passengers/report-problem` - Report a problem

### Driver
- `GET /drivers/me` - Get driver profile
- `PUT /drivers/me/update` - Update driver profile
- `POST /drivers/upload-documents` - Upload driver documents
- `POST /drivers/toggle-availability` - Go online/offline
- `GET /drivers/requests` - Get pending ride requests
- `POST /drivers/accept-ride` - Accept a ride request
- `POST /drivers/reject-ride` - Reject a ride request
- `POST /drivers/confirm-code` - Confirm pickup/dropoff code
- `GET /drivers/activities` - Get driver activity history
- `GET /drivers/revenues` - Get driver revenue summary

### Rides
- `POST /rides/create` - Create new ride request
- `GET /rides/{ride_id}` - Get ride details
- `POST /rides/cancel` - Cancel a ride
- `POST /rides/start` - Start a ride (driver)
- `POST /rides/complete` - Complete a ride (driver)
- `GET /rides/history` - Get completed/cancelled rides
- `GET /rides/active` - Get active rides

### Location Tracking
- `POST /location/update` - Update driver location
- `GET /location/driver/{driver_id}` - Get driver location
- `GET /location/ride/{ride_id}` - Get ride tracking info

### Finance
- `GET /finance/driver/daily` - Driver daily earnings
- `GET /finance/driver/weekly` - Driver weekly earnings
- `GET /finance/driver/monthly` - Driver monthly earnings
- `GET /finance/platform/total` - Platform total revenue
- `GET /finance/platform/daily` - Platform daily revenue

### Admin (Mobile)
- `GET /admin/drivers` - List all drivers
- `POST /admin/drivers/{id}/validate` - Validate driver
- `POST /admin/drivers/{id}/suspend` - Suspend driver
- `GET /admin/rides` - List all rides
- `GET /admin/statistics` - Platform statistics
- `GET /admin/settings/pricing` - Get pricing config
- `PUT /admin/settings/pricing` - Update pricing config
- `GET /admin/settings/commission` - Get commission config
- `PUT /admin/settings/commission` - Update commission config

---

## 🌐 Web/Admin API Endpoints

Base URL: `/api/v3/`

### Authentication
- `POST /auth/register/` - Register new user
- `POST /auth/login/` - Login
- `POST /auth/logout/` - Logout
- `POST /auth/token/refresh/` - Refresh JWT token
- `POST /auth/change-password/` - Change password
- `POST /auth/forgot-password/` - Request password reset
- `POST /auth/verify-otp/` - Verify OTP
- `POST /auth/reset-password/` - Reset password

### Profile Management
- `GET /profile/` - Get my profile
- `PUT /profile/` - Update my profile
- `GET /profile/notifications/` - Get my notifications
- `GET /profile/sos-alerts/` - Get my SOS alerts
- `GET /profile/messages/` - Get my messages
- `POST /profile/send-message/` - Send a message
- `POST /profile/trigger-sos/` - Trigger SOS alert

### Users (ViewSet)
- `GET /users/` - List users
- `POST /users/` - Create user
- `GET /users/{id}/` - Get user details
- `PUT /users/{id}/` - Update user
- `PATCH /users/{id}/` - Partial update user
- `DELETE /users/{id}/` - Delete user

### Rides (ViewSet)
- `GET /rides/` - List rides
- `POST /rides/` - Create ride
- `GET /rides/{id}/` - Get ride
- `PUT /rides/{id}/` - Update ride
- `PATCH /rides/{id}/` - Partial update ride
- `DELETE /rides/{id}/` - Delete ride

### Deliveries (ViewSet)
- `GET /deliveries/` - List deliveries
- `POST /deliveries/` - Create delivery
- `GET /deliveries/{id}/` - Get delivery
- `PUT /deliveries/{id}/` - Update delivery
- `PATCH /deliveries/{id}/` - Partial update delivery
- `DELETE /deliveries/{id}/` - Delete delivery

### Motorcycles (ViewSet)
- `GET /motorcycles/` - List motorcycles
- `POST /motorcycles/` - Create motorcycle
- `GET /motorcycles/{id}/` - Get motorcycle
- `PUT /motorcycles/{id}/` - Update motorcycle
- `DELETE /motorcycles/{id}/` - Delete motorcycle

### Fleet Management (ViewSet)
- `GET /fleet/` - List fleet
- Custom actions for fleet management

### Maintenance (ViewSet)
- `GET /maintenance/` - List maintenance records
- `POST /maintenance/` - Create maintenance record
- `GET /maintenance/{id}/` - Get maintenance record
- `PUT /maintenance/{id}/` - Update maintenance record

### Payments (ViewSet)
- `GET /payments/` - List payments
- `POST /payments/` - Create payment
- `GET /payments/{id}/` - Get payment
- `PUT /payments/{id}/` - Update payment

### Revenue (ViewSet)
- `GET /revenues/` - List revenue records
- `GET /revenues/{id}/` - Get revenue record

### Pricing (ViewSet)
- `GET /pricing/` - List pricing rules
- `POST /pricing/` - Create pricing rule
- `GET /pricing/{id}/` - Get pricing rule
- `PUT /pricing/{id}/` - Update pricing rule

### Notifications (ViewSet)
- `GET /notifications/` - List notifications
- `POST /notifications/` - Create notification
- `GET /notifications/{id}/` - Get notification
- `PATCH /notifications/{id}/` - Mark as read

### Messages (ViewSet)
- `GET /messages/` - List messages
- `POST /messages/` - Send message
- `GET /messages/{id}/` - Get message

### SOS (ViewSet)
- `GET /sos/` - List SOS alerts
- `POST /sos/` - Create SOS alert
- `GET /sos/{id}/` - Get SOS alert
- `PATCH /sos/{id}/` - Update SOS alert status

### History (Audit Trail)
- `GET /history/users/` - User history
- `GET /history/rides/` - Ride history
- `GET /history/motorcycles/` - Motorcycle history
- `GET /history/payments/` - Payment history

### Dashboard & Analytics
- `GET /dashboard/` - Dashboard summary
- `GET /analytics/` - Platform analytics
- `GET /health/` - Health check

---

## 🔐 Authentication

### Mobile Apps (Customers & Drivers)

**Two-step authentication with OTP**:

1. **Login with credentials**:
```http
POST /api/v3/mobile/auth/login
Content-Type: application/json

{
  "login": "username or phone",
  "password": "password123"
}
```

Response includes OTP:
```json
{
  "message": "Password verified. Use the OTP below for final verification.",
  "user_id": 123,
  "otp": "123456",
  "requires_otp": true,
  "expires_in": 600
}
```

2. **Verify OTP**:
```http
POST /api/v3/mobile/auth/verify-otp
Content-Type: application/json

{
  "identifier": "phone or email",
  "otp": "123456"
}
```

Response includes JWT tokens:
```json
{
  "message": "Login successful",
  "user": {...},
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### Web/Admin (Owners & Admins)

**Direct email/password authentication**:

```http
POST /api/v3/auth/login/
Content-Type: application/json

{
  "email": "admin@wewa.com",
  "password": "password123"
}
```

### Using JWT Tokens

Include the access token in request headers:

```http
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

### Token Refresh

When access token expires:

```http
POST /api/v3/auth/token/refresh/
Content-Type: application/json

{
  "refresh": "your_refresh_token"
}
```

---

## 📊 Enhanced Response Data (v3)

### What's New in v3?

All mobile endpoints now return **complete information** in single requests:

#### Ride Response Example

```json
{
  "id": 123,
  "status": "IN_PROGRESS",
  
  "customer": 45,
  "customer_name": "John Doe",
  "customer_phone": "+243970075385",
  "customer_email": "john@example.com",
  "customer_photo": "http://example.com/media/customers/photos/john.jpg",
  "customer_rating": "4.85",
  
  "driver": 67,
  "driver_name": "Driver Mike",
  "driver_phone": "+243970137369",
  "driver_email": "mike@example.com",
  "driver_photo": "http://example.com/media/drivers/photos/mike.jpg",
  "driver_rating": "4.92",
  
  "motorcycle": {
    "brand": "Honda",
    "color": "Red",
    "plate_number": "AB-1234",
    "is_self_owned": false
  },
  
  "owner": {
    "id": 12,
    "name": "Fleet Owner LLC",
    "phone": "+243970000000",
    "email": "owner@fleet.com",
    "company_name": "Fleet Owner LLC"
  },
  
  "pickup_location": {
    "latitude": "-4.321",
    "longitude": "15.307",
    "address": "Avenue de la Paix, Kinshasa"
  },
  
  "destination": {
    "latitude": "-4.331",
    "longitude": "15.317",
    "address": "Boulevard du 30 Juin, Kinshasa"
  },
  
  "estimated_price": "5000.00",
  "final_price": null,
  "distance": "2.45",
  "created_at": "2026-02-23T10:30:00Z"
}
```

---

## 🔧 Migration Guide

### From v2 to v3

**Good News**: v3 is **100% backward compatible**!

You can migrate gradually:

1. **Continue using v2 endpoints** - they still work
2. **Test v3 endpoints** - use the new documentation
3. **Update mobile apps** - benefit from enhanced data
4. **Deprecate v2** - when ready (recommended timeline: 6 months)

### Key Differences

| Feature | v2 | v3 |
|---------|----|----|
| Documentation | Single docs | Separated mobile/web docs |
| Base URL | `/api/mobile/` | `/api/v3/mobile/` |
| Response Data | Basic fields | Complete info (driver, customer, motorcycle, owner) |
| Photos | Not included | Full URLs included |
| Motorcycle Info | Not included | Complete details |
| Owner Info | Not included | Complete details |

---

## 🧪 Testing

### Testing Mobile Endpoints

Use the test file provided:
- `test_mobile.http` - HTTP requests for testing mobile endpoints

### Testing Web Endpoints

Access the Swagger UI:
- http://localhost:8000/api/v3/web/docs/

---

## 📝 Notes

### Important Considerations

1. **No Breaking Changes**: All v2 endpoints remain functional
2. **Enhanced Data**: v3 returns more information per request
3. **Performance**: Optimized queries prevent N+1 database problems
4. **Field Names**: No field names changed - only added new fields
5. **Models**: No database changes required

### Backward Compatibility

Legacy endpoints are maintained:
- `/api/mobile/*` → Maps to v3 mobile endpoints
- `/api/auth/*` → Maps to v3 auth endpoints
- `/api/*` → Maps to v3 web endpoints

---

## 🚀 Quick Start

### For Mobile Developers

1. Access mobile documentation: http://localhost:8000/api/v3/mobile/docs/
2. Implement authentication flow (login → OTP → verify)
3. Use enhanced endpoints for rides, profiles, activities
4. Benefit from complete data in responses

### For Web/Admin Developers

1. Access web documentation: http://localhost:8000/api/v3/web/docs/
2. Use ViewSet endpoints for full CRUD operations
3. Access dashboard and analytics endpoints
4. Manage users, rides, fleet, and revenue

### For API Consumers

1. Choose your endpoint category (mobile or web)
2. Authenticate using appropriate method
3. Use JWT tokens in Authorization header
4. Enjoy comprehensive API responses

---

## 📞 Support

For questions or issues:
- Check the Swagger UI documentation
- Review this guide
- Contact the development team

**API Version**: 3.0.0  
**Last Updated**: February 23, 2026
