#!/usr/bin/env python
"""
Complete Seeder for Wewa Platform - Creates comprehensive test data
Run: python create_test_data.py
"""
import os
import django
from datetime import datetime, timedelta
from random import choice, randint, uniform

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from users.models import Customer, Driver, Owner
from motorcycles.models import Motorcycle, Maintenance
from core.models import Location
from rides.models import Ride, Delivery
from payments.models import Payment
from notifications.models import Notification, Message, Rating, SOS
from decimal import Decimal

User = get_user_model()

def create_test_data():
    print("🚀 Creating test data for Wewa Platform...")
    
    # 1. Create test users
    print("\n1️⃣ Creating test users...")
    
    # Customer
    customer_user, created = User.objects.get_or_create(
        email='customer@test.com',
        defaults={
            'phone': '+243999111111',
            'role': 'CUSTOMER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        customer_user.set_password('test1234')
        customer_user.save()
        print(f"✅ Created customer: {customer_user.email} / test1234")
    else:
        print(f"ℹ️  Customer already exists: {customer_user.email}")
    
    # Driver 1
    driver_user1, created = User.objects.get_or_create(
        email='driver@test.com',
        defaults={
            'phone': '+243999222222',
            'role': 'DRIVER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        driver_user1.set_password('test1234')
        driver_user1.save()
        print(f"✅ Created driver: {driver_user1.email} / test1234")
    else:
        print(f"ℹ️  Driver already exists: {driver_user1.email}")
    
    # Driver 2
    driver_user2, created = User.objects.get_or_create(
        email='driver2@test.com',
        defaults={
            'phone': '+243999333333',
            'role': 'DRIVER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        driver_user2.set_password('test1234')
        driver_user2.save()
        print(f"✅ Created driver 2: {driver_user2.email} / test1234")
    else:
        print(f"ℹ️  Driver 2 already exists: {driver_user2.email}")
    
    # Owner
    owner_user, created = User.objects.get_or_create(
        email='owner@test.com',
        defaults={
            'phone': '+243999444444',
            'role': 'OWNER',
            'is_active': True,
            'is_verified': True
        }
    )
    if created:
        owner_user.set_password('test1234')
        owner_user.save()
        print(f"✅ Created owner: {owner_user.email} / test1234")
    else:
        print(f"ℹ️  Owner already exists: {owner_user.email}")
    
    # 2. Create profiles
    print("\n2️⃣ Creating user profiles...")
    
    customer, _ = Customer.objects.get_or_create(
        user=customer_user,
        defaults={'national_id': 'CUST001'}
    )
    print(f"✅ Customer profile: {customer}")
    
    driver1, _ = Driver.objects.get_or_create(
        user=driver_user1,
        defaults={
            'national_id': 'DRV001-NAT',
            'driver_license': 'DRV001',
            'is_available': True,
            'rating': Decimal('4.5')
        }
    )
    print(f"✅ Driver 1 profile: {driver1}")
    
    driver2, _ = Driver.objects.get_or_create(
        user=driver_user2,
        defaults={
            'national_id': 'DRV002-NAT',
            'driver_license': 'DRV002',
            'is_available': True,
            'rating': Decimal('4.8')
        }
    )
    print(f"✅ Driver 2 profile: {driver2}")
    
    owner, _ = Owner.objects.get_or_create(
        user=owner_user,
        defaults={
            'national_id': 'OWN001',
            'company_name': 'Wewa Motos SARL'
        }
    )
    print(f"✅ Owner profile: {owner}")
    
    # 3. Create locations
    print("\n3️⃣ Creating test locations...")
    
    # Use filter().first() to avoid MultipleObjectsReturned error
    loc1 = Location.objects.filter(
        latitude=Decimal('-4.321'),
        longitude=Decimal('15.307')
    ).first()
    
    if not loc1:
        loc1 = Location.objects.create(
            latitude=Decimal('-4.321'),
            longitude=Decimal('15.307'),
            address='Avenue de la Liberation, Kinshasa'
        )
    print(f"✅ Location 1: {loc1.address}")
    
    loc2 = Location.objects.filter(
        latitude=Decimal('-4.331'),
        longitude=Decimal('15.317')
    ).first()
    
    if not loc2:
        loc2 = Location.objects.create(
            latitude=Decimal('-4.331'),
            longitude=Decimal('15.317'),
            address='Gombe Centre, Kinshasa'
        )
    print(f"✅ Location 2: {loc2.address}")
    
    loc3 = Location.objects.filter(
        latitude=Decimal('-4.341'),
        longitude=Decimal('15.327')
    ).first()
    
    if not loc3:
        loc3 = Location.objects.create(
            latitude=Decimal('-4.341'),
            longitude=Decimal('15.327'),
            address='Marché Central, Kinshasa'
        )
    print(f"✅ Location 3: {loc3.address}")
    
    # 4. Create motorcycles
    print("\n4️⃣ Creating test motorcycles...")
    
    moto1, _ = Motorcycle.objects.get_or_create(
        plate_number='KIN-001',
        defaults={
            'owner': owner,
            'assigned_driver': driver1,
            'brand': 'Honda',
            'color': 'Rouge',
            'is_active': True
        }
    )
    print(f"✅ Motorcycle 1: {moto1.plate_number} - {moto1.brand}")
    
    moto2, _ = Motorcycle.objects.get_or_create(
        plate_number='KIN-002',
        defaults={
            'owner': owner,
            'assigned_driver': driver2,
            'brand': 'Yamaha',
            'color': 'Noir',
            'is_active': True
        }
    )
    print(f"✅ Motorcycle 2: {moto2.plate_number} - {moto2.brand}")
    
    # 5. Create more customers
    print("\n5️⃣ Creating additional customers...")
    
    additional_customers = []
    for i in range(3, 8):  # Create 5 more customers
        user, created = User.objects.get_or_create(
            email=f'customer{i}@test.com',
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
            customer_profile, _ = Customer.objects.get_or_create(
                user=user,
                defaults={'national_id': f'CUST{i:03d}'}
            )
            additional_customers.append(customer_profile)
            print(f"✅ Created customer{i}@test.com")
    
    # 6. Create sample rides (completed and pending)
    print("\n6️⃣ Creating sample rides...")
    
    rides_data = [
        {
            'customer': customer,
            'driver': driver1,
            'pickup_location': loc1,
            'destination': loc2,
            'status': 'COMPLETED',
            'estimated_price': Decimal('1500.00'),
            'final_price': Decimal('1500.00'),
            'distance': Decimal('5.2')
        },
        {
            'customer': customer,
            'driver': driver2,
            'pickup_location': loc2,
            'destination': loc3,
            'status': 'COMPLETED',
            'estimated_price': Decimal('2000.00'),
            'final_price': Decimal('2000.00'),
            'distance': Decimal('7.5')
        },
        {
            'customer': customer,
            'driver': driver1,
            'pickup_location': loc3,
            'destination': loc1,
            'status': 'IN_PROGRESS',
            'estimated_price': Decimal('1800.00'),
            'distance': Decimal('6.3')
        }
    ]
    
    rides = []
    for ride_data in rides_data:
        ride, created = Ride.objects.get_or_create(
            customer=ride_data['customer'],
            pickup_location=ride_data['pickup_location'],
            destination=ride_data['destination'],
            status=ride_data['status'],
            defaults=ride_data
        )
        if created:
            rides.append(ride)
            print(f"✅ Ride: {ride.status} - {ride.estimated_price} CDF")
    
    # 7. Create payments for completed rides
    print("\n7️⃣ Creating payments...")
    
    completed_rides = [r for r in rides if r.status == 'COMPLETED']
    for ride in completed_rides:
        payment, created = Payment.objects.get_or_create(
            ride=ride,
            defaults={
                'amount': ride.final_price,
                'method': choice(['CASH', 'MOBILE_MONEY']),
                'status': 'COMPLETED',
                'transaction_id': f'TXN{ride.id:06d}'
            }
        )
        if created:
            print(f"✅ Payment: {payment.amount} CDF - {payment.method}")
    
    # 8. Create deliveries
    print("\n8️⃣ Creating sample deliveries...")
    
    delivery1, created = Delivery.objects.get_or_create(
        customer=customer,
        pickup_point=loc1,
        delivery_point=loc2,
        recipient_name='Jean Doe',
        recipient_phone='+243999555555',
        defaults={
            'driver': driver1,
            'package_description': 'Documents importants',
            'status': 'DELIVERED',
            'cost': Decimal('2500.00'),
            'distance': Decimal('5.2')
        }
    )
    if created:
        print(f"✅ Delivery 1: {delivery1.package_description} - {delivery1.status}")
    
    # 9. Create messages between users
    print("\n9️⃣ Creating messages...")
    
    messages_data = [
        {
            'sender': customer_user,
            'recipient': driver_user1,
            'content': 'Bonjour, je suis devant le bâtiment rouge.',
            'is_read': True
        },
        {
            'sender': driver_user1,
            'recipient': customer_user,
            'content': "J'arrive dans 2 minutes!",
            'is_read': True
        },
        {
            'sender': customer_user,
            'recipient': driver_user2,
            'content': 'Êtes-vous disponible pour une course maintenant?',
            'is_read': False
        }
    ]
    
    for msg_data in messages_data:
        message, created = Message.objects.get_or_create(
            sender=msg_data['sender'],
            recipient=msg_data['recipient'],
            content=msg_data['content'],
            defaults={'is_read': msg_data['is_read']}
        )
        if created:
            print(f"✅ Message: {message.sender.email} → {message.recipient.email}")
    
    # 10. Create ratings
    print("\n🔟 Creating ratings...")
    
    for ride in completed_rides:
        # Customer rates driver
        rating1, created = Rating.objects.get_or_create(
            rater=ride.customer.user,
            rated=ride.driver.user,
            ride=ride,
            defaults={
                'rating_type': 'CUSTOMER_TO_DRIVER',
                'score': choice([4, 5]),
                'comment': choice([
                    'Excellent service!',
                    'Très professionnel',
                    'Conduite sécurisée, merci!',
                    'Super chauffeur, je recommande'
                ])
            }
        )
        if created:
            print(f"✅ Rating: {rating1.rater.email} rated {rating1.rated.email} - {rating1.score}⭐")
        
        # Driver rates customer
        rating2, created = Rating.objects.get_or_create(
            rater=ride.driver.user,
            rated=ride.customer.user,
            ride=ride,
            defaults={
                'rating_type': 'DRIVER_TO_CUSTOMER',
                'score': 5,
                'comment': 'Client agréable et ponctuel'
            }
        )
        if created:
            print(f"✅ Rating: {rating2.rater.email} rated {rating2.rated.email} - {rating2.score}⭐")
    
    # 11. Create maintenance records
    print("\n1️⃣1️⃣ Creating maintenance records...")
    
    maint1, created = Maintenance.objects.get_or_create(
        motorcycle=moto1,
        type='ROUTINE',
        defaults={
            'description': 'Vidange complète + filtre à huile',
            'cost': Decimal('50000.00'),
            'garage_name': 'Garage Central Kinshasa',
            'scheduled_date': timezone.now().date(),
            'completed_date': timezone.now().date(),
            'status': 'COMPLETED'
        }
    )
    if created:
        print(f"✅ Maintenance: {maint1.motorcycle.plate_number} - {maint1.type}")
    
    # 12. Create more notifications
    print("\n1️⃣2️⃣ Creating additional notifications...")
    # 12. Create more notifications
    print("\n1️⃣2️⃣ Creating additional notifications...")
    
    notifications_data = [
        {
            'user': customer_user,
            'title': 'Bienvenue sur Wewa!',
            'message': 'Merci de vous être inscrit. Réservez votre première course maintenant!',
            'type': 'SYSTEM',
            'is_read': False
        },
        {
            'user': driver_user1,
            'title': 'Nouvelle course disponible',
            'message': 'Une nouvelle demande de course est disponible près de vous.',
            'type': 'RIDE_REQUEST',
            'is_read': False
        },
        {
            'user': customer_user,
            'title': 'Course terminée',
            'message': 'Votre course a été complétée avec succès.',
            'type': 'RIDE_COMPLETED',
            'is_read': True
        },
        {
            'user': driver_user1,
            'title': 'Nouveau paiement reçu',
            'message': 'Vous avez reçu un paiement de 1500 CDF.',
            'type': 'PAYMENT_RECEIVED',
            'is_read': True
        },
        {
            'user': owner_user,
            'title': 'Maintenance requise',
            'message': f'La moto {moto1.plate_number} nécessite un entretien.',
            'type': 'SYSTEM',
            'is_read': False
        }
    ]
    
    for notif_data in notifications_data:
        notif, created = Notification.objects.get_or_create(
            user=notif_data['user'],
            title=notif_data['title'],
            defaults=notif_data
        )
        if created:
            print(f"✅ Notification: {notif.title}")
    
    # Summary
    print("\n" + "="*70)
    print("✅ COMPLETE DATA SEEDING FINISHED!")
    print("="*70)
    
    # Count statistics
    print("\n📊 DATABASE STATISTICS:")
    print(f"  👥 Users:         {User.objects.count()}")
    print(f"  🛵 Customers:     {Customer.objects.count()}")
    print(f"  🏍️  Drivers:       {Driver.objects.count()}")
    print(f"  🏢 Owners:        {Owner.objects.count()}")
    print(f"  🏍️  Motorcycles:   {Motorcycle.objects.count()}")
    print(f"  📍 Locations:     {Location.objects.count()}")
    print(f"  🚗 Rides:         {Ride.objects.count()}")
    print(f"  📦 Deliveries:    {Delivery.objects.count()}")
    print(f"  💳 Payments:      {Payment.objects.count()}")
    print(f"  🔔 Notifications: {Notification.objects.count()}")
    print(f"  💬 Messages:      {Message.objects.count()}")
    print(f"  ⭐ Ratings:       {Rating.objects.count()}")
    print(f"  🔧 Maintenance:   {Maintenance.objects.count()}")
    
    print("\n📋 TEST ACCOUNTS (password: test1234):")
    print(f"  👤 customer@test.com (and customer3-7@test.com)")
    print(f"  🏍️  driver@test.com")
    print(f"  🏍️  driver2@test.com")
    print(f"  🏢 owner@test.com")
    
    print("\n🏍️  MOTORCYCLES:")
    for moto in Motorcycle.objects.all():
        driver_email = moto.assigned_driver.user.email if moto.assigned_driver else "Unassigned"
        print(f"  {moto.plate_number} - {moto.brand} ({moto.color}) → {driver_email}")
    
    print("\n📍 LOCATIONS:")
    for loc in Location.objects.all()[:5]:
        print(f"  {loc.address}")
    
    print("\n💡 WHAT YOU CAN TEST:")
    print("  ✅ Login with any test account")
    print("  ✅ View and create rides")
    print("  ✅ Check notifications")
    print("  ✅ Send/receive messages")
    print("  ✅ View ratings and payments")
    print("  ✅ Test Celery async tasks")
    print("  ✅ Fleet management (motorcycles)")
    print("  ✅ Delivery tracking")
    
    print("\n🚀 API TESTING:")
    print("  - Modify test_online_api.py with your domain")
    print("  - Run: python3 test_online_api.py")
    
    print("="*70 + "\n")

if __name__ == '__main__':
    create_test_data()
