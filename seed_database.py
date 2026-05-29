#!/usr/bin/env python
"""
Database Seeder - Creates realistic test data for all tables
Automatically populates the database with comprehensive test data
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
# 1. CREATE USERS (20 customers, 15 drivers, 5 owners, 3 admins)
# ============================================================================
print("\n1️⃣ Creating Users...")

# Customers
customers = []
for i in range(1, 21):
    user, created = User.objects.get_or_create(
        phone=f'+24399911{i:04d}',
        defaults={
            'username': f'customer{i}',
            'email': f'customer{i}@wewa.com',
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
for i in range(1, 16):
    user, created = User.objects.get_or_create(
        phone=f'+24399922{i:04d}',
        defaults={
            'username': f'driver{i}',
            'email': f'driver{i}@wewa.com',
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
        phone=f'+24399933{i:04d}',
        defaults={
            'username': f'owner{i}',
            'email': f'owner{i}@wewa.com',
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
for i in range(1, 4):
    user, created = User.objects.get_or_create(
        phone=f'+24399944{i:04d}',
        defaults={
            'username': f'admin{i}',
            'email': f'admin{i}@wewa.com',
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
# 2. CREATE LOCATIONS (25 locations across Kinshasa)
# ============================================================================
print("\n2️⃣ Creating Locations...")

locations_data = [
    {'lat': '-4.3217', 'lon': '15.3070', 'addr': 'Avenue de la Liberation, Gombe'},
    {'lat': '-4.3310', 'lon': '15.3170', 'addr': 'Gombe Centre, Kinshasa'},
    {'lat': '-4.3410', 'lon': '15.3270', 'addr': 'Marché Central, Kinshasa'},
    {'lat': '-4.3150', 'lon': '15.2950', 'addr': 'Aéroport NDOLO, Barumbu'},
    {'lat': '-4.3500', 'lon': '15.3350', 'addr': 'Université de Kinshasa, Lemba'},
    {'lat': '-4.3180', 'lon': '15.3120', 'addr': 'Boulevard du 30 Juin, Gombe'},
    {'lat': '-4.3250', 'lon': '15.3220', 'addr': 'Marché de la Liberté, Kalamu'},
    {'lat': '-4.3380', 'lon': '15.3080', 'addr': 'Victoire, Ngaliema'},
    {'lat': '-4.3450', 'lon': '15.2850', 'addr': 'Camp Luka, Ngaliema'},
    {'lat': '-4.3320', 'lon': '15.3380', 'addr': 'Matonge, Kalamu'},
    {'lat': '-4.3280', 'lon': '15.3150', 'addr': 'UPN, Place Victoire'},
    {'lat': '-4.3190', 'lon': '15.3050', 'addr': 'Centre Ville, Gombe'},
    {'lat': '-4.3420', 'lon': '15.3190', 'addr': 'Kintambo, Ngaliema'},
    {'lat': '-4.3550', 'lon': '15.3420', 'addr': 'Campus Universitaire, Lemba'},
    {'lat': '-4.3160', 'lon': '15.2980', 'addr': 'Lingwala, Centre'},
    {'lat': '-4.3290', 'lon': '15.3240', 'addr': 'Yolo Sud, Kalamu'},
    {'lat': '-4.3370', 'lon': '15.3100', 'addr': 'Binza Météo, Ngaliema'},
    {'lat': '-4.3480', 'lon': '15.2920', 'addr': 'Université Protestante, Lemba'},
    {'lat': '-4.3210', 'lon': '15.3180', 'addr': 'Royal, Gombe'},
    {'lat': '-4.3340', 'lon': '15.3090', 'addr': 'Righini, Ngaliema'},
    {'lat': '-4.3400', 'lon': '15.3300', 'addr': 'Sainte Thérèse, Kalamu'},
    {'lat': '-4.3270', 'lon': '15.3060', 'addr': 'Socimat, Gombe'},
    {'lat': '-4.3520', 'lon': '15.3280', 'addr': 'CPA, Lemba'},
    {'lat': '-4.3140', 'lon': '15.3020', 'addr': 'Ambassade, Gombe'},
    {'lat': '-4.3460', 'lon': '15.3160', 'addr': 'Salongo, Kalamu'},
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
# 3. CREATE MOTORCYCLES (15 motorcycles)
# ============================================================================
print("\n3️⃣ Creating Motorcycles...")

brands = ['Honda', 'Yamaha', 'Suzuki', 'Kawasaki', 'TVS', 'Bajaj']
colors = ['Rouge', 'Noir', 'Bleu', 'Blanc', 'Vert', 'Gris', 'Jaune']

motorcycle_data = []
for i in range(1, 16):
    motorcycle_data.append({
        'plate': f'KIN-{i:03d}',
        'brand': choice(brands),
        'color': choice(colors)
    })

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
# 5. CREATE RIDES (50 rides with different statuses)
# ============================================================================
print("\n5️⃣ Creating Rides...")

ride_statuses = ['COMPLETED', 'IN_PROGRESS', 'ACCEPTED', 'PENDING', 'CANCELLED']
rides = []

for i in range(50):
    status = choice(ride_statuses) if i > 10 else ride_statuses[i % len(ride_statuses)]
    customer = customers[i % len(customers)]
    driver = drivers[i % len(drivers)] if status not in ['PENDING', 'CANCELLED'] else None
    pickup = locations[i % len(locations)]
    destination = locations[(i + randint(1, 5)) % len(locations)]
    
    ride_data = {
        'customer': customer,
        'driver': driver,
        'pickup_location': pickup,
        'destination': destination,
        'estimated_price': Decimal(uniform(1500, 8000)),
        'distance': Decimal(uniform(2.0, 25.0)),
        'status': status,
        'request_time': timezone.now() - timedelta(hours=randint(1, 72), minutes=randint(0, 59))
    }
    
    if status in ['ACCEPTED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED']:
        ride_data['accepted_time'] = ride_data['request_time'] + timedelta(minutes=randint(1, 10))
    
    if status in ['IN_PROGRESS', 'COMPLETED']:
        ride_data['start_time'] = ride_data['accepted_time'] + timedelta(minutes=randint(5, 15))
    
    if status == 'COMPLETED':
        duration = randint(10, 45)
        ride_data['end_time'] = ride_data['start_time'] + timedelta(minutes=duration)
        ride_data['final_price'] = ride_data['estimated_price'] * Decimal(uniform(0.95, 1.05))
    
    try:
        ride = Ride.objects.create(**ride_data)
        created = True
    except:
        ride = Ride.objects.filter(
            customer=customer,
            pickup_location=pickup,
            destination=destination,
            status=status
        ).first()
        created = False
    if ride:
        rides.append(ride)
    if created and i < 10:
        print(f"✅ Ride {i+1}: {status} - {ride.estimated_price} CDF")
    elif not created and i < 3:
        print(f"ℹ️  Ride {i+1} exists: {status}")
    elif i == 10:
        print(f"   ... Creating {50 - i} more rides ...")

# ============================================================================
# 6. CREATE DELIVERIES (30 deliveries)
# ============================================================================
print("\n6️⃣ Creating Deliveries...")

delivery_statuses = ['DELIVERED', 'IN_TRANSIT', 'PICKED_UP', 'PENDING', 'CANCELLED']
deliveries = []

for i in range(30):
    status = choice(delivery_statuses) if i > 5 else delivery_statuses[i % len(delivery_statuses)]
    customer = customers[i % len(customers)]
    driver = drivers[i % len(drivers)] if status not in ['PENDING', 'CANCELLED'] else None
    pickup = locations[i % len(locations)]
    destination = locations[(i + randint(2, 8)) % len(locations)]
    
    package_types = ['Documents', 'Nourriture', 'Vêtements', 'Électronique', 'Médicaments', 'Colis divers']
    recipient_names = ['Jean Mukendi', 'Marie Tshiala', 'Pierre Kabila', 'Grace Nsimba', 'David Mbuyi', 'Sarah Kalala']
    
    delivery_data = {
        'customer': customer,
        'driver': driver,
        'pickup_point': pickup,
        'delivery_point': destination,
        'recipient_name': choice(recipient_names),
        'recipient_phone': f'+243{randint(970000000, 999999999)}',
        'package_description': f'{choice(package_types)} - Livraison #{i+1}',
        'status': status,
        'cost': Decimal(uniform(2000, 12000)),
        'distance': Decimal(uniform(3.0, 30.0))
    }
    
    try:
        delivery = Delivery.objects.create(**delivery_data)
        created = True
    except:
        delivery = Delivery.objects.filter(
            customer=customer,
            pickup_point=pickup,
            delivery_point=destination
        ).first()
        created = False
    if delivery:
        deliveries.append(delivery)
    if created and i < 8:
        print(f"✅ Delivery {i+1}: {status} - {delivery.cost} CDF")
    elif not created and i < 3:
        print(f"ℹ️  Delivery {i+1} exists: {status}")
    elif i == 8:
        print(f"   ... Creating {30 - i} more deliveries ...")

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
# 8. CREATE MESSAGES (25 messages - will auto-create notifications)
# ============================================================================
print("\n8️⃣ Creating Messages (auto-creates notifications)...")

message_contents = [
    "Bonjour, je suis devant le bâtiment rouge.",
    "J'arrive dans 2 minutes!",
    "Pouvez-vous m'attendre 5 minutes?",
    "Merci pour le service, c'était parfait!",
    "Êtes-vous disponible pour une course maintenant?",
    "Je suis en route, 10 minutes d'attente",
    "Impossible de vous trouver, appelez-moi svp",
    "Merci beaucoup! Bonne journée",
    "Je serai là dans 5 minutes",
    "Pouvez-vous venir me chercher maintenant?",
    "Très bon chauffeur, je recommande!",
    "La course s'est très bien passée",
    "Désolé pour le retard, j'arrive",
    "Je vous attends devant l'entrée principale",
    "Service impeccable, merci!",
    "Combien de temps encore?",
    "Je suis là, où êtes-vous?",
    "Parfait, à tout de suite!",
    "Pouvez-vous m'appeler quand vous arrivez?",
    "Excellent service, 5 étoiles!",
    "Je vous vois, je sors maintenant",
    "Merci pour votre patience",
    "Course rapide et agréable",
    "Je recommande ce chauffeur",
    "À bientôt pour une prochaine course!"
]

messages = []
for i in range(25):
    sender_users = [c.user for c in customers] + [d.user for d in drivers]
    recipient_users = [d.user for d in drivers] + [c.user for c in customers]
    
    sender = sender_users[i % len(sender_users)]
    recipient = recipient_users[i % len(recipient_users)]
    
    if sender != recipient:
        try:
            message = Message.objects.create(
                sender=sender,
                recipient=recipient,
                content=message_contents[i % len(message_contents)],
                is_read=choice([True, False, False]),  # More unread messages
                sent_at=timezone.now() - timedelta(hours=randint(1, 48), minutes=randint(0, 59))
            )
            created = True
        except:
            message = None
            created = False
        if message:
            messages.append(message)
        if created:
            print(f"✅ Message {i+1}: {sender.email[:20]} → {recipient.email[:20]}")
        elif not created and i < 5:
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
garages = ['Garage Central Kinshasa', 'Atelier Moto Plus', 'Service Rapide', 'Garage Moderne', 'Réparation Express']

for i in range(20):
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
    if created and maint:
        print(f"✅ Maintenance {i+1}: {moto.plate_number} - {maint_type}")
    elif not created and i < 5:
        print(f"ℹ️  Maintenance {i+1} exists")

# ============================================================================
# 11. CREATE SOS ALERTS (8 alerts)
# ============================================================================
print("\n1️⃣1️⃣ Creating SOS Alerts...")

sos_statuses = ['RESOLVED', 'ACTIVE', 'RESOLVED', 'ACTIVE']
sos_descriptions = [
    'Accident - Besoin d\'assistance urgente',
    'Problème mécanique sur la route',
    'Agression - Appel à l\'aide',
    'Panne de moto - Route nationale',
    'Urgence médicale',
    'Situation dangereuse',
    'Besoin d\'aide immédiate',
    'Problème de sécurité'
]

for i in range(8):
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
    if created and sos:
        print(f"✅ SOS {i+1}: {sos.status} - {user.email}")
    elif not created and i < 3:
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
print("  Customers: customer1-20@wewa.com")
print("  Drivers:   driver1-15@wewa.com")
print("  Owners:    owner1-5@wewa.com")
print("  Admins:    admin1-3@wewa.com")

print("\n💡 FEATURES DEMONSTRATED:")
print("  ✅ 43 users created (20 customers, 15 drivers, 5 owners, 3 admins)")
print("  ✅ 25 locations across Kinshasa")
print("  ✅ 15 motorcycles assigned to drivers")
print("  ✅ 50 rides in various statuses (PENDING → COMPLETED)")
print("  ✅ 30 deliveries with tracking")
print("  ✅ Payments for completed rides")
print("  ✅ 25 messages with AUTOMATIC notifications")
print("  ✅ Driver-Customer ratings")
print("  ✅ 20 maintenance records")
print("  ✅ 8 SOS emergency alerts")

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
