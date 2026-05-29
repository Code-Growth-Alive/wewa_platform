#!/usr/bin/env python
"""
WEWA Platform - Database Seeder
Creates realistic test data for all applications

Usage:
    python manage.py shell < seed_database_complete.py
    
Or:
    python seed_database_complete.py
"""

import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal
from random import choice, uniform, randint, sample
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from django.contrib.gis.geos import Point

# Import models
User = get_user_model()

try:
    from users.models import Customer, Driver
    from motorcycles.models import Motorcycle
    from rides.models import Ride, Delivery
    from payments.models import Payment
    from notifications.models import Notification
except ImportError as e:
    print(f"Warning: Could not import some models: {e}")

# ============================================================================
# CONFIGURATION
# ============================================================================

KINSHASA_BOUNDS = {
    'min_lat': -4.5,
    'max_lat': -4.2,
    'min_lon': 15.0,
    'max_lon': 15.5,
}

OPERATORS = ['VODACOM', 'AIRTEL', 'ORANGE']
RIDE_STATUSES = ['PENDING', 'ACCEPTED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED']
PAYMENT_METHODS = ['CASH', 'MOBILE_MONEY', 'CARD']
PAYMENT_STATUSES = ['PENDING', 'COMPLETED', 'FAILED', 'REFUNDED']

print("\n" + "="*80)
print("🚀 WEWA PLATFORM - DATABASE SEEDER")
print("="*80)

# ============================================================================
# 1. CLEAR EXISTING DATA (Optional - comment out to preserve data)
# ============================================================================

def clear_data():
    """Clear existing data - CAUTION: This deletes all data!"""
    print("\n⚠️  Clearing existing data...")
    # Uncomment the lines below to clear data
    # Ride.objects.all().delete()
    # Payment.objects.all().delete()
    # Motorcycle.objects.all().delete()
    # Driver.objects.all().delete()
    # Customer.objects.all().delete()
    # User.objects.filter(role__in=['CUSTOMER', 'DRIVER', 'OWNER']).delete()
    print("✅ Data cleared (if enabled)")

# ============================================================================
# 2. CREATE USERS
# ============================================================================

