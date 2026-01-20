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
  "yango_base_fare": "3100.00",
  "yango_price_per_km": "705.00",
  "yango_price_per_min": "150.00",
  "surge_cap_multiplier": "1.15",
  "fuel_cost_per_km": "70.00",
  "time_cost_per_min": "21.00",
  "average_speed_kmh": "25.00",
  "is_active": true
}
```

#### List All Pricing Configurations (Admin)
```http
GET /api/pricing-configs/
```

#### Create Pricing Configuration (Admin)
```http
POST /api/pricing-configs/
```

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
