import os
import django
from datetime import datetime, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from users.models import Customer, Driver, Owner, Admin
from motorcycles.models import Motorcycle, Maintenance
from core.models import Location, Rating
from rides.models import Ride, Delivery
from payments.models import Payment, PricingConfig
from notifications.models import Notification, Message

User = get_user_model()

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.END}")

def get_input(prompt, default=None):
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "
    value = input(prompt).strip()
    return value if value else default

def confirm(prompt):
    response = input(f"{prompt} (y/n): ").strip().lower()
    return response in ['y', 'yes', 'oui', 'o']

# ============================================================================
# USER CREATION
# ============================================================================

def create_user_interactive():
    print_header("CREATE NEW USER")
    
    email = get_input("Email")
    if not email:
        print_error("Email is required!")
        return
    
    # Check if user exists
    if User.objects.filter(email=email).exists():
        print_warning(f"User {email} already exists!")
        return
    
    phone = get_input("Phone", "+243999000000")
    password = get_input("Password", "test1234")
    
    print("\nAvailable roles:")
    print("  1. CUSTOMER")
    print("  2. DRIVER")
    print("  3. OWNER")
    print("  4. ADMIN")
    role_choice = get_input("Choose role (1-4)", "1")
    
    roles = {'1': 'CUSTOMER', '2': 'DRIVER', '3': 'OWNER', '4': 'ADMIN'}
    role = roles.get(role_choice, 'CUSTOMER')
    
    # Create user
    user = User.objects.create(
        email=email,
        phone=phone,
        role=role,
        is_active=True,
        is_verified=True
    )
    user.set_password(password)
    user.save()
    
    print_success(f"User created: {email} / {password}")
    
    # Create profile based on role
    if role == 'CUSTOMER':
        national_id = get_input("National ID", f"CUST{user.id:03d}")
        Customer.objects.create(user=user, national_id=national_id)
        print_success(f"Customer profile created with ID: {national_id}")
    
    elif role == 'DRIVER':
        national_id = get_input("National ID", f"DRV{user.id:03d}-NAT")
        driver_license = get_input("Driver License", f"DRV{user.id:03d}")
        driver = Driver.objects.create(
            user=user,
            national_id=national_id,
            driver_license=driver_license,
            is_available=True,
            rating=Decimal('5.00')
        )
        print_success(f"Driver profile created with license: {driver_license}")
    
    elif role == 'OWNER':
        national_id = get_input("National ID", f"OWN{user.id:03d}")
        company_name = get_input("Company Name", "Wewa Motos SARL")
        Owner.objects.create(
            user=user,
            national_id=national_id,
            company_name=company_name
        )
        print_success(f"Owner profile created: {company_name}")
    
    elif role == 'ADMIN':
        Admin.objects.create(user=user)
        print_success("Admin profile created")

# ============================================================================
# LOCATION CREATION
# ============================================================================

def create_location_interactive():
    print_header("CREATE NEW LOCATION")
    
    address = get_input("Address")
    if not address:
        print_error("Address is required!")
        return
    
    latitude = get_input("Latitude", "-4.321")
    longitude = get_input("Longitude", "15.307")
    
    try:
        latitude = Decimal(latitude)
        longitude = Decimal(longitude)
        
        # Validate bounds
        if not (-90 <= latitude <= 90):
            print_error("Latitude must be between -90 and 90")
            return
        if not (-180 <= longitude <= 180):
            print_error("Longitude must be between -180 and 180")
            return
        
        location = Location.objects.create(
            latitude=latitude,
            longitude=longitude,
            address=address
        )
        print_success(f"Location created: {address} ({latitude}, {longitude})")
        return location
    
    except Exception as e:
        print_error(f"Error creating location: {str(e)}")

# ============================================================================
# MOTORCYCLE CREATION
# ============================================================================