def create_users():
    """Create test users with different roles"""
    print("\n👤 Creating Users...")
    
    users_data = {
        'customers': 15,
        'drivers': 10,
        'owners': 5,
        'admins': 2,
    }
    
    created_users = {
        'customers': [],
        'drivers': [],
        'owners': [],
        'admins': [],
    }
    
    # Create Customers
    for i in range(1, users_data['customers'] + 1):
        try:
            user, created = User.objects.get_or_create(
                phone=f'243901{i:06d}',
                defaults={
                    'username': f'customer_{i}',
                    'email': f'customer{i}@wewa.com',
                    'role': 'CUSTOMER',
                    'is_active': True,
                    'is_verified': True,
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
                print(f"  ✓ Customer {i}: {user.phone}")
            created_users['customers'].append(user)
        except Exception as e:
            print(f"  ✗ Error creating customer {i}: {e}")
    
    # Create Drivers
    for i in range(1, users_data['drivers'] + 1):
        try:
            user, created = User.objects.get_or_create(
                phone=f'243902{i:06d}',
                defaults={
                    'username': f'driver_{i}',
                    'email': f'driver{i}@wewa.com',
                    'role': 'DRIVER',
                    'is_active': True,
                    'is_verified': True,
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
                print(f"  ✓ Driver {i}: {user.phone}")
            created_users['drivers'].append(user)
        except Exception as e:
            print(f"  ✗ Error creating driver {i}: {e}")
    
    # Create Owners
    for i in range(1, users_data['owners'] + 1):
        try:
            user, created = User.objects.get_or_create(
                phone=f'243903{i:06d}',
                defaults={
                    'username': f'owner_{i}',
                    'email': f'owner{i}@wewa.com',
                    'role': 'OWNER',
                    'is_active': True,
                    'is_verified': True,
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
                print(f"  ✓ Owner {i}: {user.phone}")
            created_users['owners'].append(user)
        except Exception as e:
            print(f"  ✗ Error creating owner {i}: {e}")
    
    # Create Admins
    for i in range(1, users_data['admins'] + 1):
        try:
            user, created = User.objects.get_or_create(
                phone=f'243904{i:06d}',
                defaults={
                    'username': f'admin_{i}',
                    'email': f'admin{i}@wewa.com',
                    'role': 'ADMIN',
                    'is_active': True,
                    'is_verified': True,
                    'is_staff': True,
                    'is_admin_verified': True,
                    'is_superuser': i == 1,  # First admin is superuser
                }
            )
            if created:
                user.set_password('admin123')
                user.save()
                print(f"  ✓ Admin {i}: {user.phone}")
            created_users['admins'].append(user)
        except Exception as e:
            print(f"  ✗ Error creating admin {i}: {e}")
    
    print(f"\n✅ Users Created: {sum(len(v) for v in created_users.values())} total")
    return created_users

# ============================================================================
# 3. CREATE CUSTOMER PROFILES
# ============================================================================

def create_customer_profiles(customer_users):
    """Create customer profile data"""
    print("\n👨‍💼 Creating Customer Profiles...")
    
    count = 0
    for user in customer_users:
        try:
            profile, created = Customer.objects.get_or_create(
                user=user,
                defaults={
                    'national_id': f'ID{user.id:08d}',
                    'photo': None,
                    'rating': Decimal(str(round(uniform(3.5, 5.0), 1))),
                    'total_rides': randint(1, 50),
                }
            )
            if created:
                count += 1
        except Exception as e:
            print(f"  ✗ Error creating profile for {user.phone}: {e}")
    
    print(f"✅ Customer Profiles Created: {count}")

# ============================================================================
# 4. CREATE DRIVER PROFILES
# ============================================================================

def create_driver_profiles(driver_users):
    """Create driver profile data"""
    print("\n🏍️  Creating Driver Profiles...")
    
    count = 0
    for user in driver_users:
        try:
            profile, created = Driver.objects.get_or_create(
                user=user,
                defaults={
                    'license_number': f'LIC{user.id:06d}',
                    'national_id': f'ID{user.id:08d}',
                    'numero_plaque': f'ABC{randint(100, 999)}',
                    'numero_permis': f'PERM{user.id:06d}',
                    'numero_carte_id': f'CARD{user.id:06d}',
                    'is_available': choice([True, False]),
                    'rating': Decimal(str(round(uniform(3.0, 5.0), 1))),
                    'total_rides': randint(5, 100),
                }
            )
            if created:
                count += 1
                print(f"  ✓ Driver {user.phone}: {profile.license_number}")
        except Exception as e:
            print(f"  ✗ Error creating driver profile for {user.phone}: {e}")
    
    print(f"✅ Driver Profiles Created: {count}")
    return [Driver.objects.get(user=u) for u in driver_users if Driver.objects.filter(user=u).exists()]

# ============================================================================
# 5. CREATE MOTORCYCLES
# ============================================================================

def create_motorcycles(owner_users):
    """Create motorcycle records"""
    print("\n🏍️  Creating Motorcycles...")
    
    brands = ['Honda', 'Yamaha', 'Bajaj', 'Suzuki', 'KTM']
    colors = ['Red', 'Blue', 'Black', 'White', 'Green', 'Yellow']
    
    count = 0
    motorcycles = []
    
    for owner in owner_users:
        try:
            # Each owner has 2-4 motorcycles
            for j in range(randint(2, 4)):
                moto, created = Motorcycle.objects.get_or_create(
                    owner=owner,
                    license_plate=f'{choice("ABCDEFGH")}{choice("ABCDEFGH")}{randint(1000, 9999)}',
                    defaults={
                        'brand': choice(brands),
                        'color': choice(colors),
                        'is_active': choice([True, True, False]),  # 67% active
                        'mileage': randint(100, 50000),
                    }
                )
                if created:
                    count += 1
                    motorcycles.append(moto)
                    print(f"  ✓ {moto.brand} {moto.license_plate} (Owner: {owner.phone})")
        except Exception as e:
            print(f"  ✗ Error creating motorcycles for {owner.phone}: {e}")
    
    print(f"✅ Motorcycles Created: {count}")
    return motorcycles

# ============================================================================
# 6. CREATE RIDES
# ============================================================================

def create_rides(customer_users, driver_users):
    """Create ride records"""
    print("\n🚗 Creating Rides...")
    
    count = 0
    rides = []
    
    for customer in customer_users:
        try:
            customer_profile = Customer.objects.filter(user=customer).first()
            if not customer_profile:
                continue
            
            # Each customer has 2-5 rides
            for _ in range(randint(2, 5)):
                pickup_lat = uniform(KINSHASA_BOUNDS['min_lat'], KINSHASA_BOUNDS['max_lat'])
                pickup_lon = uniform(KINSHASA_BOUNDS['min_lon'], KINSHASA_BOUNDS['max_lon'])
                dropoff_lat = uniform(KINSHASA_BOUNDS['min_lat'], KINSHASA_BOUNDS['max_lat'])
                dropoff_lon = uniform(KINSHASA_BOUNDS['min_lon'], KINSHASA_BOUNDS['max_lon'])
                
                # Random date in the last 30 days
                days_ago = randint(0, 30)
                created_at = timezone.now() - timedelta(days=days_ago)
                
                ride, created = Ride.objects.get_or_create(
                    customer=customer_profile,
                    pickup_latitude=Decimal(str(pickup_lat)),
                    pickup_longitude=Decimal(str(pickup_lon)),
                    created_at=created_at,
                    defaults={
                        'dropoff_latitude': Decimal(str(dropoff_lat)),
                        'dropoff_longitude': Decimal(str(dropoff_lon)),
                        'driver': Driver.objects.filter(user__in=driver_users).order_by('?').first(),
                        'status': choice(['COMPLETED', 'COMPLETED', 'CANCELLED']),
                        'distance': Decimal(str(round(uniform(0.5, 20.0), 1))),
                        'fare': Decimal(str(round(uniform(1000, 50000), -3))),
                        'duration': randint(5, 120),
                    }
                )
                if created:
                    count += 1
                    rides.append(ride)
        except Exception as e:
            print(f"  ✗ Error creating rides for {customer.phone}: {e}")
    
    print(f"✅ Rides Created: {count}")
    return rides

# ============================================================================
# 7. CREATE PAYMENTS
# ============================================================================

def create_payments(rides):
    """Create payment records"""
    print("\n💳 Creating Payments...")
    
    count = 0
    payments = []
    
    for ride in rides:
        try:
            if ride.status == 'COMPLETED':
                payment, created = Payment.objects.get_or_create(
                    ride=ride,
                    defaults={
                        'amount': ride.fare,
                        'method': choice(PAYMENT_METHODS),
                        'status': choice(['COMPLETED', 'PENDING']),
                        'flexpay_order_id': f'FP{datetime.now().strftime("%Y%m%d")}{randint(100000, 999999)}',
                        'created_at': ride.created_at + timedelta(minutes=randint(5, 60)),
                    }
                )
                if created:
                    count += 1
                    payments.append(payment)
        except Exception as e:
            print(f"  ✗ Error creating payment for ride {ride.id}: {e}")
    
    print(f"✅ Payments Created: {count}")
    return payments

# ============================================================================
# 8. CREATE DELIVERIES
# ============================================================================

def create_deliveries(customer_users, driver_users):
    """Create delivery records"""
    print("\n📦 Creating Deliveries...")
    
    count = 0
    delivery_statuses = ['PENDING', 'ACCEPTED', 'IN_TRANSIT', 'DEPOSITED', 'CONFIRMED', 'COMPLETED']
    
    for customer in customer_users[:len(customer_users)//2]:  # Half of customers
        try:
            customer_profile = Customer.objects.filter(user=customer).first()
            if not customer_profile:
                continue
            
            # Each customer has 1-3 deliveries
            for _ in range(randint(1, 3)):
                pickup_lat = uniform(KINSHASA_BOUNDS['min_lat'], KINSHASA_BOUNDS['max_lat'])
                pickup_lon = uniform(KINSHASA_BOUNDS['min_lon'], KINSHASA_BOUNDS['max_lon'])
                dropoff_lat = uniform(KINSHASA_BOUNDS['min_lat'], KINSHASA_BOUNDS['max_lat'])
                dropoff_lon = uniform(KINSHASA_BOUNDS['min_lon'], KINSHASA_BOUNDS['max_lon'])
                
                days_ago = randint(0, 30)
                created_at = timezone.now() - timedelta(days=days_ago)
                
                delivery, created = Delivery.objects.get_or_create(
                    customer=customer_profile,
                    pickup_latitude=Decimal(str(pickup_lat)),
                    pickup_longitude=Decimal(str(pickup_lon)),
                    created_at=created_at,
                    defaults={
                        'dropoff_latitude': Decimal(str(dropoff_lat)),
                        'dropoff_longitude': Decimal(str(dropoff_lon)),
                        'driver': Driver.objects.filter(user__in=driver_users).order_by('?').first(),
                        'status': choice(delivery_statuses),
                        'package_description': choice(['Documents', 'Books', 'Electronics', 'Clothes', 'Food']),
                        'estimated_weight': Decimal(str(round(uniform(0.5, 50.0), 1))),
                        'fare': Decimal(str(round(uniform(1000, 30000), -3))),
                    }
                )
                if created:
                    count += 1
        except Exception as e:
            print(f"  ✗ Error creating delivery for {customer.phone}: {e}")
    
    print(f"✅ Deliveries Created: {count}")

# ============================================================================
# 9. CREATE NOTIFICATIONS
# ============================================================================

def create_notifications(users_dict):
    """Create notification records"""
    print("\n🔔 Creating Notifications...")
    
    count = 0
    all_users = (users_dict['customers'] + users_dict['drivers'] + 
                 users_dict['owners'] + users_dict['admins'])
    
    for user in all_users[:20]:  # First 20 users
        try:
            for _ in range(randint(1, 3)):
                notif, created = Notification.objects.get_or_create(
                    user=user,
                    title=choice([
                        'Ride Request',
                        'Payment Received',
                        'New Delivery',
                        'Rating Received',
                        'Account Update',
                        'Promotion',
                    ]),
                    defaults={
                        'message': 'You have a new notification',
                        'notification_type': choice(['RIDE', 'PAYMENT', 'DELIVERY', 'RATING', 'SYSTEM']),
                        'is_read': choice([True, False]),
                        'created_at': timezone.now() - timedelta(hours=randint(1, 72)),
                    }
                )
                if created:
                    count += 1
        except Exception as e:
            print(f"  ✗ Error creating notification for {user.phone}: {e}")
    
    print(f"✅ Notifications Created: {count}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def run_seeding():
    """Run complete database seeding"""
    try:
        # clear_data()  # Uncomment to clear existing data
        
        users = create_users()
        create_customer_profiles(users['customers'])
        drivers = create_driver_profiles(users['drivers'])
        motorcycles = create_motorcycles(users['owners'])
        rides = create_rides(users['customers'], users['drivers'])
        payments = create_payments(rides)
        create_deliveries(users['customers'], users['drivers'])
        create_notifications(users)
        
        print("\n" + "="*80)
        print("✅ DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("="*80)
        
        print("\n📊 Summary:")
        print(f"  • Customers: {len(users['customers'])}")
        print(f"  • Drivers: {len(users['drivers'])}")
        print(f"  • Owners: {len(users['owners'])}")
        print(f"  • Admins: {len(users['admins'])}")
        print(f"  • Motorcycles: {Motorcycle.objects.count() if 'Motorcycle' in dir() else 'N/A'}")
        print(f"  • Rides: {Ride.objects.count()}")
        print(f"  • Payments: {Payment.objects.count()}")
        print(f"  • Deliveries: {Delivery.objects.count()}")
        
        print("\n🧪 Test Credentials:")
        print("  Customer: 243901000001 / testpass123")
        print("  Driver: 243902000001 / testpass123")
        print("  Owner: 243903000001 / testpass123")
        print("  Admin: 243904000001 / admin123")
        
        print("\n💡 Next Steps:")
        print("  1. Run: python manage.py runserver")
        print("  2. Navigate to: http://localhost:8000/admin/")
        print("  3. Login with admin credentials")
        print("  4. Use test.http to test API endpoints")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run_seeding()
