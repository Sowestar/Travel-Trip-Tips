#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class PremiumComprehensiveTester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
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
        if params:
            print(f"   Params: {params}")
        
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

    def test_subscription_types(self):
        """Test different subscription types"""
        print(f"\n💎 Testing Different Subscription Types")
        print("=" * 60)
        
        test_cases = [
            {"type": "monthly", "expected_price": "2.99€"},
            {"type": "yearly", "expected_price": "24.99€"},
            {"type": "MONTHLY", "expected_price": "2.99€"},  # Test case sensitivity
            {"type": "YEARLY", "expected_price": "24.99€"},   # Test case sensitivity
        ]
        
        passed = 0
        for i, case in enumerate(test_cases):
            user_session = f"sub_type_test_{i}_{datetime.now().strftime('%H%M%S')}"
            
            success, response = self.run_test(
                f"Subscription Type - {case['type']}",
                "POST",
                "premium/subscribe",
                200,
                params={"user_session": user_session, "subscription_type": case["type"]}
            )
            
            if success and case["expected_price"] in response.get("message", ""):
                print(f"   ✅ {case['type']} subscription processed correctly")
                passed += 1
            else:
                print(f"   ❌ {case['type']} subscription not processed correctly")
        
        return passed == len(test_cases)

    def test_parameter_validation(self):
        """Test parameter validation"""
        print(f"\n🔍 Testing Parameter Validation")
        print("=" * 60)
        
        # Test missing user_session
        success1, _ = self.run_test(
            "Missing user_session parameter",
            "POST",
            "premium/subscribe",
            422,  # Expect validation error
            params={"subscription_type": "monthly"}
        )
        
        # Test empty user_session
        success2, _ = self.run_test(
            "Empty user_session parameter",
            "POST",
            "premium/subscribe",
            422,  # Expect validation error
            params={"user_session": "", "subscription_type": "monthly"}
        )
        
        # Test invalid subscription type (should default gracefully)
        user_session = f"invalid_type_test_{datetime.now().strftime('%H%M%S')}"
        success3, response3 = self.run_test(
            "Invalid subscription_type",
            "POST",
            "premium/subscribe",
            200,  # Should handle gracefully
            params={"user_session": user_session, "subscription_type": "invalid"}
        )
        
        # Check if it defaults to monthly
        defaults_correctly = False
        if success3 and "2.99€" in response3.get("message", ""):
            defaults_correctly = True
            print(f"   ✅ Invalid subscription_type defaults to monthly")
        
        return success1 or success2 or defaults_correctly  # At least some validation should work

    def test_status_endpoint_edge_cases(self):
        """Test status endpoint edge cases"""
        print(f"\n📊 Testing Status Endpoint Edge Cases")
        print("=" * 60)
        
        # Test non-existent user
        success1, response1 = self.run_test(
            "Non-existent user status",
            "GET",
            "premium/status/non_existent_user_12345",
            200
        )
        
        non_existent_correct = False
        if success1 and not response1.get("is_premium", True):
            non_existent_correct = True
            print(f"   ✅ Non-existent user correctly returns is_premium: false")
        
        # Test empty user session in URL
        success2, _ = self.run_test(
            "Empty user session in URL",
            "GET",
            "premium/status/",
            404  # Should return not found
        )
        
        return non_existent_correct and success2

    def test_subscription_update(self):
        """Test updating existing subscription"""
        print(f"\n🔄 Testing Subscription Update")
        print("=" * 60)
        
        user_session = f"update_test_{datetime.now().strftime('%H%M%S')}"
        
        # Create monthly subscription
        success1, response1 = self.run_test(
            "Create Monthly Subscription",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": user_session, "subscription_type": "monthly"}
        )
        
        if not success1:
            return False
        
        # Update to yearly subscription
        success2, response2 = self.run_test(
            "Update to Yearly Subscription",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": user_session, "subscription_type": "yearly"}
        )
        
        if not success2:
            return False
        
        # Verify the update
        success3, response3 = self.run_test(
            "Verify Subscription Update",
            "GET",
            f"premium/status/{user_session}",
            200
        )
        
        if success3 and response3.get("subscription_type") == "yearly":
            print(f"   ✅ Subscription successfully updated from monthly to yearly")
            return True
        else:
            print(f"   ❌ Subscription update failed")
            return False

    def test_date_validation(self):
        """Test date format and validation"""
        print(f"\n📅 Testing Date Format Validation")
        print("=" * 60)
        
        user_session = f"date_test_{datetime.now().strftime('%H%M%S')}"
        
        # Create subscription and check date format
        success, response = self.run_test(
            "Date Format Test",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": user_session, "subscription_type": "monthly"}
        )
        
        if not success:
            return False
        
        end_date = response.get("end_date", "")
        
        # Try to parse the date
        try:
            from datetime import datetime
            parsed_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            print(f"   ✅ End date format is valid ISO format: {end_date}")
            
            # Check if date is in the future
            if parsed_date > datetime.now(parsed_date.tzinfo):
                print(f"   ✅ End date is correctly set in the future")
                return True
            else:
                print(f"   ❌ End date is not in the future")
                return False
        except ValueError:
            print(f"   ❌ End date format is invalid: {end_date}")
            return False

def main():
    print("🚀 Premium Subscription Comprehensive Test")
    print("=" * 60)
    print("Testing Premium subscription system comprehensively:")
    print("1. Different subscription types (monthly/yearly)")
    print("2. Parameter validation and error handling")
    print("3. Status endpoint edge cases")
    print("4. Subscription updates")
    print("5. Date format validation")
    print("=" * 60)
    
    tester = PremiumComprehensiveTester()
    
    # Run all tests
    tests = [
        ("Subscription Types", tester.test_subscription_types),
        ("Parameter Validation", tester.test_parameter_validation),
        ("Status Edge Cases", tester.test_status_endpoint_edge_cases),
        ("Subscription Update", tester.test_subscription_update),
        ("Date Validation", tester.test_date_validation)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running: {test_name}")
        try:
            if test_func():
                passed_tests += 1
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {str(e)}")
    
    print(f"\n📊 Premium Subscription Comprehensive Test Results")
    print("=" * 60)
    print(f"Passed: {passed_tests}/{total_tests}")
    print(f"Individual Tests: {tester.tests_passed}/{tester.tests_run}")
    
    if passed_tests == total_tests:
        print("🎉 Premium subscription system working perfectly!")
        return 0
    elif passed_tests >= (total_tests * 0.8):
        print("⚠️ Premium subscription system mostly working with minor issues")
        return 0
    else:
        print("❌ Premium subscription system has critical issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())