def create_motorcycle_interactive():
    print_header("CREATE NEW MOTORCYCLE")
    
    # Check if owners exist
    if Owner.objects.count() == 0:
        print_warning("No owners found! Create an owner first.")
        return
    
    plate_number = get_input("Plate Number", f"KIN-{Motorcycle.objects.count() + 1:03d}")
    
    # Check if plate exists
    if Motorcycle.objects.filter(plate_number=plate_number).exists():
        print_warning(f"Motorcycle with plate {plate_number} already exists!")
        return
    
    brand = get_input("Brand", "Honda")
    color = get_input("Color", "Rouge")
    
    # Select owner
    print("\nAvailable Owners:")
    owners = Owner.objects.all()
    for i, owner in enumerate(owners, 1):
        print(f"  {i}. {owner.user.email} - {owner.company_name or 'N/A'}")
    
    owner_choice = int(get_input("Select owner (number)", "1"))
    owner = owners[owner_choice - 1] if 0 < owner_choice <= len(owners) else owners[0]
    
    # Ask about driver assignment
    if confirm("Assign a driver now?"):
        drivers = Driver.objects.all()
        if drivers.count() == 0:
            print_warning("No drivers found!")
            assigned_driver = None
        else:
            print("\nAvailable Drivers:")
            for i, driver in enumerate(drivers, 1):
                status = "✓ Assigned" if hasattr(driver, 'motorcycle') else "○ Available"
                print(f"  {i}. {driver.user.email} - {status}")
            
            driver_choice = int(get_input("Select driver (number, 0 for none)", "0"))
            assigned_driver = drivers[driver_choice - 1] if 0 < driver_choice <= len(drivers) else None
    else:
        assigned_driver = None
    
    # Create motorcycle
    motorcycle = Motorcycle.objects.create(
        owner=owner,
        plate_number=plate_number,
        brand=brand,
        color=color,
        assigned_driver=assigned_driver,
        is_active=True
    )
    
    print_success(f"Motorcycle created: {plate_number} - {brand} ({color})")
    if assigned_driver:
        print_info(f"Assigned to: {assigned_driver.user.email}")

# ============================================================================
# RIDE CREATION
# ============================================================================

def create_ride_interactive():
    print_header("CREATE NEW RIDE")
    
    # Check prerequisites
    if Customer.objects.count() == 0:
        print_warning("No customers found! Create a customer first.")
        return
    if Location.objects.count() < 2:
        print_warning("Need at least 2 locations! Create locations first.")
        return
    
    # Select customer
    print("Available Customers:")
    customers = Customer.objects.all()
    for i, customer in enumerate(customers, 1):
        print(f"  {i}. {customer.user.email}")
    
    customer_choice = int(get_input("Select customer (number)", "1"))
    customer = customers[customer_choice - 1] if 0 < customer_choice <= len(customers) else customers[0]
    
    # Select pickup location
    print("\nAvailable Locations (Pickup):")
    locations = Location.objects.all()
    for i, loc in enumerate(locations, 1):
        print(f"  {i}. {loc.address}")
    
    pickup_choice = int(get_input("Select pickup location (number)", "1"))
    pickup_location = locations[pickup_choice - 1] if 0 < pickup_choice <= len(locations) else locations[0]
    
    # Select destination
    print("\nAvailable Locations (Destination):")
    for i, loc in enumerate(locations, 1):
        if loc != pickup_location:
            print(f"  {i}. {loc.address}")
    
    dest_choice = int(get_input("Select destination (number)", "2"))
    destination = locations[dest_choice - 1] if 0 < dest_choice <= len(locations) else locations[1]
    
    # Ride details
    estimated_price = Decimal(get_input("Estimated Price (CDF)", "2500"))
    distance = Decimal(get_input("Distance (km)", "5.5"))
    
    # Select status
    print("\nRide Status:")
    print("  1. PENDING")
    print("  2. ACCEPTED")
    print("  3. IN_PROGRESS")
    print("  4. COMPLETED")
    print("  5. CANCELLED")
    status_choice = get_input("Select status (1-5)", "1")
    statuses = {'1': 'PENDING', '2': 'ACCEPTED', '3': 'IN_PROGRESS', '4': 'COMPLETED', '5': 'CANCELLED'}
    status = statuses.get(status_choice, 'PENDING')
    
    # Driver assignment (if not PENDING)
    driver = None
    if status != 'PENDING':
        drivers = Driver.objects.all()
        if drivers.count() > 0:
            print("\nAvailable Drivers:")
            for i, drv in enumerate(drivers, 1):
                print(f"  {i}. {drv.user.email}")
            
            driver_choice = int(get_input("Select driver (number)", "1"))
            driver = drivers[driver_choice - 1] if 0 < driver_choice <= len(drivers) else drivers[0]
    
    # Create ride
    ride_data = {
        'customer': customer,
        'driver': driver,
        'pickup_location': pickup_location,
        'destination': destination,
        'estimated_price': estimated_price,
        'distance': distance,
        'status': status,
        'request_time': timezone.now()
    }
    
    if status in ['ACCEPTED', 'IN_PROGRESS', 'COMPLETED']:
        ride_data['accepted_time'] = timezone.now()
    
    if status in ['IN_PROGRESS', 'COMPLETED']:
        ride_data['start_time'] = timezone.now()
    
    if status == 'COMPLETED':
        ride_data['end_time'] = timezone.now()
        ride_data['final_price'] = estimated_price
    
    ride = Ride.objects.create(**ride_data)
    print_success(f"Ride created: #{ride.id} - {status}")
    print_info(f"From: {pickup_location.address}")
    print_info(f"To: {destination.address}")
    print_info(f"Price: {estimated_price} CDF")
    
    # Create payment if completed
    if status == 'COMPLETED' and confirm("Create payment for this ride?"):
        create_payment_for_ride(ride)

