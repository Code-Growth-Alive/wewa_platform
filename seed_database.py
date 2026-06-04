import os
import sys
from decimal import Decimal

import django
from django.db import transaction
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "main.settings")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from users.models import User, Customer, Driver, Owner, Admin, OwnerDriverRelation
from motorcycles.models import Motorcycle, Maintenance
from core.models import Location, Promotion
from payments.models import PricingConfig, Payment, Revenue
from rides.models import Ride, Delivery
from notifications.models import Notification, Message, SOS, Rating

PASSWORD = "test1234"
EMAIL_DOMAIN = "wwewa.com"
PHONE_BASE = "+243900"

USERS_CONFIG = {
    "ADMIN": {"count": 2, "phone_start": "000", "is_staff": True, "is_verified": True, "is_superuser": True},
    "OWNER": {"count": 3, "phone_start": "100", "is_verified": True},
    "DRIVER": {"count": 5, "phone_start": "200", "is_verified": True},
    "CUSTOMER": {"count": 8, "phone_start": "300", "is_verified": True},
}

MOTORCYCLE_BRANDS = ["Honda", "Yamaha", "Suzuki", "Bajaj", "TVS"]
MOTORCYCLE_COLORS = ["Rouge", "Bleu", "Noir", "Blanc", "Gris"]

LOCATIONS = [
    {"lat": -4.321, "lon": 15.312, "addr": "Gombe, Kinshasa"},
    {"lat": -4.331, "lon": 15.322, "addr": "Limete, Kinshasa"},
    {"lat": -4.341, "lon": 15.302, "addr": "Kintambo, Kinshasa"},
    {"lat": -4.311, "lon": 15.332, "addr": "Barumbu, Kinshasa"},
    {"lat": -4.351, "lon": 15.292, "addr": "Ngaliema, Kinshasa"},
    {"lat": -4.301, "lon": 15.342, "addr": "Kisenso, Kinshasa"},
    {"lat": -4.361, "lon": 15.282, "addr": "Mont-Ngafula, Kinshasa"},
    {"lat": -4.291, "lon": 15.352, "addr": "Matete, Kinshasa"},
]

