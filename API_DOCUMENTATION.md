# API Documentation - Wewa Platform

## Base URL
```
http://localhost:8000/api/
```

## Authentication
Most endpoints require JWT authentication. Include the token in the header:
```
Authorization: Bearer <your_token>
```

---

## Payment & Pricing Endpoints

### Pricing Configuration

#### Get Active Pricing Configuration
```http
GET /api/pricing-configs/active/
```
**Response:**
```json
{
  "id": 1,
  "name": "Configuration par défaut",
  "base_fare": "2000.00",
  "price_per_km": "500.00",
  "price_per_min": "100.00",
  "surge_cap_multiplier": "1.15",
  "fuel_cost_per_km": "70.00",
  "time_cost_per_min": "21.00",
  "average_speed_kmh": "25.00",
  "driver_revenue_percentage": "75.00",
  "owner_revenue_percentage": "15.00",
  "platform_revenue_percentage": "10.00",
  "is_active": true
}
```

**Note:** Les pourcentages de revenus déterminent comment les paiements sont répartis:
- `driver_revenue_percentage`: Pourcentage pour le chauffeur (défaut: 75%)
- `owner_revenue_percentage`: Pourcentage pour le propriétaire du véhicule (défaut: 15%)
- `platform_revenue_percentage`: Commission de la plateforme (défaut: 10%)
- Total doit être 100%

#### List All Pricing Configurations (Admin)
```http
GET /api/pricing-configs/
```

#### Create Pricing Configuration (Admin)
```http
POST /api/pricing-configs/
```

**Request Body:**
```json
{
  "name": "Configuration Premium",
  "base_fare": 2500.00,
  "price_per_km": 550.00,
  "price_per_min": 120.00,
  "surge_cap_multiplier": 1.20,
  "fuel_cost_per_km": 75.00,
  "time_cost_per_min": 25.00,
  "average_speed_kmh": 22.00,
  "driver_revenue_percentage": 70.00,
  "owner_revenue_percentage": 20.00,
  "platform_revenue_percentage": 10.00,
  "is_active": false
}
```

**Note:** Assurez-vous que la somme des pourcentages de revenus = 100%

#### Update Pricing Configuration (Admin)
```http
PUT /api/pricing-configs/{id}/
PATCH /api/pricing-configs/{id}/
```

---

### Price Calculation

#### Calculate Price with Specific Parameters
```http
POST /api/pricing/calculate/
```
**Request Body:**
```json
{
  "distance_km": 10.5,
  "duration_min": 25,
  "traffic_condition": "normal",
  "demand_level": "normal",
  "ensure_beat_yango": true,
  "target_discount_pct": 3.0
}
```

**Parameters:**
- `distance_km` (required): Distance in kilometers (0.1-1000)
- `duration_min` (optional): Duration in minutes
- `traffic_condition`: `light`, `normal`, `moderate`, `heavy`, `peak`
- `demand_level`: `low`, `normal`, `medium`, `high`, `surge`
- `ensure_beat_yango` (default: true): Ensure price beats Yango
- `target_discount_pct` (default: 3.0): Target discount percentage vs Yango

**Response:**
```json
{
  "distance_km": 10.5,
  "duration_min": 25.2,
  "our_price": 13610,
  "surge_applied": false,
  "traffic_condition": "normal",
  "demand_level": "normal"
}
```

#### Calculate Price Automatically
```http
POST /api/pricing/calculate_auto/
```
**Request Body:**
```json
{
  "distance_km": 10.5,
  "duration_min": 25
}
```

Auto-detects traffic condition based on current time and uses default demand level.

**Response:**
```json
{
  "distance_km": 10.5,
  "duration_min": 25.2,
  "our_price": 13610,
  "surge_applied": false,
  "traffic_condition": "moderate",
  "demand_level": "normal"
}
```

---

### Payment Management

#### List Payments
```http
GET /api/payments/
```
Returns payments based on user role:
- **Customer**: Their own payments
- **Driver**: Payments for their rides/deliveries
- **Admin**: All payments

**Response:**
```json
[
  {
    "id": 1,
    "ride_id": 123,
    "delivery_id": null,
    "amount": "13610.00",
    "method": "MOBILE_MONEY",
    "status": "COMPLETED",
    "transaction_id": "TXN123456",
    "payment_date": "2026-01-20T10:30:00Z",
    "promotion_id": null,
    "discount_amount": "0.00",
    "created_at": "2026-01-20T10:30:00Z"
  }
]
```