# ============================================================================
# PAYMENT CREATION
# ============================================================================

def create_payment_for_ride(ride):
    print("\nPayment Methods:")
    print("  1. CASH")
    print("  2. MOBILE_MONEY")
    print("  3. CARD")
    print("  4. WALLET")
    
    method_choice = get_input("Select payment method (1-4)", "1")
    methods = {'1': 'CASH', '2': 'MOBILE_MONEY', '3': 'CARD', '4': 'WALLET'}
    method = methods.get(method_choice, 'CASH')
    
    payment = Payment.objects.create(
        ride=ride,
        amount=ride.final_price or ride.estimated_price,
        method=method,
        status='COMPLETED',
        transaction_id=f'TXN{ride.id:06d}'
    )
    
    print_success(f"Payment created: {payment.amount} CDF - {method}")

# ============================================================================
# NOTIFICATION CREATION
# ============================================================================

def create_notification_interactive():
    print_header("CREATE NEW NOTIFICATION")
    
    # Check if users exist
    if User.objects.count() == 0:
        print_warning("No users found! Create a user first.")
        return
    
    # Select user
    print("Available Users:")
    users = User.objects.all()
    for i, user in enumerate(users, 1):
        print(f"  {i}. {user.email} ({user.role})")
    
    user_choice = int(get_input("Select user (number)", "1"))
    user = users[user_choice - 1] if 0 < user_choice <= len(users) else users[0]
    
    # Notification details
    title = get_input("Notification Title", "Test Notification")
    message = get_input("Notification Message", "This is a test notification")
    
    print("\nNotification Types:")
    print("  1. SYSTEM")
    print("  2. RIDE_REQUEST")
    print("  3. RIDE_ACCEPTED")
    print("  4. RIDE_COMPLETED")
    print("  5. PAYMENT_RECEIVED")
    
    type_choice = get_input("Select type (1-5)", "1")
    types = {'1': 'SYSTEM', '2': 'RIDE_REQUEST', '3': 'RIDE_ACCEPTED', '4': 'RIDE_COMPLETED', '5': 'PAYMENT_RECEIVED'}
    notif_type = types.get(type_choice, 'SYSTEM')
    
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        type=notif_type,
        is_read=False
    )
    
    print_success(f"Notification created for {user.email}")

# ============================================================================
# MESSAGE CREATION
# ============================================================================

