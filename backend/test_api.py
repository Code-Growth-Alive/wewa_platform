"""
Script de test automatisé pour tous les endpoints de l'API Wewa Platform
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

class APITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.token = None
        self.customer_token = None
        self.driver_token = None
        self.test_results = []
        
    def print_test(self, name, passed, response=None):
        """Afficher le résultat d'un test"""
        status = f"{Colors.GREEN}✓ PASS{Colors.END}" if passed else f"{Colors.RED}✗ FAIL{Colors.END}"
        print(f"{status} - {name}")
        if not passed and response:
            print(f"  {Colors.YELLOW}Response: {response.status_code}{Colors.END}")
            try:
                print(f"  {Colors.YELLOW}Data: {response.json()}{Colors.END}")
            except:
                print(f"  {Colors.YELLOW}Data: {response.text[:200]}{Colors.END}")
        self.test_results.append((name, passed))
        
    def test_pricing_config_active(self):
        """Test: Get active pricing configuration"""
        try:
            response = requests.get(
                f"{self.base_url}/pricing-configs/active/",
                headers={"Authorization": f"Bearer {self.token}"} if self.token else {}
            )
            self.print_test(
                "Get Active Pricing Config",
                response.status_code == 200,
                response
            )
            if response.status_code == 200:
                data = response.json()
                print(f"  Base fare: {data.get('base_fare')} CDF")
                print(f"  Price per km: {data.get('price_per_km')} CDF")
                return data
        except Exception as e:
            self.print_test("Get Active Pricing Config", False)
            print(f"  Error: {str(e)}")
        return None
        
    def test_calculate_price(self):
        """Test: Calculate price with parameters"""
        test_cases = [
            {
                "name": "Normal conditions - 10km",
                "data": {
                    "distance_km": 10.0,
                    "traffic_condition": "normal",
                    "demand_level": "normal"
                }
            },
            {
                "name": "Heavy traffic - 5km",
                "data": {
                    "distance_km": 5.0,
                    "traffic_condition": "heavy",
                    "demand_level": "medium"
                }
            },
            {
                "name": "Peak hours - 15km",
                "data": {
                    "distance_km": 15.0,
                    "traffic_condition": "peak",
                    "demand_level": "high"
                }
            },
            {
                "name": "Light traffic - 3km",
                "data": {
                    "distance_km": 3.0,
                    "traffic_condition": "light",
                    "demand_level": "low"
                }
            }
        ]
        
        for test_case in test_cases:
            try:
                response = requests.post(
                    f"{self.base_url}/pricing/calculate/",
                    json=test_case["data"],
                    headers={"Authorization": f"Bearer {self.token}"} if self.token else {}
                )
                passed = response.status_code == 200
                self.print_test(f"Calculate Price - {test_case['name']}", passed, response)
                
                if passed:
                    data = response.json()
                    print(f"  Price: {data.get('our_price')} CDF")
                    print(f"  Duration: {data.get('duration_min')} min")
                    print(f"  Surge: {data.get('surge_applied')}")
            except Exception as e:
                self.print_test(f"Calculate Price - {test_case['name']}", False)
                print(f"  Error: {str(e)}")
                
    def test_calculate_price_auto(self):
        """Test: Auto calculate price"""
        try:
            response = requests.post(
                f"{self.base_url}/pricing/calculate_auto/",
                json={"distance_km": 8.5},
                headers={"Authorization": f"Bearer {self.token}"} if self.token else {}
            )
            passed = response.status_code == 200
            self.print_test("Calculate Price Auto", passed, response)
            
            if passed:
                data = response.json()
                print(f"  Price: {data.get('our_price')} CDF")
                print(f"  Traffic: {data.get('traffic_condition')}")
        except Exception as e:
            self.print_test("Calculate Price Auto", False)
            print(f"  Error: {str(e)}")
            
    def test_estimate_ride_price(self):
        """Test: Estimate ride price"""
        try:
            response = requests.post(
                f"{self.base_url}/rides/estimate_price/",
                json={
                    "pickup_lat": -4.321,
                    "pickup_lng": 15.307,
                    "dest_lat": -4.331,
                    "dest_lng": 15.317
                },
                headers={"Authorization": f"Bearer {self.token}"} if self.token else {}
            )
            passed = response.status_code == 200
            self.print_test("Estimate Ride Price", passed, response)
            
            if passed:
                data = response.json()
                print(f"  Distance: {data.get('distance_km')} km")
                print(f"  Price: {data.get('estimated_price')} CDF")
                print(f"  Duration: {data.get('estimated_duration_min')} min")
        except Exception as e:
            self.print_test("Estimate Ride Price", False)
            print(f"  Error: {str(e)}")
            
    def test_validation_errors(self):
        """Test: Validation error handling"""
        error_tests = [
            {
                "name": "Negative distance",
                "endpoint": "/pricing/calculate/",
                "data": {"distance_km": -5, "traffic_condition": "normal", "demand_level": "normal"},
                "expected_status": 400
            },
            {
                "name": "Invalid traffic condition",
                "endpoint": "/pricing/calculate/",
                "data": {"distance_km": 10, "traffic_condition": "invalid", "demand_level": "normal"},
                "expected_status": 400
            },
            {
                "name": "Missing distance",
                "endpoint": "/pricing/calculate_auto/",
                "data": {"duration_min": 25},
                "expected_status": 400
            }
        ]
        
        for test in error_tests:
            try:
                response = requests.post(
                    f"{self.base_url}{test['endpoint']}",
                    json=test["data"],
                    headers={"Authorization": f"Bearer {self.token}"} if self.token else {}
                )
                passed = response.status_code == test["expected_status"]
                self.print_test(f"Validation - {test['name']}", passed, response)
            except Exception as e:
                self.print_test(f"Validation - {test['name']}", False)
                print(f"  Error: {str(e)}")
                
    def print_summary(self):
        """Afficher le résumé des tests"""
        total = len(self.test_results)
        passed = sum(1 for _, p in self.test_results if p)
        failed = total - passed
        
        print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
        print(f"{Colors.BLUE}TEST SUMMARY{Colors.END}")
        print(f"{Colors.BLUE}{'='*60}{Colors.END}")
        print(f"Total tests: {total}")
        print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
        print(f"{Colors.RED}Failed: {failed}{Colors.END}")
        print(f"Success rate: {(passed/total*100):.1f}%")
        print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
        
    def run_all_tests(self):
        """Exécuter tous les tests"""
        print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
        print(f"{Colors.BLUE}Starting API Tests - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
        print(f"{Colors.BLUE}{'='*60}{Colors.END}\n")
        
        print(f"{Colors.YELLOW}Testing Pricing Configuration...{Colors.END}")
        self.test_pricing_config_active()
        
        print(f"\n{Colors.YELLOW}Testing Price Calculation...{Colors.END}")
        self.test_calculate_price()
        
        print(f"\n{Colors.YELLOW}Testing Auto Price Calculation...{Colors.END}")
        self.test_calculate_price_auto()
        
        print(f"\n{Colors.YELLOW}Testing Ride Price Estimation...{Colors.END}")
        self.test_estimate_ride_price()
        
        print(f"\n{Colors.YELLOW}Testing Validation Errors...{Colors.END}")
        self.test_validation_errors()
        
        self.print_summary()

if __name__ == "__main__":
    print(f"{Colors.BLUE}Wewa Platform API Test Suite{Colors.END}")
    print(f"Base URL: {BASE_URL}\n")
    
    # Vérifier que le serveur est accessible
    try:
        response = requests.get(f"{BASE_URL}/pricing-configs/active/")
        print(f"{Colors.GREEN}✓ Server is running{Colors.END}\n")
    except requests.exceptions.ConnectionError:
        print(f"{Colors.RED}✗ Server is not running!{Colors.END}")
        print(f"Please start the server with: python manage.py runserver")
        exit(1)
    
    # Exécuter les tests
    tester = APITester()
    tester.run_all_tests()
