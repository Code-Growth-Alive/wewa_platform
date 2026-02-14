# Manual Test Data Creation - Quick Guide

## 🎯 Purpose

Interactive script to create test data manually, giving you full control over what gets created.

## 🚀 How to Use

### Start the Interactive Script

```bash
cd backend
source ../env/bin/activate
python create_manual_test_data.py
```

## 📋 Menu Options

### 1. Create User
Create customers, drivers, owners, or admins with custom details:
- ✅ Set email, phone, password
- ✅ Choose role (Customer/Driver/Owner/Admin)
- ✅ Auto-creates appropriate profile
- ✅ Each account gets: `email / test1234` (default password)

**Example:**
```
Email: john@test.com
Phone: +243999111111
Password: test1234
Role: 1 (CUSTOMER)
```

### 2. Create Location
Add GPS locations for rides:
- ✅ Set address and coordinates
- ✅ Validates GPS bounds (-90 to 90 lat, -180 to 180 lon)
- ✅ Used for pickup and destination points

**Example:**
```
Address: Gombe Centre, Kinshasa
Latitude: -4.321
Longitude: 15.307
```

### 3. Create Motorcycle
Add motorcycles to fleet:
- ✅ Set plate number, brand, color
- ✅ Assign to owner
- ✅ Optionally assign driver
- ✅ Shows available/assigned status

**Example:**
```
Plate Number: KIN-001
Brand: Honda
Color: Rouge
Owner: owner@test.com
Driver: driver@test.com
```

### 4. Create Ride
Create test rides with full control:
- ✅ Select customer, driver
- ✅ Choose pickup and destination
- ✅ Set price, distance, status
- ✅ Optionally create payment if completed

**Statuses:**
- PENDING (no driver)
- ACCEPTED (driver assigned)
- IN_PROGRESS (ride started)
- COMPLETED (finished + payment)
- CANCELLED (cancelled by user)

### 5. Create Notification
Send test notifications:
- ✅ Select recipient user
- ✅ Set title and message
- ✅ Choose notification type
- ✅ Appears in user's notification list

### 6. Show Statistics
View database counts:
- 👥 Users, Customers, Drivers, Owners, Admins
- 🏍️ Motorcycles, Locations
- 🚗 Rides, Deliveries
- 💳 Payments, Notifications, Messages, Ratings

## 💡 Typical Test Flow

### Scenario 1: Test a Complete Ride

```bash
# 1. Create a customer
python create_manual_test_data.py
> 1 (Create User)
> Email: customer@test.com
> Role: 1 (CUSTOMER)

# 2. Create a driver
> 1 (Create User)
> Email: driver@test.com
> Role: 2 (DRIVER)

# 3. Create locations
> 2 (Create Location)
> Address: Liberté 6
> Latitude: -4.321
> Longitude: 15.307

> 2 (Create Location)
> Address: Gombe Centre
> Latitude: -4.331
> Longitude: 15.317

# 4. Create a ride
> 4 (Create Ride)
> Select customer: 1
> Pickup: 1 (Liberté 6)
> Destination: 2 (Gombe Centre)
> Price: 2500
> Distance: 5.5
> Status: 4 (COMPLETED)
> Select driver: 1
> Create payment: y
> Method: 1 (CASH)

# Done! Ride + Payment created
```

### Scenario 2: Test Fleet Management

```bash
# 1. Create owner
> 1 (Create User)
> Email: owner@test.com
> Role: 3 (OWNER)

# 2. Create driver
> 1 (Create User)
> Email: driver@test.com
> Role: 2 (DRIVER)

# 3. Create motorcycle
> 3 (Create Motorcycle)
> Plate: KIN-001
> Brand: Honda
> Select owner: 1
> Assign driver: y
> Select driver: 1

# Done! Motorcycle assigned to driver
```

### Scenario 3: Test Notifications

```bash
# 1. Create admin user
> 1 (Create User)
> Email: admin@test.com
> Role: 4 (ADMIN)

# 2. Create notification
> 5 (Create Notification)
> Select user: 1
> Title: Welcome to Wewa!
> Message: Your account is ready
> Type: 1 (SYSTEM)

# Done! Admin will see notification
```

## 📊 Check Results

After creating data:
- **View in Admin Panel**: http://localhost:8000/admin/
- **Test via API**: Use Postman/curl with created accounts
- **Check Database**: Use option 6 (Show Statistics)

## 🔐 Default Credentials

All created users have password: `test1234`

Login with:
```
POST /api/auth/login/
{
  "email": "customer@test.com",
  "password": "test1234"
}
```

## 🚀 Quick Commands

```bash
# Start script
python create_manual_test_data.py

# Exit script
Press Ctrl+C or select 0

# Check created data
python manage.py shell
>>> from users.models import User
>>> User.objects.all()
```

## ⚡ Tips

1. **Create in order**: Users → Locations → Motorcycles → Rides
2. **Check statistics**: Use option 6 frequently to see what exists
3. **Payment auto-creation**: When creating COMPLETED rides, say "yes" to payment prompt
4. **Reusable**: Script doesn't delete data, only adds new entries
5. **Safe**: Checks for duplicates (email, plate number, etc.)

## 🔄 Reset Everything (if needed)

```bash
# WARNING: Deletes all data!
cd backend
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

**Ready to test!** Run the script and create your custom test data. 🎉
