#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class PremiumSubscriptionTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_premium_subscribe_basic(self):
        """Test basic premium subscription functionality"""
        print(f"\n💎 Testing Premium Subscribe Endpoint - Basic Test")
        print("=" * 60)
        
        user_session = f"test_user_{datetime.now().strftime('%H%M%S')}"
        
        # Test monthly subscription
        success, response = self.run_test(
            "Premium Subscribe - Monthly",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": user_session, "subscription_type": "monthly"}
        )
        
        if success:
            print("✅ Monthly subscription test passed")
            return True, user_session
        else:
            print("❌ Monthly subscription test failed")
            return False, None

    def test_premium_status_basic(self, user_session):
        """Test basic premium status functionality"""
        print(f"\n💎 Testing Premium Status Endpoint - Basic Test")
        print("=" * 60)
        
        success, response = self.run_test(
            "Premium Status Check",
            "GET",
            f"premium/status/{user_session}",
            200
        )
        
        if success:
            print("✅ Premium status test passed")
            return True
        else:
            print("❌ Premium status test failed")
            return False

    def test_database_connection(self):
        """Test MongoDB connection by creating and reading subscription"""
        print(f"\n💾 Testing Database Connection")
        print("=" * 60)
        
        user_session = f"db_test_{datetime.now().strftime('%H%M%S')}"
        
        # Create subscription
        success1, response1 = self.run_test(
            "Database Write Test",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": user_session, "subscription_type": "yearly"}
        )
        
        if not success1:
            print("❌ Database write test failed")
            return False
        
        # Read subscription
        success2, response2 = self.run_test(
            "Database Read Test",
            "GET",
            f"premium/status/{user_session}",
            200
        )
        
        if success2 and response2.get('is_premium') and response2.get('subscription_type') == 'yearly':
            print("✅ Database connection test passed")
            return True
        else:
            print("❌ Database read test failed or data inconsistent")
            return False

def main():
    print("🚀 Premium Subscription Debug Test")
    print("=" * 50)
    
    tester = PremiumSubscriptionTester()
    
    # Test 1: Basic subscription
    success1, user_session = tester.test_premium_subscribe_basic()
    
    # Test 2: Status check (if subscription worked)
    success2 = False
    if success1 and user_session:
        success2 = tester.test_premium_status_basic(user_session)
    
    # Test 3: Database connection
    success3 = tester.test_database_connection()
    
    print(f"\n📊 Premium Subscription Debug Results")
    print("=" * 50)
    print(f"Subscribe Endpoint: {'✅' if success1 else '❌'}")
    print(f"Status Endpoint: {'✅' if success2 else '❌'}")
    print(f"Database Connection: {'✅' if success3 else '❌'}")
    print(f"Total Tests: {tester.tests_passed}/{tester.tests_run}")
    
    if success1 and success2 and success3:
        print("🎉 Premium subscription system working correctly!")
        return 0
    else:
        print("❌ Premium subscription system has issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())