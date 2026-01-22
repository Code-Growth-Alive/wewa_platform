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
from motorcycles.models import Motorcycle, Location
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
            'first_name': 'Jean',
            'last_name': 'Dupont',
            'phone': '+243999111111',
            'role': 'CUSTOMER',
            'is_active': True,
            'email_verified': True,
            'phone_verified': True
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
            'first_name': 'Pierre',
            'last_name': 'Mbala',
            'phone': '+243999222222',
            'role': 'DRIVER',
            'is_active': True,
            'email_verified': True,
            'phone_verified': True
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
            'first_name': 'Marie',
            'last_name': 'Kasongo',
            'phone': '+243999333333',
            'role': 'DRIVER',
            'is_active': True,
            'email_verified': True,
            'phone_verified': True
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
            'first_name': 'Andre',
            'last_name': 'Kabila',
            'phone': '+243999444444',
            'role': 'OWNER',
            'is_active': True,
            'email_verified': True,
            'phone_verified': True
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
            'license_number': 'DRV001',
            'license_expiry': '2026-12-31',
            'is_available': True,
            'rating': Decimal('4.5')
        }
    )
    print(f"✅ Driver 1 profile: {driver1}")
    
    driver2, _ = Driver.objects.get_or_create(
        user=driver_user2,
        defaults={
            'license_number': 'DRV002',
            'license_expiry': '2026-12-31',
            'is_available': True,
            'rating': Decimal('4.8')
        }
    )
    print(f"✅ Driver 2 profile: {driver2}")
    
    owner, _ = Owner.objects.get_or_create(
        user=owner_user,
        defaults={
            'company_name': 'Wewa Motos SARL',
            'business_license': 'OWN001'
        }
    )
    print(f"✅ Owner profile: {owner}")
    
    # 3. Create locations
    print("\n3️⃣ Creating test locations...")
    
    loc1, _ = Location.objects.get_or_create(
        latitude=Decimal('-4.321'),
        longitude=Decimal('15.307'),
        defaults={'address': 'Avenue de la Liberation, Kinshasa'}
    )
    print(f"✅ Location 1: {loc1.address}")
    
    loc2, _ = Location.objects.get_or_create(
        latitude=Decimal('-4.331'),
        longitude=Decimal('15.317'),
        defaults={'address': 'Gombe Centre, Kinshasa'}
    )
    print(f"✅ Location 2: {loc2.address}")
    
    loc3, _ = Location.objects.get_or_create(
        latitude=Decimal('-4.341'),
        longitude=Decimal('15.327'),
        defaults={'address': 'Marché Central, Kinshasa'}
    )
    print(f"✅ Location 3: {loc3.address}")
    
    # 4. Create motorcycles
    print("\n4️⃣ Creating test motorcycles...")
    
    moto1, _ = Motorcycle.objects.get_or_create(
        plate_number='KIN-001',
        defaults={
            'owner': owner,
            'driver': driver1,
            'brand': 'Honda',
            'model': 'CB125F',
            'year': 2023,
            'color': 'Rouge',
            'status': 'AVAILABLE'
        }
    )
    print(f"✅ Motorcycle 1: {moto1.plate_number} - {moto1.brand} {moto1.model}")
    
    moto2, _ = Motorcycle.objects.get_or_create(
        plate_number='KIN-002',
        defaults={
            'owner': owner,
            'driver': driver2,
            'brand': 'Yamaha',
            'model': 'YBR125',
            'year': 2023,
            'color': 'Noir',
            'status': 'AVAILABLE'
        }
    )
    print(f"✅ Motorcycle 2: {moto2.plate_number} - {moto2.brand} {moto2.model}")
    
    # 5. Create sample notifications
    print("\n5️⃣ Creating sample notifications...")
    
    notif1, created = Notification.objects.get_or_create(
        user=customer_user,
        title='Bienvenue sur Wewa!',
        defaults={
            'message': 'Merci de vous être inscrit. Réservez votre première course maintenant!',
            'notification_type': 'SYSTEM',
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
            'notification_type': 'RIDE_REQUESTED',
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
    print(f"  {moto1.plate_number} - {moto1.brand} {moto1.model} (Driver: {driver1.user.first_name})")
    print(f"  {moto2.plate_number} - {moto2.brand} {moto2.model} (Driver: {driver2.user.first_name})")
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
