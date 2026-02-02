#!/usr/bin/env python3
"""
Test script for online API on cPanel
"""
import requests
import json

# ⚙️ CONFIGURATION - Change this to your cPanel domain
API_BASE_URL = "https://wewa.havenportail.com"  # Change to your actual domain
# or use IP if no domain yet: "http://your-server-ip"

def print_result(title, success, data=None, error=None):
    """Print formatted test result"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"\n{status} {title}")
    if data:
        print(f"   Response: {json.dumps(data, indent=2)}")
    if error:
        print(f"   Error: {error}")

def test_api_root():
    """Test API root endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/docs", timeout=10)
        print_result(
            "API Root",
            response.status_code == 200,
            response.json() if response.status_code == 200 else None,
            f"Status {response.status_code}" if response.status_code != 200 else None
        )
        return response.status_code == 200
    except Exception as e:
        print_result("API Root", False, error=str(e))
        return False

def test_login(email="customer@test.com", password="test1234"):
    """Test login endpoint"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/auth/login/",
            json={"email": email, "password": password},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            token = data.get('tokens', {}).get('access') or data.get('access')
            print_result("Login", True, {"token": token[:50] + "..." if token else None})
            return token
        else:
            print_result("Login", False, error=f"Status {response.status_code}: {response.text[:200]}")
            return None
    except Exception as e:
        print_result("Login", False, error=str(e))
        return None

def test_notifications(token):
    """Test notifications endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE_URL}/api/notifications/", headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', data) if isinstance(data, dict) else data
            count = len(results) if isinstance(results, list) else 0
            print_result("Notifications", True, {"count": count, "sample": results[0] if count > 0 else None})
            return True
        else:
            print_result("Notifications", False, error=f"Status {response.status_code}")
            return False
    except Exception as e:
        print_result("Notifications", False, error=str(e))
        return False

def test_locations(token):
    """Test locations endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE_URL}/api/rides/locations/", headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', data) if isinstance(data, dict) else data
            count = len(results) if isinstance(results, list) else 0
            print_result("Locations", True, {"count": count})
            return True
        else:
            print_result("Locations", False, error=f"Status {response.status_code}")
            return False
    except Exception as e:
        print_result("Locations", False, error=str(e))
        return False

def test_motorcycles(token):
    """Test motorcycles endpoint"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{API_BASE_URL}/api/motorcycles/", headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', data) if isinstance(data, dict) else data
            count = len(results) if isinstance(results, list) else 0
            print_result("Motorcycles", True, {"count": count})
            return True
        else:
            print_result("Motorcycles", False, error=f"Status {response.status_code}")
            return False
    except Exception as e:
        print_result("Motorcycles", False, error=str(e))
        return False

def test_create_ride(token):
    """Test ride creation"""
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        ride_data = {
            "pickup_location": {
                "latitude": -4.321,
                "longitude": 15.307,
                "address": "Avenue de la Liberation, Kinshasa"
            },
            "destination": {
                "latitude": -4.331,
                "longitude": 15.317,
                "address": "Gombe Centre, Kinshasa"
            }
        }
        response = requests.post(
            f"{API_BASE_URL}/api/rides/",
            headers=headers,
            json=ride_data,
            timeout=10
        )
        
        if response.status_code in [200, 201]:
            data = response.json()
            print_result("Create Ride", True, {
                "ride_id": data.get('id'),
                "price": data.get('estimated_price'),
                "status": data.get('status')
            })
            return True
        else:
            print_result("Create Ride", False, error=f"Status {response.status_code}: {response.text[:200]}")
            return False
    except Exception as e:
        print_result("Create Ride", False, error=str(e))
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 WEWA Platform API Tests")
    print("=" * 60)
    print(f"Testing: {API_BASE_URL}")
    
    # Test 1: API Root
    """if not test_api_root():
        print("\n❌ API is not accessible. Check your URL and try again.")
        return"""
    
    # Test 2: Login
    token = test_login()
    if not token:
        print("\n❌ Login failed. Make sure test data exists on server.")
        print("   Run: cd ~/wewa_platform/backend && python create_test_data.py")
        return
    
    # Test 3: Notifications
    test_notifications(token)
    
    # Test 4: Locations
    test_locations(token)
    
    # Test 5: Motorcycles
    test_motorcycles(token)
    
    # Test 6: Create Ride
    test_create_ride(token)
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("=" * 60)

if __name__ == "__main__":
    # Check if requests is installed
    try:
        import requests
    except ImportError:
        print("❌ 'requests' library not found.")
        print("   Install it: pip install requests")
        exit(1)
    
    main()