#### Get Payment Details
```http
GET /api/payments/{id}/
```

#### Create Payment
```http
POST /api/payments/
```
**Request Body:**
```json
{
  "ride": 123,
  "amount": 13610.00,
  "method": "MOBILE_MONEY"
}
```

**Payment Methods:**
- `CASH`
- `MOBILE_MONEY`
- `CARD`
- `WALLET`

#### Process Payment
```http
POST /api/payments/{id}/process/
```

Changes payment status from PENDING to COMPLETED.

#### Payment Statistics
```http
GET /api/payments/stats/
```

**Response:**
```json
{
  "daily_total": "50000.00",
  "weekly_total": "300000.00",
  "monthly_total": "1200000.00",
  "period_start": "2026-01-20",
  "period_end": "2026-01-20"
}
```

---

### Revenue Management

#### List Revenues
```http
GET /api/revenues/
```
Returns revenues based on user role:
- **Driver**: Their own revenues
- **Owner**: Revenues from their vehicles
- **Admin**: All revenues

#### Get Revenue Details
```http
GET /api/revenues/{id}/
```

#### Revenue Statistics
```http
GET /api/revenues/stats/
```

**Response:**
```json
{
  "daily_total": "30000.00",
  "weekly_total": "180000.00",
  "monthly_total": "720000.00",
  "period_start": "2026-01-20",
  "period_end": "2026-01-20"
}
```

---

## Ride Endpoints

### Ride Management

#### List Rides
```http
GET /api/rides/
```
Returns rides based on user role:
- **Customer**: Their own rides
- **Driver**: Their assigned rides + available pending rides
- **Admin**: All rides

#### Create Ride (Customer)
```http
POST /api/rides/
```
**Request Body:**
```json
{
  "pickup_location": {
    "latitude": -4.321,
    "longitude": 15.307,
    "address": "Avenue de la Liberation"
  },
  "destination": {
    "latitude": -4.331,
    "longitude": 15.317,
    "address": "Gombe Centre"
  }
}
```

**Response:**
```json
{
  "id": 123,
  "customer": 1,
  "customer_email": "customer@example.com",
  "driver": null,
  "driver_email": null,
  "pickup_location": { ... },
  "destination": { ... },
  "estimated_price": "13610.00",
  "distance": "10.50",
  "status": "PENDING",
  "request_time": "2026-01-20T10:00:00Z"
}
```

#### Estimate Ride Price
```http
POST /api/rides/estimate_price/
```
**Request Body:**
```json
{
  "pickup_lat": -4.321,
  "pickup_lng": 15.307,
  "dest_lat": -4.331,
  "dest_lng": 15.317
}
```

**Response:**
```json
{
  "distance_km": 10.5,
  "estimated_price": 13610,
  "estimated_duration_min": 25.2,
  "surge_applied": false,
  "traffic_condition": "normal"
}
```

#### Accept Ride (Driver)
```http
POST /api/rides/{id}/accept/
```

#### Start Ride (Driver)
```http
POST /api/rides/{id}/start/
```

#### Complete Ride (Driver)
```http
POST /api/rides/{id}/complete/
```

**Response:**
```json
{
  "message": "Course terminée",
  "ride": { ... },
  "payment_id": 456,
  "amount": "13610.00"
}
```

A payment is automatically created when ride completes.

#### Cancel Ride
```http
POST /api/rides/{id}/cancel/
```
**Request Body:**
```json
{
  "reason": "Customer not available"
}
```

---

## Delivery Endpoints

### Delivery Management

#### List Deliveries
```http
GET /api/deliveries/
```

#### Create Delivery (Customer)
```http
POST /api/deliveries/
```
**Request Body:**
```json
{
  "pickup_point": {
    "latitude": -4.321,
    "longitude": 15.307,
    "address": "Restaurant ABC"
  },
  "delivery_point": {
    "latitude": -4.331,
    "longitude": 15.317,
    "address": "Office XYZ"
  },
  "package_description": "Documents",
  "recipient_name": "John Doe",
  "recipient_phone": "+243999999999"
}
```

#### Accept Delivery (Driver)
```http
POST /api/deliveries/{id}/accept/
```

#### Pickup Delivery (Driver)
```http
POST /api/deliveries/{id}/pickup/
```

#### Complete Delivery (Driver)
```http
POST /api/deliveries/{id}/complete/
```

---