RIDE_STATUSES = ["PENDING", "ACCEPTED", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
DELIVERY_STATUSES = ["PENDING", "ACCEPTED", "PICKED_UP", "IN_TRANSIT", "DELIVERED", "CANCELLED"]
SERVICE_TYPES = ["standard", "premium", "economique"]


def clean_existing():
    tables = [
        Rating, SOS, Message, Notification,
        Payment, Revenue, Ride, Delivery,
        Maintenance, Motorcycle, OwnerDriverRelation,
        Customer, Driver, Owner, Admin,
        User, Location, Promotion, PricingConfig,
    ]
    for m in tables:
        m.objects.all().delete()
    print("  Cleared existing data")


def create_users():
    all_users = {}
    for role, cfg in USERS_CONFIG.items():
        role_users = []
        for i in range(1, cfg["count"] + 1):
            username = f"{role.title()}{i}"
            phone = f"{PHONE_BASE}{cfg['phone_start']}{i:02d}"
            user = User.objects.create_user(
                phone=phone,
                password=PASSWORD,
                username=username,
                email=f"{username}@{EMAIL_DOMAIN}",
                role=role,
                is_verified=cfg.get("is_verified", False),
                is_staff=cfg.get("is_staff", False),
                is_superuser=cfg.get("is_superuser", False),
            )
            role_users.append(user)
        all_users[role] = role_users
        print(f"  Created {len(role_users)} {role} users")
    return all_users


def create_profiles(users):
    profiles = {"customers": {}, "drivers": {}, "owners": {}, "admins": {}}
    for user in users.get("CUSTOMER", []):
        p = Customer.objects.create(user=user, national_id=f"NAT-CUS-{user.id:04d}", rating=Decimal("4.0"), total_rides=0)
        profiles["customers"][user.id] = p

    for user in users.get("DRIVER", []):
        p = Driver.objects.create(
            user=user,
            national_id=f"NAT-DRV-{user.id:04d}",
            driver_license=f"LIC-{user.id:05d}",
            rating=Decimal("4.0"),
            is_available=True,
            total_rides=0,
            current_latitude=Decimal("-4.320"),
            current_longitude=Decimal("15.310"),
        )
        profiles["drivers"][user.id] = p

    for user in users.get("OWNER", []):
        p = Owner.objects.create(user=user, national_id=f"NAT-OWN-{user.id:04d}", company_name=f"{user.username} Motors SARL")
        profiles["owners"][user.id] = p

    for user in users.get("ADMIN", []):
        p = Admin.objects.create(user=user, permissions={"all": True})
        profiles["admins"][user.id] = p

    print("  Created profiles for all users")
    return profiles


def create_motorcycles(profiles):
    owners = list(profiles["owners"].values())
    drivers = list(profiles["drivers"].values())
    created = []
    idx = 0
    assigned_drivers = set()
    for owner in owners:
        for _ in range(2):
            brand = MOTORCYCLE_BRANDS[idx % len(MOTORCYCLE_BRANDS)]
            color = MOTORCYCLE_COLORS[idx % len(MOTORCYCLE_COLORS)]
            plate = f"PLT-{owner.id:02d}-{idx + 1:03d}"
            driver_user_id = list(profiles["drivers"].keys())[idx % len(drivers)] if drivers else None
            assigned = profiles["drivers"].get(driver_user_id) if driver_user_id not in assigned_drivers else None
            if driver_user_id:
                assigned_drivers.add(driver_user_id)
            m = Motorcycle.objects.create(owner=owner, assigned_driver=assigned, plate_number=plate, brand=brand, color=color, is_active=True)
            created.append(m)
            idx += 1
    print(f"  Created {len(created)} motorcycles")
    return created


def create_locations():
    created = []
    for loc in LOCATIONS:
        l = Location.objects.create(latitude=loc["lat"], longitude=loc["lon"], address=loc["addr"])
        created.append(l)
    print(f"  Created {len(created)} locations")
    return created


def ensure_pricing():
    config, _ = PricingConfig.objects.get_or_create(name="Configuration Standard", defaults={"is_active": True})
    print("  Pricing config ready")
    return config


def create_promotions():
    now = timezone.now()
    promos = [
        {"code": "WELCOME10", "discount": Decimal("10.00"), "valid_from": now, "valid_to": now + timezone.timedelta(days=30), "type": "DISCOUNT", "is_active": True, "max_uses": 100},
        {"code": "RIDE20", "discount": Decimal("20.00"), "valid_from": now, "valid_to": now + timezone.timedelta(days=15), "type": "DISCOUNT", "is_active": True, "max_uses": 50},
        {"code": "BONUS5", "discount": Decimal("5.00"), "valid_from": now, "valid_to": now + timezone.timedelta(days=60), "type": "BONUS", "is_active": True, "max_uses": 200},
    ]
    created = [Promotion.objects.create(**p) for p in promos]
    print(f"  Created {len(created)} promotions")
    return created


def create_relations(profiles, motorcycles):
    owners = list(profiles["owners"].values())
    drivers = list(profiles["drivers"].values())
    created = []
    for i, driver in enumerate(drivers):
        owner = owners[i % len(owners)]
        moto = next((m for m in motorcycles if m.assigned_driver == driver), None)
        rel = OwnerDriverRelation.objects.create(owner=owner, driver=driver, accepted=True, moto_assigned=moto)
        created.append(rel)
    print(f"  Created {len(created)} owner-driver relations")
    return created


def create_maintenances(motorcycles):
    now = timezone.now()
    types = ["ROUTINE", "REPAIR", "INSPECTION"]
    statuses = ["SCHEDULED", "COMPLETED", "IN_PROGRESS"]
    created = []
    for i, moto in enumerate(motorcycles[:4]):
        m = Maintenance.objects.create(
            motorcycle=moto,
            type=types[i % len(types)],
            status=statuses[i % len(statuses)],
            description=f"Maintenance {types[i % len(types)]} for {moto.plate_number}",
            cost=Decimal(f"{50 + i * 25}.00"),
            scheduled_date=now + timezone.timedelta(days=i),
            completed_date=now + timezone.timedelta(days=i - 1) if i % 2 == 0 else None,
            mechanic_name=f"Mecanicien {i + 1}",
            garage_name=f"Garage Central {i + 1}",
        )
        created.append(m)
    print(f"  Created {len(created)} maintenance records")
    return created


def create_rides(profiles, locations):
    now = timezone.now()
    customers = list(profiles["customers"].values())
    drivers = list(profiles["drivers"].values())
    created = []
    for i in range(10):
        customer = customers[i % len(customers)]
        driver = drivers[i % len(drivers)] if i % 3 != 0 else None
        pickup = locations[i % len(locations)]
        dest = locations[(i + 2) % len(locations)]
        status = RIDE_STATUSES[i % len(RIDE_STATUSES)]
        price = Decimal(f"{1500 + i * 250}.00")
        ride = Ride.objects.create(
            customer=customer,
            driver=driver,
            pickup_location=pickup,
            destination=dest,
            estimated_price=price,
            final_price=price if status == "COMPLETED" else None,
            distance=Decimal(f"{2.5 + i * 0.8:.1f}"),
            duration_min=Decimal(f"{10 + i * 3}"),
            service_type=SERVICE_TYPES[i % len(SERVICE_TYPES)],
            request_time=now - timezone.timedelta(hours=i * 2),
            accepted_time=now - timezone.timedelta(hours=i * 2 - 1) if driver and status not in ["PENDING", "CANCELLED"] else None,
            start_time=now - timezone.timedelta(hours=i * 2 - 2) if driver and status in ["IN_PROGRESS", "COMPLETED"] else None,
            end_time=now - timezone.timedelta(hours=i * 2 - 3) if status == "COMPLETED" else None,
            status=status,
            cancellation_reason="Client annulé" if status == "CANCELLED" else None,
        )
        created.append(ride)
    print(f"  Created {len(created)} rides")
    return created


def create_deliveries(profiles, locations):
    now = timezone.now()
    customers = list(profiles["customers"].values())
    drivers = list(profiles["drivers"].values())
    created = []
    for i in range(5):
        customer = customers[i % len(customers)]
        driver = drivers[i % len(drivers)] if i % 2 == 0 else None
        pickup = locations[(i + 3) % len(locations)]
        delivery = locations[(i + 5) % len(locations)]
        status = DELIVERY_STATUSES[i % len(DELIVERY_STATUSES)]
        d = Delivery.objects.create(
            customer=customer,
            driver=driver,
            pickup_point=pickup,
            delivery_point=delivery,
            cost=Decimal(f"{2000 + i * 300}.00"),
            distance=Decimal(f"{3.0 + i * 1.2:.1f}"),
            order_time=now - timezone.timedelta(hours=i * 3),
            accepted_time=now - timezone.timedelta(hours=i * 3 - 1) if driver else None,
            pickup_time=now - timezone.timedelta(hours=i * 3 - 2) if driver and status in ["PICKED_UP", "IN_TRANSIT", "DELIVERED"] else None,
            delivery_time=now - timezone.timedelta(hours=i * 3 - 3) if status == "DELIVERED" else None,
            estimated_delivery_time=now + timezone.timedelta(hours=2),
            status=status,
            package_description=f"Colis #{i + 1} - Documents et objets divers",
            recipient_name=f"Destinataire {i + 1}",
            recipient_phone=f"+243980{i:04d}",
        )
        created.append(d)
    print(f"  Created {len(created)} deliveries")
    return created


def create_payments(rides, deliveries, promotions):
    now = timezone.now()
    created = []
    for ride in rides:
        if ride.status == "COMPLETED":
            promo = promotions[ride.id % len(promotions)] if ride.id % 2 == 0 else None
            p = Payment.objects.create(
                ride=ride,
                amount=ride.final_price or ride.estimated_price,
                method=["CASH", "MOBILE_MONEY", "CARD"][ride.id % 3],
                status="COMPLETED",
                transaction_id=f"TXN-{ride.id:06d}",
                payment_date=ride.end_time or now,
                promotion=promo,
                discount_amount=promo.discount if promo else Decimal("0"),
                payment_gateway="cash" if ride.id % 2 == 0 else "flexpay",
            )
            created.append(p)
    for delivery in deliveries:
        if delivery.status == "DELIVERED":
            p = Payment.objects.create(
                delivery=delivery,
                amount=delivery.cost,
                method=["CASH", "MOBILE_MONEY"][delivery.id % 2],
                status="COMPLETED",
                transaction_id=f"TXN-D{delivery.id:06d}",
                payment_date=delivery.delivery_time or now,
            )
            created.append(p)
    print(f"  Created {len(created)} payments")
    return created


def create_notifications(users, rides, deliveries):
    now = timezone.now()
    created = []
    all_users = users["ADMIN"] + users["OWNER"] + users["DRIVER"] + users["CUSTOMER"]
    for i, user in enumerate(all_users):
        n = Notification.objects.create(
            user=user,
            type=["RIDE_REQUEST", "PAYMENT_CONFIRMED", "NEW_MESSAGE", "SYSTEM", "PROMOTION"][i % 5],
            title=f"Notification {i + 1}",
            message=f"Ceci est une notification de test pour {user.username}",
            is_read=i % 3 == 0,
            sent_at=now - timezone.timedelta(hours=i),
            read_at=now - timezone.timedelta(hours=i - 1) if i % 3 == 0 else None,
            ride=rides[i % len(rides)] if rides else None,
        )
        created.append(n)
    print(f"  Created {len(created)} notifications")
    return created


def create_messages(users, rides):
    now = timezone.now()
    created = []
    for i in range(6):
        sender = users["DRIVER"][i % len(users["DRIVER"])]
        recipient = users["CUSTOMER"][i % len(users["CUSTOMER"])]
        m = Message.objects.create(
            sender=sender,
            recipient=recipient,
            content=f"Message de test #{i + 1}: Bonjour, je suis bien arrivé.",
            is_read=i % 2 == 0,
            ride=rides[i % len(rides)] if rides else None,
            sent_at=now - timezone.timedelta(hours=i),
            read_at=now - timezone.timedelta(hours=i - 1) if i % 2 == 0 else None,
        )
        created.append(m)
    print(f"  Created {len(created)} messages")
    return created


def create_sos(users, profiles, locations, rides):
    now = timezone.now()
    created = []
    admins = list(profiles["admins"].values())
    for i in range(3):
        user = users["DRIVER"][i % len(users["DRIVER"])]
        s = SOS.objects.create(
            user=user,
            location=locations[i % len(locations)],
            status=["ACTIVE", "RESOLVED", "FALSE_ALARM"][i],
            description=f"Alerte SOS test #{i + 1}",
            triggered_at=now - timezone.timedelta(hours=i * 4),
            resolved_at=now - timezone.timedelta(hours=i * 4 - 1) if i > 0 else None,
            ride=rides[i % len(rides)] if rides else None,
            responder=admins[i % len(admins)] if i > 0 else None,
            resolution_notes=f"Résolution test #{i + 1}" if i > 0 else None,
        )
        created.append(s)
    print(f"  Created {len(created)} SOS alerts")
    return created


def create_ratings(users, rides, deliveries):
    created = []
    for i in range(6):
        rater = users["CUSTOMER"][i % len(users["CUSTOMER"])]
        rated = users["DRIVER"][i % len(users["DRIVER"])]
        ride = rides[i % len(rides)] if i % 2 == 0 else None
        delivery = deliveries[i % len(deliveries)] if i % 2 != 0 and deliveries else None
        if not ride and not delivery:
            continue
        r = Rating.objects.create(
            rater=rater,
            rated=rated,
            score=[5, 4, 3, 5, 4, 2][i],
            comment=f"Très bonne course #{i + 1}" if i % 2 == 0 else None,
            ride=ride,
            delivery=delivery,
        )
        created.append(r)
    print(f"  Created {len(created)} ratings")
    return created


def print_summary(users):
    all_models = [
        ("Users", User),
        ("Customers", Customer),
        ("Drivers", Driver),
        ("Owners", Owner),
        ("Admins", Admin),
        ("Motorcycles", Motorcycle),
        ("Maintenances", Maintenance),
        ("Locations", Location),
        ("Promotions", Promotion),
        ("Owner-Driver Relations", OwnerDriverRelation),
        ("Rides", Ride),
        ("Deliveries", Delivery),
        ("Payments", Payment),
        ("Notifications", Notification),
        ("Messages", Message),
        ("SOS Alerts", SOS),
        ("Ratings", Rating),
    ]
    print("\n" + "=" * 60)
    print("DATABASE SEEDED SUCCESSFULLY")
    print("=" * 60)
    print(f"\nPassword for ALL users: {PASSWORD}")
    print(f"Email domain: @{EMAIL_DOMAIN}\n")
    print("-" * 60)
    print(f"{'Role':<12} {'Username':<14} {'Email':<25} {'Phone':<15}")
    print("-" * 60)
    for role, user_list in users.items():
        for u in user_list:
            print(f"{role:<12} {u.username:<14} {u.email:<25} {u.phone:<15}")
    print("-" * 60)
    print(f"\n{'Table':<30} {'Count':<10}")
    print("-" * 40)
    for name, model in all_models:
        print(f"{name:<30} {model.objects.count():<10}")


@transaction.atomic
def seed():
    clean_existing()
    users = create_users()
    profiles = create_profiles(users)
    locations = create_locations()
    ensure_pricing()
    motorcycles = create_motorcycles(profiles)
    promotions = create_promotions()
    create_relations(profiles, motorcycles)
    create_maintenances(motorcycles)
    rides = create_rides(profiles, locations)
    deliveries = create_deliveries(profiles, locations)
    create_payments(rides, deliveries, promotions)
    create_notifications(users, rides, deliveries)
    create_messages(users, rides)
    create_sos(users, profiles, locations, rides)
    create_ratings(users, rides, deliveries)
    print_summary(users)


if __name__ == "__main__":
    seed()
