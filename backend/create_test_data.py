#!/usr/bin/env python
"""
Script to create test data for Wewa Platform
Run: python create_test_data.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model
from users.models import Customer, Driver, Owner
from motorcycles.models import Motorcycle
from core.models import Location
from rides.models import Ride
from notifications.models import Notification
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
    
    # 5. Create sample notifications
    print("\n5️⃣ Creating sample notifications...")
    
    notif1, created = Notification.objects.get_or_create(
        user=customer_user,
        title='Bienvenue sur Wewa!',
        defaults={
            'message': 'Merci de vous être inscrit. Réservez votre première course maintenant!',
            'type': 'SYSTEM',
            'is_read': False
        }
    )
    if created:
        print(f"✅ Notification 1: {notif1.title}")
    
    notif2, created = Notification.objects.get_or_create(
        user=driver_user1,
        title='Nouvelle course disponible',
        defaults={
            'message': 'Une nouvelle demande de course est disponible près de vous.',
            'type': 'RIDE_REQUEST',
            'is_read': False
        }
    )
    if created:
        print(f"✅ Notification 2: {notif2.title}")
    
    # Summary
    print("\n" + "="*60)
    print("✅ Test data creation completed!")
    print("="*60)
    print("\n📋 Test Accounts:")
    print(f"  Customer: customer@test.com / test1234")
    print(f"  Driver 1: driver@test.com / test1234")
    print(f"  Driver 2: driver2@test.com / test1234")
    print(f"  Owner:    owner@test.com / test1234")
    print("\n🏍️  Motorcycles:")
    print(f"  {moto1.plate_number} - {moto1.brand} (Driver: {driver1.user.email})")
    print(f"  {moto2.plate_number} - {moto2.brand} (Driver: {driver2.user.email})")
    print("\n📍 Locations:")
    print(f"  {loc1.address}")
    print(f"  {loc2.address}")
    print(f"  {loc3.address}")
    print("\n🔔 Notifications:")
    print(f"  Total: {Notification.objects.count()}")
    print("\n💡 You can now:")
    print("  - Login with any test account")
    print("  - Create rides")
    print("  - Test notifications")
    print("  - Test Celery tasks")
    print("="*60)

if __name__ == '__main__':
    create_test_data()
