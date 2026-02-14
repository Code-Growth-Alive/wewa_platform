#!/usr/bin/env python
"""
Database Seeder - Creates 5 entries for each table
Automatically populates the database with test data
Run: python seed_database.py
"""
import os
import django
from datetime import datetime, timedelta
from decimal import Decimal
from random import choice, uniform, randint

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from users.models import Customer, Driver, Owner, Admin
from motorcycles.models import Motorcycle, Maintenance
from core.models import Location, Rating
from rides.models import Ride, Delivery
from payments.models import Payment, PricingConfig, Revenue
from notifications.models import Message, SOS, Notification

User = get_user_model()

print("🚀 Starting Database Seeding...")
print("="*70)

# ============================================================================
# 1. CREATE USERS (5 of each type)
# ============================================================================
print("\n1️⃣ Creating Users...")

# Customers
customers = []
for i in range(1, 6):
    user, created = User.objects.get_or_create(
        email=f'customer{i}@wewa.com',
        defaults={
            'phone': f'+24399911{i:04d}',
            'role': 'CUSTOMER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        user.set_password('test1234')
        user.save()
        customer, _ = Customer.objects.get_or_create(
            user=user,
            defaults={
                'national_id': f'CUST{i:03d}',
                'rating': Decimal(uniform(4.0, 5.0))
            }
        )
        customers.append(customer)
        print(f"✅ Customer {i}: {user.email}")
    else:
        customers.append(Customer.objects.get(user=user))
        print(f"ℹ️  Customer {i} exists: {user.email}")

# Drivers
drivers = []
for i in range(1, 6):
    user, created = User.objects.get_or_create(
        email=f'driver{i}@wewa.com',
        defaults={
            'phone': f'+24399922{i:04d}',
            'role': 'DRIVER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        user.set_password('test1234')
        user.save()
        driver, _ = Driver.objects.get_or_create(
            user=user,
            defaults={
                'national_id': f'DRV{i:03d}-NAT',
                'driver_license': f'DRV{i:03d}',
                'is_available': choice([True, False]),
                'rating': Decimal(uniform(4.0, 5.0)),
                'current_latitude': Decimal(uniform(-4.5, -4.2)),
                'current_longitude': Decimal(uniform(15.2, 15.4))
            }
        )
        drivers.append(driver)
        print(f"✅ Driver {i}: {user.email}")
    else:
        drivers.append(Driver.objects.get(user=user))
        print(f"ℹ️  Driver {i} exists: {user.email}")

# Owners
owners = []
for i in range(1, 6):
    user, created = User.objects.get_or_create(
        email=f'owner{i}@wewa.com',
        defaults={
            'phone': f'+24399933{i:04d}',
            'role': 'OWNER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        user.set_password('test1234')
        user.save()
        owner, _ = Owner.objects.get_or_create(
            user=user,
            defaults={
                'national_id': f'OWN{i:03d}',
                'company_name': f'Wewa Motos {i} SARL'
            }
        )
        owners.append(owner)
        print(f"✅ Owner {i}: {user.email}")
    else:
        owners.append(Owner.objects.get(user=user))
        print(f"ℹ️  Owner {i} exists: {user.email}")

# Admins
admins = []
for i in range(1, 6):
    user, created = User.objects.get_or_create(
        email=f'admin{i}@wewa.com',
        defaults={
            'phone': f'+24399944{i:04d}',
            'role': 'ADMIN',
            'is_active': True,
            'is_verified': True,
            'is_staff': True
        }
    )
    if created:
        user.set_password('test1234')
        user.save()
        admin, _ = Admin.objects.get_or_create(
            user=user,
            defaults={'permissions': {}}
        )
        admins.append(admin)
        print(f"✅ Admin {i}: {user.email}")
    else:
        admins.append(Admin.objects.get(user=user))
        print(f"ℹ️  Admin {i} exists: {user.email}")

# ============================================================================
# 2. CREATE LOCATIONS (5 locations)
# ============================================================================
print("\n2️⃣ Creating Locations...")

locations_data = [
    {'lat': '-4.3217', 'lon': '15.3070', 'addr': 'Avenue de la Liberation, Kinshasa'},
    {'lat': '-4.3310', 'lon': '15.3170', 'addr': 'Gombe Centre, Kinshasa'},
    {'lat': '-4.3410', 'lon': '15.3270', 'addr': 'Marché Central, Kinshasa'},
    {'lat': '-4.3150', 'lon': '15.2950', 'addr': 'Aéroport NDOLO, Kinshasa'},
    {'lat': '-4.3500', 'lon': '15.3350', 'addr': 'Université de Kinshasa, Kinshasa'},
]

locations = []
for data in locations_data:
    loc, created = Location.objects.get_or_create(
        latitude=Decimal(data['lat']),
        longitude=Decimal(data['lon']),
        defaults={'address': data['addr']}
    )
    locations.append(loc)
    if created:
        print(f"✅ Location: {data['addr'][:40]}")
    else:
        print(f"ℹ️  Location exists: {data['addr'][:40]}")

# ============================================================================
# 3. CREATE MOTORCYCLES (5 motorcycles)
# ============================================================================
print("\n3️⃣ Creating Motorcycles...")

motorcycle_data = [
    {'plate': 'KIN-001', 'brand': 'Honda', 'color': 'Rouge'},
    {'plate': 'KIN-002', 'brand': 'Yamaha', 'color': 'Noir'},
    {'plate': 'KIN-003', 'brand': 'Suzuki', 'color': 'Bleu'},
    {'plate': 'KIN-004', 'brand': 'Honda', 'color': 'Blanc'},
    {'plate': 'KIN-005', 'brand': 'Kawasaki', 'color': 'Vert'},
]

motorcycles = []
for i, data in enumerate(motorcycle_data):
    moto, created = Motorcycle.objects.get_or_create(
        plate_number=data['plate'],
        defaults={
            'owner': owners[i % len(owners)],
            'assigned_driver': drivers[i] if i < len(drivers) else None,
            'brand': data['brand'],
            'color': data['color'],
            'is_active': True
        }
    )
    motorcycles.append(moto)
    if created:
        driver_info = f"→ {drivers[i].user.email}" if i < len(drivers) else "→ Unassigned"
        print(f"✅ Motorcycle: {data['plate']} - {data['brand']} {driver_info}")
    else:
        print(f"ℹ️  Motorcycle exists: {data['plate']}")

# ============================================================================
# 4. CREATE PRICING CONFIG (1 active)
# ============================================================================
print("\n4️⃣ Creating Pricing Configuration...")

pricing, created = PricingConfig.objects.get_or_create(
    name='Configuration Standard',
    defaults={
        'base_fare': Decimal('2000.00'),
        'price_per_km': Decimal('500.00'),
        'price_per_min': Decimal('100.00'),
        'surge_cap_multiplier': Decimal('1.15'),
        'fuel_cost_per_km': Decimal('70.00'),
        'time_cost_per_min': Decimal('21.00'),
        'average_speed_kmh': Decimal('25.00'),
        'driver_revenue_percentage': Decimal('75.00'),
        'owner_revenue_percentage': Decimal('15.00'),
        'platform_revenue_percentage': Decimal('10.00'),
        'is_active': True
    }
)
if created:
    print(f"✅ Pricing Config: {pricing.name}")
else:
    print(f"ℹ️  Pricing Config exists: {pricing.name}")

# ============================================================================
# 5. CREATE RIDES (5 rides with different statuses)
# ============================================================================
print("\n5️⃣ Creating Rides...")

ride_statuses = ['COMPLETED', 'COMPLETED', 'IN_PROGRESS', 'ACCEPTED', 'PENDING']
rides = []

for i in range(5):
    status = ride_statuses[i]
    customer = customers[i % len(customers)]
    driver = drivers[i % len(drivers)] if status != 'PENDING' else None
    pickup = locations[i % len(locations)]
    destination = locations[(i + 1) % len(locations)]
    
    ride_data = {
        'customer': customer,
        'driver': driver,
        'pickup_location': pickup,
        'destination': destination,
        'estimated_price': Decimal(uniform(1500, 5000)),
        'distance': Decimal(uniform(3.0, 15.0)),
        'status': status,
        'request_time': timezone.now() - timedelta(hours=i)
    }
    
    if status in ['ACCEPTED', 'IN_PROGRESS', 'COMPLETED']:
        ride_data['accepted_time'] = timezone.now() - timedelta(hours=i, minutes=5)
    
    if status in ['IN_PROGRESS', 'COMPLETED']:
        ride_data['start_time'] = timezone.now() - timedelta(hours=i, minutes=10)
    
    if status == 'COMPLETED':
        ride_data['end_time'] = timezone.now() - timedelta(hours=i, minutes=30)
        ride_data['final_price'] = ride_data['estimated_price']
    
    ride, created = Ride.objects.get_or_create(
        customer=customer,
        pickup_location=pickup,
        destination=destination,
        status=status,
        defaults=ride_data
    )
    rides.append(ride)
    if created:
        print(f"✅ Ride {i+1}: {status} - {ride.estimated_price} CDF")
    else:
        print(f"ℹ️  Ride {i+1} exists: {status}")

# ============================================================================
# 6. CREATE DELIVERIES (5 deliveries)
# ============================================================================
print("\n6️⃣ Creating Deliveries...")

delivery_statuses = ['DELIVERED', 'DELIVERED', 'IN_TRANSIT', 'PICKED_UP', 'PENDING']
deliveries = []

for i in range(5):
    status = delivery_statuses[i]
    customer = customers[i % len(customers)]
    driver = drivers[i % len(drivers)] if status != 'PENDING' else None
    pickup = locations[i % len(locations)]
    destination = locations[(i + 2) % len(locations)]
    
    delivery_data = {
        'customer': customer,
        'driver': driver,
        'pickup_point': pickup,
        'delivery_point': destination,
        'recipient_name': f'Recipient {i+1}',
        'recipient_phone': f'+24399955{i:04d}',
        'package_description': f'Package {i+1} - Test item',
        'status': status,
        'cost': Decimal(uniform(2000, 8000)),
        'distance': Decimal(uniform(5.0, 20.0))
    }
    
    delivery, created = Delivery.objects.get_or_create(
        customer=customer,
        pickup_point=pickup,
        delivery_point=destination,
        recipient_phone=delivery_data['recipient_phone'],
        defaults=delivery_data
    )
    deliveries.append(delivery)
    if created:
        print(f"✅ Delivery {i+1}: {status} - {delivery.cost} CDF")
    else:
        print(f"ℹ️  Delivery {i+1} exists: {status}")

# ============================================================================
# 7. CREATE PAYMENTS (for completed rides)
# ============================================================================
print("\n7️⃣ Creating Payments...")

payment_methods = ['CASH', 'MOBILE_MONEY', 'CARD', 'WALLET']
completed_rides = [r for r in rides if r.status == 'COMPLETED']

for i, ride in enumerate(completed_rides):
    payment, created = Payment.objects.get_or_create(
        ride=ride,
        defaults={
            'amount': ride.final_price or ride.estimated_price,
            'method': payment_methods[i % len(payment_methods)],
            'status': 'COMPLETED',
            'transaction_id': f'TXN{ride.id:06d}'
        }
    )
    if created:
        print(f"✅ Payment {i+1}: {payment.amount} CDF - {payment.method}")
    else:
        print(f"ℹ️  Payment {i+1} exists")

# ============================================================================
# 8. CREATE MESSAGES (5 messages - will auto-create notifications)
# ============================================================================
print("\n8️⃣ Creating Messages (auto-creates notifications)...")

message_contents = [
    "Bonjour, je suis devant le bâtiment rouge.",
    "J'arrive dans 2 minutes!",
    "Pouvez-vous m'attendre 5 minutes?",
    "Merci pour le service, c'était parfait!",
    "Êtes-vous disponible pour une course maintenant?"
]

messages = []
for i in range(5):
    sender_users = [c.user for c in customers] + [d.user for d in drivers]
    recipient_users = [d.user for d in drivers] + [c.user for c in customers]
    
    sender = sender_users[i % len(sender_users)]
    recipient = recipient_users[i % len(recipient_users)]
    
    if sender != recipient:
        message, created = Message.objects.get_or_create(
            sender=sender,
            recipient=recipient,
            content=message_contents[i],
            defaults={
                'is_read': choice([True, False]),
                'sent_at': timezone.now() - timedelta(hours=i)
            }
        )
        messages.append(message)
        if created:
            print(f"✅ Message {i+1}: {sender.email[:20]} → {recipient.email[:20]}")
            print(f"   ✨ Auto-notification created for recipient!")
        else:
            print(f"ℹ️  Message {i+1} exists")

# ============================================================================
# 9. CREATE RATINGS (for completed rides)
# ============================================================================
print("\n9️⃣ Creating Ratings...")

for i, ride in enumerate(completed_rides):
    # Customer rates driver
    rating1, created = Rating.objects.get_or_create(
        rider=ride.customer,
        driver=ride.driver,
        ride=ride,
        defaults={
            'score': choice([4, 5]),
            'comment': choice([
                'Excellent service!',
                'Très professionnel',
                'Conduite sécurisée',
                'Je recommande',
                'Parfait!'
            ])
        }
    )
    if created:
        print(f"✅ Rating {i+1}: Customer → Driver ({rating1.score}⭐)")
    else:
        print(f"ℹ️  Rating {i+1} exists")

# ============================================================================
# 10. CREATE MAINTENANCE RECORDS (for motorcycles)
# ============================================================================
print("\n🔟 Creating Maintenance Records...")

maintenance_types = ['ROUTINE', 'REPAIR', 'INSPECTION', 'EMERGENCY', 'UPGRADE']

for i in range(5):
    moto = motorcycles[i % len(motorcycles)]
    maint, created = Maintenance.objects.get_or_create(
        motorcycle=moto,
        type=maintenance_types[i],
        scheduled_date=timezone.now().date() + timedelta(days=i),
        defaults={
            'description': f'Maintenance {maintenance_types[i]} - {moto.plate_number}',
            'cost': Decimal(uniform(30000, 150000)),
            'garage_name': f'Garage Central Kinshasa {i+1}',
            'status': choice(['SCHEDULED', 'COMPLETED'])
        }
    )
    if created:
        print(f"✅ Maintenance {i+1}: {moto.plate_number} - {maintenance_types[i]}")
    else:
        print(f"ℹ️  Maintenance {i+1} exists")

# ============================================================================
# 11. CREATE SOS ALERTS (3 alerts)
# ============================================================================
print("\n1️⃣1️⃣ Creating SOS Alerts...")

sos_statuses = ['RESOLVED', 'ACTIVE', 'ACTIVE']

for i in range(3):
    customer = customers[i % len(customers)]
    ride = rides[i % len(rides)] if rides else None
    location = locations[i % len(locations)]
    
    sos, created = SOS.objects.get_or_create(
        user=customer.user,
        location=location,
        ride=ride,
        defaults={
            'status': sos_statuses[i],
            'description': f'Emergency alert {i+1} - Need assistance'
        }
    )
    if created:
        print(f"✅ SOS {i+1}: {sos_statuses[i]} - {customer.user.email}")
    else:
        print(f"ℹ️  SOS {i+1} exists")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "="*70)
print("✅ DATABASE SEEDING COMPLETE!")
print("="*70)

print("\n📊 DATABASE SUMMARY:")
print(f"  👥 Users:          {User.objects.count()}")
print(f"  🛵 Customers:      {Customer.objects.count()}")
print(f"  🏍️  Drivers:        {Driver.objects.count()}")
print(f"  🏢 Owners:         {Owner.objects.count()}")
print(f"  👑 Admins:         {Admin.objects.count()}")
print(f"  📍 Locations:      {Location.objects.count()}")
print(f"  🏍️  Motorcycles:    {Motorcycle.objects.count()}")
print(f"  🚗 Rides:          {Ride.objects.count()}")
print(f"  📦 Deliveries:     {Delivery.objects.count()}")
print(f"  💳 Payments:       {Payment.objects.count()}")
print(f"  💬 Messages:       {Message.objects.count()}")
print(f"  🔔 Notifications:  {Notification.objects.count()} (auto-created)")
print(f"  ⭐ Ratings:        {Rating.objects.count()}")
print(f"  🔧 Maintenance:    {Maintenance.objects.count()}")
print(f"  🚨 SOS Alerts:     {SOS.objects.count()}")

print("\n🔑 TEST ACCOUNTS (password: test1234):")
print("  Customers: customer1-5@wewa.com")
print("  Drivers:   driver1-5@wewa.com")
print("  Owners:    owner1-5@wewa.com")
print("  Admins:    admin1-5@wewa.com")

print("\n💡 FEATURES DEMONSTRATED:")
print("  ✅ Multiple user types created")
print("  ✅ Rides in various statuses (PENDING → COMPLETED)")
print("  ✅ Deliveries with tracking")
print("  ✅ Payments for completed rides")
print("  ✅ Messages with AUTOMATIC notifications")
print("  ✅ Driver-Customer ratings")
print("  ✅ Motorcycle fleet management")
print("  ✅ Maintenance scheduling")
print("  ✅ SOS emergency alerts")

print("\n🔔 NOTIFICATION FEATURE:")
print("  ✨ When messages are created, notifications are AUTOMATICALLY generated")
print("  ✨ No manual notification creation needed!")
print("  ✨ Check notifications via: GET /api/notifications/")

print("\n🚀 READY TO TEST!")
print("  - Login with any account: email / test1234")
print("  - API Base: http://localhost:8000/api/")
print("  - Admin Panel: http://localhost:8000/admin/")
print("  - API Docs: http://localhost:8000/api/schema/swagger-ui/")

print("="*70 + "\n")
