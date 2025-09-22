import requests
import sys
import json
from datetime import datetime, date
from typing import Dict, Any

class GymManagementAPITester:
    def __init__(self, base_url="https://gymtracker-33.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_clients = []
        self.created_payments = []

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, data: Dict[Any, Any] = None, params: Dict[str, str] = None) -> tuple:
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if method == 'GET' and 'dashboard' in endpoint:
                        print(f"   Dashboard Stats: {response_data}")
                    elif method == 'POST' and 'clients' in endpoint:
                        print(f"   Created Client ID: {response_data.get('id')}")
                    elif method == 'POST' and 'payments' in endpoint:
                        print(f"   Created Payment ID: {response_data.get('id')}")
                except:
                    response_data = {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Response: {response.text}")
                response_data = {}

            return success, response_data

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        return self.run_test("Dashboard Statistics", "GET", "dashboard", 200)

    def test_create_client(self, client_data):
        """Test client creation"""
        success, response = self.run_test(
            "Create Client",
            "POST",
            "clients",
            200,
            data=client_data
        )
        if success and 'id' in response:
            self.created_clients.append(response['id'])
            return response['id']
        return None

    def test_get_all_clients(self):
        """Test getting all clients"""
        return self.run_test("Get All Clients", "GET", "clients", 200)

    def test_get_clients_by_status(self, status):
        """Test getting clients by status"""
        return self.run_test(
            f"Get {status.title()} Clients",
            "GET",
            "clients",
            200,
            params={"status": status}
        )

    def test_search_clients(self, search_term):
        """Test client search functionality"""
        return self.run_test(
            f"Search Clients: '{search_term}'",
            "GET",
            "clients",
            200,
            params={"search": search_term}
        )

    def test_get_client_by_id(self, client_id):
        """Test getting a specific client"""
        return self.run_test(
            "Get Client by ID",
            "GET",
            f"clients/{client_id}",
            200
        )

    def test_create_payment(self, payment_data):
        """Test payment creation"""
        success, response = self.run_test(
            "Create Payment",
            "POST",
            "payments",
            200,
            data=payment_data
        )
        if success and 'id' in response:
            self.created_payments.append(response['id'])
            return response['id']
        return None

    def test_get_payments(self, client_id=None):
        """Test getting payments"""
        params = {"client_id": client_id} if client_id else None
        return self.run_test(
            "Get Payments" + (f" for Client {client_id}" if client_id else ""),
            "GET",
            "payments",
            200,
            params=params
        )

    def test_get_payment_history(self, client_id):
        """Test getting payment history for a client"""
        return self.run_test(
            "Get Payment History",
            "GET",
            f"payments/{client_id}/history",
            200
        )

    def test_duplicate_phone_validation(self, client_data):
        """Test that duplicate phone numbers are rejected"""
        return self.run_test(
            "Duplicate Phone Validation",
            "POST",
            "clients",
            400,  # Should fail with 400
            data=client_data
        )

    def test_duplicate_payment_validation(self, payment_data):
        """Test that duplicate payments for same month are rejected"""
        return self.run_test(
            "Duplicate Payment Validation",
            "POST",
            "payments",
            400,  # Should fail with 400
            data=payment_data
        )

    def test_nonexistent_client_payment(self):
        """Test payment creation for non-existent client"""
        fake_payment = {
            "client_id": "fake-client-id-12345",
            "year": 2024,
            "month": 12,
            "amount_paid": 1000,
            "payment_date": "2024-12-01"
        }
        return self.run_test(
            "Payment for Non-existent Client",
            "POST",
            "payments",
            404,  # Should fail with 404
            data=fake_payment
        )

def main():
    print("🏋️ Starting Gym Management System API Tests")
    print("=" * 60)
    
    tester = GymManagementAPITester()
    
    # Test 1: Root endpoint
    tester.test_root_endpoint()
    
    # Test 2: Dashboard stats (should work even with no data)
    tester.test_dashboard_stats()
    
    # Test 3: Get all clients (initially might be empty)
    tester.test_get_all_clients()
    
    # Test 4: Create test clients with unique phone numbers
    import random
    timestamp = str(int(datetime.now().timestamp()))[-6:]  # Last 6 digits of timestamp
    test_clients = [
        {
            "full_name": "Test User 1",
            "phone": f"98765{timestamp}1",
            "join_date": "2024-01-15",
            "monthly_fee": 2000.0
        },
        {
            "full_name": "Test User 2", 
            "phone": f"98765{timestamp}2",
            "join_date": "2024-02-01",
            "monthly_fee": 2500.0
        },
        {
            "full_name": "Test User 3",
            "phone": f"98765{timestamp}3",
            "join_date": "2024-03-10",
            "monthly_fee": 1800.0
        }
    ]
    
    created_client_ids = []
    for i, client_data in enumerate(test_clients):
        client_id = tester.test_create_client(client_data)
        if client_id:
            created_client_ids.append(client_id)
    
    # Test 5: Test duplicate phone validation
    if test_clients:
        tester.test_duplicate_phone_validation(test_clients[0])  # Should fail
    
    # Test 6: Get clients after creation
    tester.test_get_all_clients()
    
    # Test 7: Test client filtering by status
    for status in ['active', 'due', 'inactive']:
        tester.test_get_clients_by_status(status)
    
    # Test 8: Test search functionality
    tester.test_search_clients("John")
    tester.test_search_clients("9876543210")
    
    # Test 9: Get specific client
    if created_client_ids:
        tester.test_get_client_by_id(created_client_ids[0])
    
    # Test 10: Create payments
    if created_client_ids:
        current_date = date.today()
        test_payments = [
            {
                "client_id": created_client_ids[0],
                "year": current_date.year,
                "month": current_date.month,
                "amount_paid": 2000.0,
                "payment_date": current_date.isoformat()
            }
        ]
        
        if len(created_client_ids) > 1:
            test_payments.append({
                "client_id": created_client_ids[1],
                "year": current_date.year,
                "month": current_date.month - 1 if current_date.month > 1 else 12,
                "amount_paid": 2500.0,
                "payment_date": current_date.isoformat()
            })
        
        for payment_data in test_payments:
            tester.test_create_payment(payment_data)
        
        # Test duplicate payment validation
        if test_payments:
            tester.test_duplicate_payment_validation(test_payments[0])  # Should fail
    
    # Test 11: Test payment for non-existent client
    tester.test_nonexistent_client_payment()
    
    # Test 12: Get all payments
    tester.test_get_payments()
    
    # Test 13: Get payments for specific client
    if created_client_ids:
        tester.test_get_payments(created_client_ids[0])
        tester.test_get_payment_history(created_client_ids[0])
    
    # Test 14: Dashboard stats after data creation
    print(f"\n📊 Testing Dashboard Stats After Data Creation...")
    tester.test_dashboard_stats()
    
    # Print final results
    print(f"\n" + "=" * 60)
    print(f"📊 FINAL TEST RESULTS")
    print(f"=" * 60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%")
    
    if tester.created_clients:
        print(f"\nCreated Clients: {len(tester.created_clients)}")
        print(f"Client IDs: {tester.created_clients}")
    
    if tester.created_payments:
        print(f"Created Payments: {len(tester.created_payments)}")
        print(f"Payment IDs: {tester.created_payments}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())