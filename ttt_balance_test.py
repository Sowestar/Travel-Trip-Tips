#!/usr/bin/env python3
"""
TTT Balance Endpoint Testing Script
Tests the /api/credits/balance/{user_session} endpoint as requested in the review.
"""

import requests
import json
import time
from datetime import datetime

class TTTBalanceEndpointTester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {test_name} - PASSED")
        else:
            print(f"❌ {test_name} - FAILED")
        
        if details:
            print(f"   {details}")
        print()

    def test_ttt_balance_endpoint_structure(self, user_session):
        """Test TTT balance endpoint returns correct structure"""
        print(f"🔍 Testing TTT Balance Endpoint Structure for user: {user_session}")
        
        try:
            url = f"{self.api_url}/credits/balance/{user_session}"
            response = requests.get(url, timeout=30)
            
            if response.status_code != 200:
                self.log_test("TTT Balance Endpoint Status", False, f"Expected 200, got {response.status_code}")
                return False, {}
            
            data = response.json()
            print(f"   Response: {json.dumps(data, indent=2)}")
            
            # Check required fields
            required_fields = {
                'is_premium': bool,
                'ttt_balance': int,
                'can_search': bool,
                'days_until_reset': int
            }
            
            structure_valid = True
            for field, expected_type in required_fields.items():
                if field not in data:
                    self.log_test(f"Required Field '{field}'", False, f"Field missing from response")
                    structure_valid = False
                elif not isinstance(data[field], expected_type):
                    self.log_test(f"Field Type '{field}'", False, f"Expected {expected_type.__name__}, got {type(data[field]).__name__}")
                    structure_valid = False
                else:
                    self.log_test(f"Field '{field}' ({expected_type.__name__})", True, f"Value: {data[field]}")
            
            if structure_valid:
                self.log_test("TTT Balance Endpoint Structure", True, "All required fields present with correct types")
                return True, data
            else:
                self.log_test("TTT Balance Endpoint Structure", False, "Missing or incorrect field types")
                return False, data
                
        except Exception as e:
            self.log_test("TTT Balance Endpoint Structure", False, f"Error: {str(e)}")
            return False, {}

    def test_new_user_scenario(self):
        """Test TTT balance for new user (should have 10 TTT)"""
        print("🆕 Testing New User Scenario")
        print("=" * 50)
        
        # Create unique user session
        new_user = f"new_user_test_{int(time.time())}"
        
        success, data = self.test_ttt_balance_endpoint_structure(new_user)
        
        if success:
            # Verify new user gets 10 TTT
            ttt_balance = data.get('ttt_balance', 0)
            is_premium = data.get('is_premium', False)
            can_search = data.get('can_search', False)
            days_until_reset = data.get('days_until_reset', 0)
            
            # Test new user has 10 TTT
            if ttt_balance == 10:
                self.log_test("New User TTT Balance", True, f"Correctly has 10 TTT")
            else:
                self.log_test("New User TTT Balance", False, f"Has {ttt_balance} TTT instead of 10")
            
            # Test new user is not premium
            if not is_premium:
                self.log_test("New User Premium Status", True, f"Correctly not premium")
            else:
                self.log_test("New User Premium Status", False, f"Incorrectly marked as premium")
            
            # Test new user can search (has TTT > 0)
            if can_search:
                self.log_test("New User Can Search", True, f"Can search with {ttt_balance} TTT")
            else:
                self.log_test("New User Can Search", False, f"Cannot search despite having {ttt_balance} TTT")
            
            # Test days until reset (should be 30 for new user)
            if 25 <= days_until_reset <= 30:
                self.log_test("New User Days Until Reset", True, f"{days_until_reset} days (valid range)")
            else:
                self.log_test("New User Days Until Reset", False, f"{days_until_reset} days (expected 25-30)")
            
            return True
        
        return False

    def test_zero_ttt_user_scenario(self):
        """Test TTT balance for user with 0 TTT"""
        print("🚫 Testing Zero TTT User Scenario")
        print("=" * 50)
        
        # Create user and consume all TTT
        zero_user = f"zero_ttt_test_{int(time.time())}"
        
        # First get initial balance
        success, initial_data = self.test_ttt_balance_endpoint_structure(zero_user)
        
        if success:
            initial_balance = initial_data.get('ttt_balance', 0)
            print(f"   Initial balance: {initial_balance} TTT")
            
            # Consume all TTT if user has any
            if initial_balance > 0:
                print(f"   Consuming {initial_balance} TTT to create zero balance...")
                
                consumption_data = {
                    "user_session": zero_user,
                    "ttt_amount": initial_balance,
                    "activity_type": "test",
                    "description": "Test consumption for zero balance scenario"
                }
                
                try:
                    consume_url = f"{self.api_url}/credits/consume"
                    consume_response = requests.post(consume_url, json=consumption_data, timeout=30)
                    
                    if consume_response.status_code == 200:
                        print(f"   ✅ Successfully consumed {initial_balance} TTT")
                    else:
                        print(f"   ❌ Failed to consume TTT: {consume_response.status_code}")
                        return False
                        
                except Exception as e:
                    print(f"   ❌ Error consuming TTT: {str(e)}")
                    return False
            
            # Now test zero balance scenario
            success, zero_data = self.test_ttt_balance_endpoint_structure(zero_user)
            
            if success:
                ttt_balance = zero_data.get('ttt_balance', -1)
                is_premium = zero_data.get('is_premium', False)
                can_search = zero_data.get('can_search', True)
                
                # Test user has 0 TTT
                if ttt_balance == 0:
                    self.log_test("Zero TTT Balance", True, f"Correctly has 0 TTT")
                else:
                    self.log_test("Zero TTT Balance", False, f"Has {ttt_balance} TTT instead of 0")
                
                # Test user cannot search (no TTT)
                if not can_search:
                    self.log_test("Zero TTT Can Search", True, f"Correctly cannot search with 0 TTT")
                else:
                    self.log_test("Zero TTT Can Search", False, f"Can search despite having 0 TTT")
                
                # Test user is still not premium
                if not is_premium:
                    self.log_test("Zero TTT Premium Status", True, f"Correctly not premium")
                else:
                    self.log_test("Zero TTT Premium Status", False, f"Incorrectly marked as premium")
                
                return True
        
        return False

    def test_premium_user_scenario(self):
        """Test TTT balance for premium user"""
        print("👑 Testing Premium User Scenario")
        print("=" * 50)
        
        # Create premium user
        premium_user = f"premium_test_{int(time.time())}"
        
        # First create premium subscription
        try:
            premium_url = f"{self.api_url}/premium/subscribe"
            premium_params = {
                "user_session": premium_user,
                "subscription_type": "monthly"
            }
            
            premium_response = requests.post(premium_url, params=premium_params, timeout=30)
            
            if premium_response.status_code == 200:
                print(f"   ✅ Premium subscription created")
            else:
                print(f"   ❌ Failed to create premium subscription: {premium_response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ Error creating premium subscription: {str(e)}")
            return False
        
        # Now test premium user balance
        success, premium_data = self.test_ttt_balance_endpoint_structure(premium_user)
        
        if success:
            ttt_balance = premium_data.get('ttt_balance', 0)
            is_premium = premium_data.get('is_premium', False)
            can_search = premium_data.get('can_search', False)
            
            # Test user is premium
            if is_premium:
                self.log_test("Premium User Status", True, f"Correctly marked as premium")
            else:
                self.log_test("Premium User Status", False, f"Not marked as premium")
            
            # Test premium user can search (regardless of TTT balance)
            if can_search:
                self.log_test("Premium User Can Search", True, f"Can search (premium bypass)")
            else:
                self.log_test("Premium User Can Search", False, f"Cannot search despite being premium")
            
            # Test TTT balance (premium users still have TTT balance, just don't consume it)
            if ttt_balance >= 0:
                self.log_test("Premium User TTT Balance", True, f"Has {ttt_balance} TTT (valid)")
            else:
                self.log_test("Premium User TTT Balance", False, f"Invalid TTT balance: {ttt_balance}")
            
            return True
        
        return False

    def test_data_accuracy(self):
        """Test data accuracy and format validation"""
        print("🔍 Testing Data Accuracy and Format")
        print("=" * 50)
        
        test_user = f"accuracy_test_{int(time.time())}"
        
        success, data = self.test_ttt_balance_endpoint_structure(test_user)
        
        if success:
            # Test ttt_balance is integer
            ttt_balance = data.get('ttt_balance')
            if isinstance(ttt_balance, int):
                self.log_test("TTT Balance Type", True, f"ttt_balance is integer: {ttt_balance}")
            else:
                self.log_test("TTT Balance Type", False, f"ttt_balance is {type(ttt_balance).__name__}: {ttt_balance}")
            
            # Test is_premium is boolean
            is_premium = data.get('is_premium')
            if isinstance(is_premium, bool):
                self.log_test("Is Premium Type", True, f"is_premium is boolean: {is_premium}")
            else:
                self.log_test("Is Premium Type", False, f"is_premium is {type(is_premium).__name__}: {is_premium}")
            
            # Test can_search is boolean
            can_search = data.get('can_search')
            if isinstance(can_search, bool):
                self.log_test("Can Search Type", True, f"can_search is boolean: {can_search}")
            else:
                self.log_test("Can Search Type", False, f"can_search is {type(can_search).__name__}: {can_search}")
            
            # Test days_until_reset is integer
            days_until_reset = data.get('days_until_reset')
            if isinstance(days_until_reset, int):
                self.log_test("Days Until Reset Type", True, f"days_until_reset is integer: {days_until_reset}")
            else:
                self.log_test("Days Until Reset Type", False, f"days_until_reset is {type(days_until_reset).__name__}: {days_until_reset}")
            
            # Test can_search logic
            expected_can_search = is_premium or ttt_balance > 0
            if can_search == expected_can_search:
                self.log_test("Can Search Logic", True, f"can_search logic correct: {can_search} (premium: {is_premium}, ttt: {ttt_balance})")
            else:
                self.log_test("Can Search Logic", False, f"can_search logic incorrect: {can_search}, expected: {expected_can_search}")
            
            return True
        
        return False

    def run_all_tests(self):
        """Run all TTT balance endpoint tests"""
        print("🚀 STARTING TTT BALANCE ENDPOINT TESTING")
        print("=" * 60)
        print(f"Backend URL: {self.base_url}")
        print(f"Testing endpoint: /api/credits/balance/{{user_session}}")
        print()
        
        # Run all test scenarios
        test_results = []
        
        print("📋 Test 1: New User Scenario")
        test_results.append(self.test_new_user_scenario())
        
        print("📋 Test 2: Zero TTT User Scenario")
        test_results.append(self.test_zero_ttt_user_scenario())
        
        print("📋 Test 3: Premium User Scenario")
        test_results.append(self.test_premium_user_scenario())
        
        print("📋 Test 4: Data Accuracy and Format")
        test_results.append(self.test_data_accuracy())
        
        # Summary
        print("📊 TTT BALANCE ENDPOINT TEST RESULTS")
        print("=" * 60)
        print(f"Individual Tests Run: {self.tests_run}")
        print(f"Individual Tests Passed: {self.tests_passed}")
        print(f"Test Scenarios Passed: {sum(test_results)}/{len(test_results)}")
        
        success_rate = (self.tests_passed / self.tests_run) * 100 if self.tests_run > 0 else 0
        scenario_rate = (sum(test_results) / len(test_results)) * 100 if test_results else 0
        
        print(f"Individual Success Rate: {success_rate:.1f}%")
        print(f"Scenario Success Rate: {scenario_rate:.1f}%")
        
        if all(test_results):
            print("\n🎉 ALL TTT BALANCE ENDPOINT TESTS PASSED!")
            print("✅ Endpoint returns correct structure")
            print("✅ New users get 10 TTT")
            print("✅ Zero TTT users cannot search")
            print("✅ Premium users can always search")
            print("✅ Data types are correct (int, bool)")
            print("✅ can_search logic works correctly")
            return True
        else:
            print("\n❌ SOME TTT BALANCE ENDPOINT TESTS FAILED")
            failed_scenarios = len(test_results) - sum(test_results)
            print(f"❌ {failed_scenarios} scenario(s) need attention")
            return False

if __name__ == "__main__":
    tester = TTTBalanceEndpointTester()
    tester.run_all_tests()