## Status Codes

- `200 OK` - Request succeeded
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication required
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Pricing Model

### Traffic Conditions
- **light**: 1.0x multiplier (early morning, night)
- **normal**: 1.15x multiplier (mid-day)
- **moderate**: 1.25x multiplier (mid-morning, evening)
- **heavy**: 1.35x multiplier (lunch time, pre-rush)
- **peak**: 1.45x multiplier (rush hours 7-9AM, 5-8PM)

### Demand Levels
- **low**: 1.0x multiplier
- **normal**: 1.05x multiplier
- **medium**: 1.15x multiplier
- **high**: 1.25x multiplier
- **surge**: 1.40x multiplier

### Business Model
- **Normal conditions**: Always beat Yango prices (1-6% cheaper)
- **Peak/High demand**: Can charge up to +15% vs Yango (speed advantage)
- **Surge cap**: Never exceed Yango by more than 15%
- **Minimum margin**: Always maintain at least 5% profit margin

---

## Swagger Documentation

Interactive API documentation available at:
```
http://localhost:8000/api/docs/
```

OpenAPI schema available at:
```
http://localhost:8000/api/schema/
```

---

## Notification Endpoints

### List Notifications
```http
GET /api/notifications/
Authorization: Bearer {token}
```

### Get Notification Details
```http
GET /api/notifications/{id}/
```

### Mark Notification as Read
```http
POST /api/notifications/{id}/mark_read/
```

### Mark All Notifications as Read
```http
POST /api/notifications/mark_all_read/
```

### Get Unread Notifications
```http
GET /api/notifications/unread/
```

**Response:**
```json
{
  "count": 5,
  "notifications": [...]
}
```

### Notification Statistics
```http
GET /api/notifications/stats/
```

**Response:**
```json
{
  "total": 50,
  "unread": 5,
  "read": 45,
  "by_type": [
    {"type": "RIDE_ACCEPTED", "count": 10},
    {"type": "PAYMENT", "count": 8}
  ]
}
```

---

## Messaging Endpoints

### List Messages
```http
GET /api/messages/
```

### Send Message
```http
POST /api/messages/
```
**Request Body:**
```json
{
  "recipient": 2,
  "content": "Bonjour, je suis en route",
  "ride": 123
}
```

### Mark Message as Read
```http
POST /api/messages/{id}/mark_read/
```

### Get Conversations List
```http
GET /api/messages/conversations/
```

**Response:**
```json
[
  {
    "other_user": {...},
    "last_message": {...},
    "unread_count": 3
  }
]
```

### Get Conversation with Specific User
```http
GET /api/messages/conversation_with/?user_id=2
```

---

## SOS Endpoints

### List SOS Alerts
```http
GET /api/sos/
```

### Trigger SOS Alert
```http
POST /api/sos/
```
**Request Body:**
```json
{
  "latitude": -4.321,
  "longitude": 15.307,
  "address": "Avenue de la Liberation",
  "description": "Accident",
  "ride": 123
}
```

### Resolve SOS (Admin Only)
```http
POST /api/sos/{id}/resolve/
```
**Request Body:**
```json
{
  "notes": "Police notified, situation resolved"
}
```

### Mark as False Alarm
```http
POST /api/sos/{id}/false_alarm/
```

### Get Active SOS Alerts (Admin)
```http
GET /api/sos/active/
```

---

## Rating Endpoints

### List Ratings
```http
GET /api/ratings/
```

### Create Rating
```http
POST /api/ratings/
```
**Request Body:**
```json
{
  "rated": 5,
  "score": 5,
  "comment": "Excellent service!",
  "punctuality": 5,
  "courtesy": 5,
  "safety": 5,
  "vehicle_condition": 4,
  "ride": 123
}
```

### Get My Ratings Received
```http
GET /api/ratings/my_ratings/
```

### Get Rating Statistics
```http
GET /api/ratings/stats/?user_id=5
```

**Response:**
```json
{
  "average_rating": 4.5,
  "total_ratings": 120,
  "five_star": 80,
  "four_star": 30,
  "three_star": 8,
  "two_star": 2,
  "one_star": 0,
  "recent_ratings": [...]
}
```

---

## Rating Criteria

All criteria are rated from 1-5:
- **Punctuality**: Respect des horaires
- **Courtesy**: Amabilité et politesse
- **Safety**: Conduite sécuritaire
- **Vehicle Condition**: Propreté et état du véhicule