def create_message_interactive():
    print_header("CREATE NEW MESSAGE")
    
    # Check if users exist
    if User.objects.count() < 2:
        print_warning("Need at least 2 users! Create more users first.")
        return
    
    # Select sender
    print("Available Users (Sender):")
    users = User.objects.all()
    for i, user in enumerate(users, 1):
        print(f"  {i}. {user.email} ({user.role})")
    
    sender_choice = int(get_input("Select sender (number)", "1"))
    sender = users[sender_choice - 1] if 0 < sender_choice <= len(users) else users[0]
    
    # Select recipient (exclude sender)
    print("\nAvailable Users (Recipient):")
    recipients = [u for u in users if u != sender]
    for i, user in enumerate(recipients, 1):
        print(f"  {i}. {user.email} ({user.role})")
    
    recipient_choice = int(get_input("Select recipient (number)", "1"))
    recipient = recipients[recipient_choice - 1] if 0 < recipient_choice <= len(recipients) else recipients[0]
    
    # Message content
    content = get_input("Message content", "Hello! This is a test message.")
    
    # Optional: Link to a ride
    link_ride = confirm("Link to a ride?")
    ride = None
    if link_ride and Ride.objects.count() > 0:
        print("\nAvailable Rides:")
        rides = Ride.objects.all()[:10]
        for i, r in enumerate(rides, 1):
            print(f"  {i}. Ride #{r.id} - {r.status} ({r.estimated_price} CDF)")
        
        ride_choice = int(get_input("Select ride (number, 0 for none)", "0"))
        ride = rides[ride_choice - 1] if 0 < ride_choice <= len(rides) else None
    
    # Create message (this will automatically create a notification via signal)
    message = Message.objects.create(
        sender=sender,
        recipient=recipient,
        content=content,
        ride=ride,
        is_read=False
    )
    
    print_success(f"Message created: {sender.email} → {recipient.email}")
    print_info(f"Content: {content[:50]}{'...' if len(content) > 50 else ''}")
    print_info("✨ Automatic notification created for recipient!")

# ============================================================================
# STATISTICS
# ============================================================================

def show_statistics():
    print_header("DATABASE STATISTICS")
    
    print(f"  👥 Total Users:      {User.objects.count()}")
    print(f"  🛵 Customers:        {Customer.objects.count()}")
    print(f"  🏍️  Drivers:          {Driver.objects.count()}")
    print(f"  🏢 Owners:           {Owner.objects.count()}")
    print(f"  👑 Admins:           {Admin.objects.count()}")
    print(f"  🏍️  Motorcycles:      {Motorcycle.objects.count()}")
    print(f"  📍 Locations:        {Location.objects.count()}")
    print(f"  🚗 Rides:            {Ride.objects.count()}")
    print(f"  📦 Deliveries:       {Delivery.objects.count()}")
    print(f"  💳 Payments:         {Payment.objects.count()}")
    print(f"  🔔 Notifications:    {Notification.objects.count()}")
    print(f"  💬 Messages:         {Message.objects.count()}")
    print(f"  ⭐ Ratings:          {Rating.objects.count()}")
    print(f"  🔧 Maintenance:      {Maintenance.objects.count()}")
    
    if User.objects.count() > 0:
        print("\n📋 TEST ACCOUNTS:")
        for user in User.objects.all()[:10]:
            print(f"  {user.email} - {user.role}")

# ============================================================================
# MAIN MENU
# ============================================================================

def main_menu():
    print_header("WEWA PLATFORM - MANUAL TEST DATA CREATOR")
    
    print("What would you like to create?\n")
    print("  1. Create User (Customer/Driver/Owner/Admin)")
    print("  2. Create Location")
    print("  3. Create Motorcycle")
    print("  4. Create Ride")
    print("  5. Create Message (auto-creates notification)")
    print("  6. Create Notification")
    print("  7. Show Statistics")
    print("  0. Exit")
    
    choice = get_input("\nSelect option (0-7)")
    
    if choice == '1':
        create_user_interactive()
    elif choice == '2':
        create_location_interactive()
    elif choice == '3':
        create_motorcycle_interactive()
    elif choice == '4':
        create_ride_interactive()
    elif choice == '5':
        create_message_interactive()
    elif choice == '6':
        create_notification_interactive()
    elif choice == '7':
        show_statistics()
    elif choice == '0':
        print_success("Goodbye!")
        return False
    else:
        print_warning("Invalid option!")
    
    return True

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    try:
        print_info("Starting manual test data creator...")
        print_info("Press Ctrl+C at any time to exit\n")
        
        while True:
            if not main_menu():
                break
            
            if not confirm("\nCreate more data?"):
                break
        
        print("\n" + "="*70)
        show_statistics()
        print("="*70 + "\n")
        
    except KeyboardInterrupt:
        print("\n\n" + Colors.YELLOW + "Interrupted by user. Goodbye!" + Colors.END)
    except Exception as e:
        print_error(f"Error: {str(e)}")
