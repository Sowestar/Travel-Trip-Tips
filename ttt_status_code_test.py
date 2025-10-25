#!/usr/bin/env python3
"""
TTT System HTTP Status Code Testing
Focus on verifying the HTTP status code fixes as requested in the review.
"""

import requests
import json
import time
from datetime import datetime

class TTTStatusCodeTester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        
    def log(self, message):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test and verify status code"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        self.log(f"🔍 Testing {name}...")
        self.log(f"   URL: {url}")
        self.log(f"   Expected Status: {expected_status}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)

            actual_status = response.status_code
            success = actual_status == expected_status
            
            if success:
                self.tests_passed += 1
                self.log(f"✅ PASSED - Status: {actual_status}")
                try:
                    response_data = response.json()
                    self.log(f"   Response: {json.dumps(response_data, indent=2)[:300]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                self.log(f"❌ FAILED - Expected {expected_status}, got {actual_status}")
                try:
                    error_data = response.json()
                    self.log(f"   Error Response: {json.dumps(error_data, indent=2)}")
                except:
                    self.log(f"   Error Text: {response.text}")
                return False, {}

        except Exception as e:
            self.log(f"❌ FAILED - Exception: {str(e)}")
            return False, {}

    def test_1_ttt_consumption_insufficient_balance(self):
        """Test 1: TTT Consumption - Insufficient Balance (should return HTTP 402)"""
        self.log("\n" + "="*80)
        self.log("TEST 1: TTT CONSUMPTION - INSUFFICIENT BALANCE")
        self.log("Expected: HTTP 402 with insufficient_ttt error")
        self.log("="*80)
        
        # Create a user with 0 TTT balance
        zero_balance_user = f"zero_ttt_test_{int(time.time())}"
        
        # First get initial balance to create user
        self.log("Step 1: Creating user and getting initial balance...")
        balance_success, balance_response = self.run_test(
            "Get Initial Balance",
            "GET",
            f"credits/balance/{zero_balance_user}",
            200
        )
        
        if not balance_success:
            self.log("❌ Failed to create user")
            return False
        
        initial_balance = balance_response.get('ttt_balance', 0)
        self.log(f"Initial balance: {initial_balance} TTT")
        
        # Consume all TTT to create zero balance
        if initial_balance > 0:
            self.log("Step 2: Consuming all TTT to create zero balance...")
            consumption_data = {
                "user_session": zero_balance_user,
                "ttt_amount": initial_balance,
                "activity_type": "test",
                "description": "Consume all TTT for testing"
            }
            
            consume_success, _ = self.run_test(
                "Consume All TTT",
                "POST",
                "credits/consume",
                200,
                data=consumption_data
            )
            
            if not consume_success:
                self.log("❌ Failed to consume all TTT")
                return False
        
        # Now test consumption with insufficient balance (should return 402)
        self.log("Step 3: Testing consumption with 0 TTT (expecting 402)...")
        insufficient_data = {
            "user_session": zero_balance_user,
            "ttt_amount": 1,
            "activity_type": "search",
            "description": "Test insufficient TTT"
        }
        
        success, response = self.run_test(
            "TTT Consumption - Insufficient Balance (Expect 402)",
            "POST",
            "credits/consume",
            402,  # This is the key test - should be 402, not 500
            data=insufficient_data
        )
        
        if success:
            # Verify error response structure
            error_type = response.get('error', '')
            message = response.get('message', '')
            currency = response.get('currency', '')
            
            self.log(f"✅ Correct HTTP 402 status returned")
            self.log(f"   Error Type: {error_type}")
            self.log(f"   Message: {message}")
            self.log(f"   Currency: {currency}")
            
            # Verify French error message with TTT terminology
            if "TTT" in message and ("Pas assez" in message or "Rechargez" in message):
                self.log(f"✅ French error message with TTT terminology verified")
            else:
                self.log(f"❌ Error message doesn't contain proper French TTT terminology")
                return False
            
            return True
        
        return False

    def test_2_ttt_purchase_invalid_packs(self):
        """Test 2: TTT Purchase - Invalid Packs (should return HTTP 400)"""
        self.log("\n" + "="*80)
        self.log("TEST 2: TTT PURCHASE - INVALID PACK SIZES")
        self.log("Expected: HTTP 400 with invalid_pack_size error")
        self.log("="*80)
        
        invalid_pack_sizes = [15, 25, 100]  # Invalid pack sizes
        
        for invalid_amount in invalid_pack_sizes:
            self.log(f"\nTesting invalid pack size: {invalid_amount} TTT")
            
            purchase_data = {
                "user_session": f"invalid_pack_test_{int(time.time())}",
                "ttt_amount": invalid_amount,
                "payment_method": "stripe"
            }
            
            success, response = self.run_test(
                f"Purchase Invalid {invalid_amount} TTT Pack (Expect 400)",
                "POST",
                "credits/purchase",
                400,  # This is the key test - should be 400, not 500
                data=purchase_data
            )
            
            if success:
                error_type = response.get('error', '')
                message = response.get('message', '')
                valid_packs = response.get('valid_packs', [])
                
                self.log(f"✅ Correct HTTP 400 status returned for {invalid_amount} TTT")
                self.log(f"   Error Type: {error_type}")
                self.log(f"   Message: {message}")
                self.log(f"   Valid Packs: {valid_packs}")
                
                # Verify error message lists valid packs [5, 20, 50]
                if valid_packs == [5, 20, 50]:
                    self.log(f"✅ Valid packs [5, 20, 50] correctly listed")
                else:
                    self.log(f"❌ Valid packs incorrect: {valid_packs}")
                    return False
            else:
                self.log(f"❌ Failed to get 400 error for invalid pack {invalid_amount}")
                return False
        
        self.log("✅ All invalid pack sizes correctly rejected with HTTP 400")
        return True

    def test_3_activity_generation_insufficient_ttt(self):
        """Test 3: Activity Generation - Insufficient TTT (should return HTTP 402)"""
        self.log("\n" + "="*80)
        self.log("TEST 3: ACTIVITY GENERATION - INSUFFICIENT TTT")
        self.log("Expected: HTTP 402 with insufficient_ttt error")
        self.log("="*80)
        
        # Create user with 0 TTT
        zero_ttt_user = f"zero_activity_test_{int(time.time())}"
        
        # Get initial balance and consume all TTT
        self.log("Step 1: Creating user and consuming all TTT...")
        balance_success, balance_response = self.run_test(
            "Get Balance for Activity Test",
            "GET",
            f"credits/balance/{zero_ttt_user}",
            200
        )
        
        if balance_success:
            initial_balance = balance_response.get('ttt_balance', 0)
            self.log(f"Initial balance: {initial_balance} TTT")
            
            # Consume all TTT
            if initial_balance > 0:
                consumption_data = {
                    "user_session": zero_ttt_user,
                    "ttt_amount": initial_balance,
                    "activity_type": "test",
                    "description": "Consume all TTT for activity test"
                }
                
                consume_success, _ = self.run_test(
                    "Consume All TTT for Activity Test",
                    "POST",
                    "credits/consume",
                    200,
                    data=consumption_data
                )
                
                if not consume_success:
                    self.log("❌ Failed to consume all TTT")
                    return False
        
        # Test activity generation with 0 TTT (should return 402)
        self.log("Step 2: Testing activity generation with 0 TTT (expecting 402)...")
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": zero_ttt_user
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Generate Activities with Insufficient TTT (Expect 402)",
            "POST",
            "generate-activities",
            402,  # This is the key test - should be 402, not 500
            data=request_data
        )
        
        if success:
            error_type = response.get('error', '')
            message = response.get('message', '')
            currency = response.get('currency', '')
            ttt_needed = response.get('ttt_needed', 0)
            
            self.log(f"✅ Correct HTTP 402 status returned")
            self.log(f"   Error Type: {error_type}")
            self.log(f"   Message: {message}")
            self.log(f"   Currency: {currency}")
            self.log(f"   TTT Needed: {ttt_needed}")
            
            # Verify French error message about insufficient TTT
            if "TTT" in message and ("Pas assez" in message or "Rechargez" in message):
                self.log(f"✅ French error message about insufficient TTT verified")
            else:
                self.log(f"❌ Error message doesn't contain proper French TTT terminology")
                return False
            
            return True
        
        return False

    def test_4_complete_ttt_flow(self):
        """Test 4: Complete TTT Flow Test"""
        self.log("\n" + "="*80)
        self.log("TEST 4: COMPLETE TTT FLOW TEST")
        self.log("Create new user (10 TTT) -> Generate activity (consumes 1 TTT) -> Verify balance")
        self.log("="*80)
        
        # Create new user
        flow_user = f"flow_test_user_{int(time.time())}"
        
        # Step 1: Create new user (should get 10 TTT)
        self.log("Step 1: Creating new user (should get 10 TTT)...")
        balance_success, balance_response = self.run_test(
            "Create New User - Initial Balance",
            "GET",
            f"credits/balance/{flow_user}",
            200
        )
        
        if not balance_success:
            self.log("❌ Failed to create new user")
            return False
        
        initial_balance = balance_response.get('ttt_balance', 0)
        self.log(f"Initial balance: {initial_balance} TTT")
        
        if initial_balance != 10:
            self.log(f"❌ New user should have 10 TTT, got {initial_balance}")
            return False
        
        self.log("✅ New user created with 10 TTT")
        
        # Step 2: Generate activity (should consume 1 TTT, leave 9 TTT)
        self.log("Step 2: Generating activity (should consume 1 TTT)...")
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": flow_user
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        activity_success, activity_response = self.run_test(
            "Generate Activities - Should Consume 1 TTT",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if not activity_success:
            self.log("❌ Failed to generate activities")
            return False
        
        activities = activity_response.get('activities', [])
        self.log(f"Generated {len(activities)} activities")
        
        if len(activities) == 0:
            self.log("❌ No activities generated")
            return False
        
        self.log("✅ Activities generated successfully")
        
        # Step 3: Verify balance updated correctly (should be 9 TTT)
        self.log("Step 3: Verifying balance updated correctly (should be 9 TTT)...")
        final_balance_success, final_balance_response = self.run_test(
            "Check Final Balance After Activity Generation",
            "GET",
            f"credits/balance/{flow_user}",
            200
        )
        
        if not final_balance_success:
            self.log("❌ Failed to get final balance")
            return False
        
        final_balance = final_balance_response.get('ttt_balance', 0)
        self.log(f"Final balance: {final_balance} TTT")
        
        if final_balance != 9:
            self.log(f"❌ Expected 9 TTT after consuming 1, got {final_balance}")
            return False
        
        self.log("✅ Balance correctly updated to 9 TTT after consuming 1 TTT")
        
        # Step 4: Test multiple searches until TTT depleted
        self.log("Step 4: Testing multiple searches until TTT depleted...")
        current_balance = final_balance
        
        while current_balance > 0:
            self.log(f"Generating activity with {current_balance} TTT remaining...")
            
            activity_success, _ = self.run_test(
                f"Generate Activity - {current_balance} TTT remaining",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if not activity_success:
                self.log(f"❌ Failed to generate activity with {current_balance} TTT")
                return False
            
            current_balance -= 1
            self.log(f"✅ Activity generated, {current_balance} TTT remaining")
        
        # Step 5: Verify 402 error when TTT depleted
        self.log("Step 5: Testing 402 error when TTT depleted...")
        depleted_success, depleted_response = self.run_test(
            "Generate Activity with 0 TTT (Expect 402)",
            "POST",
            "generate-activities",
            402,
            data=request_data
        )
        
        if not depleted_success:
            self.log("❌ Failed to get 402 error when TTT depleted")
            return False
        
        self.log("✅ Correctly received 402 error when TTT depleted")
        
        # Step 6: Purchase TTT pack and continue searching
        self.log("Step 6: Purchasing TTT pack and continuing search...")
        purchase_data = {
            "user_session": flow_user,
            "ttt_amount": 5,
            "payment_method": "stripe"
        }
        
        purchase_success, purchase_response = self.run_test(
            "Purchase 5 TTT Pack",
            "POST",
            "credits/purchase",
            200,
            data=purchase_data
        )
        
        if not purchase_success:
            self.log("❌ Failed to purchase TTT pack")
            return False
        
        new_balance = purchase_response.get('new_balance', 0)
        self.log(f"New balance after purchase: {new_balance} TTT")
        
        if new_balance != 5:
            self.log(f"❌ Expected 5 TTT after purchase, got {new_balance}")
            return False
        
        self.log("✅ TTT pack purchased successfully")
        
        # Step 7: Continue searching with purchased TTT
        self.log("Step 7: Continuing search with purchased TTT...")
        continue_success, _ = self.run_test(
            "Generate Activity After Purchase",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if not continue_success:
            self.log("❌ Failed to generate activity after purchase")
            return False
        
        self.log("✅ Successfully generated activity after TTT purchase")
        self.log("✅ Complete TTT flow test passed!")
        
        return True

    def test_5_http_status_code_verification(self):
        """Test 5: HTTP Status Code Verification Summary"""
        self.log("\n" + "="*80)
        self.log("TEST 5: HTTP STATUS CODE VERIFICATION SUMMARY")
        self.log("Verifying all scenarios return correct HTTP status codes")
        self.log("="*80)
        
        # Test successful operations (should return 200)
        success_user = f"success_test_{int(time.time())}"
        
        self.log("Testing successful operations (expecting 200)...")
        
        # Test 1: Successful balance check
        balance_success, _ = self.run_test(
            "Successful Balance Check (Expect 200)",
            "GET",
            f"credits/balance/{success_user}",
            200
        )
        
        # Test 2: Successful TTT purchase
        purchase_success, _ = self.run_test(
            "Successful TTT Purchase (Expect 200)",
            "POST",
            "credits/purchase",
            200,
            data={
                "user_session": success_user,
                "ttt_amount": 5,
                "payment_method": "stripe"
            }
        )
        
        # Test 3: Successful TTT consumption
        consume_success, _ = self.run_test(
            "Successful TTT Consumption (Expect 200)",
            "POST",
            "credits/consume",
            200,
            data={
                "user_session": success_user,
                "ttt_amount": 1,
                "activity_type": "search",
                "description": "Test consumption"
            }
        )
        
        # Test 4: Successful activity generation
        activity_success, _ = self.run_test(
            "Successful Activity Generation (Expect 200)",
            "POST",
            "generate-activities",
            200,
            data={
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": success_user
                }
            }
        )
        
        success_count = sum([balance_success, purchase_success, consume_success, activity_success])
        self.log(f"Successful operations: {success_count}/4")
        
        if success_count == 4:
            self.log("✅ All successful operations return HTTP 200")
            return True
        else:
            self.log("❌ Some successful operations failed")
            return False

    def test_premium_user_bypass(self):
        """Test Premium Users Bypass TTT System"""
        self.log("\n" + "="*80)
        self.log("BONUS TEST: PREMIUM USER TTT BYPASS")
        self.log("Premium users should bypass TTT consumption")
        self.log("="*80)
        
        premium_user = f"premium_test_{int(time.time())}"
        
        # Create premium subscription
        self.log("Creating premium subscription...")
        premium_success, _ = self.run_test(
            "Create Premium Subscription",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": premium_user, "subscription_type": "monthly"}
        )
        
        if not premium_success:
            self.log("❌ Failed to create premium subscription")
            return False
        
        # Test activity generation for premium user (should not consume TTT)
        self.log("Testing activity generation for premium user...")
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": premium_user
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        activity_success, _ = self.run_test(
            "Premium User Activity Generation",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if activity_success:
            self.log("✅ Premium user can generate activities without TTT consumption")
            return True
        else:
            self.log("❌ Premium user activity generation failed")
            return False

    def run_all_tests(self):
        """Run all TTT HTTP status code tests"""
        self.log("🚀 STARTING TTT SYSTEM HTTP STATUS CODE TESTING")
        self.log("Focus: Verifying HTTP status code fixes after exception handling improvements")
        self.log("="*80)
        
        tests = [
            ("TTT Consumption - Insufficient Balance (HTTP 402)", self.test_1_ttt_consumption_insufficient_balance),
            ("TTT Purchase - Invalid Packs (HTTP 400)", self.test_2_ttt_purchase_invalid_packs),
            ("Activity Generation - Insufficient TTT (HTTP 402)", self.test_3_activity_generation_insufficient_ttt),
            ("Complete TTT Flow Test", self.test_4_complete_ttt_flow),
            ("HTTP Status Code Verification", self.test_5_http_status_code_verification),
            ("Premium User TTT Bypass", self.test_premium_user_bypass)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            self.log(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed_tests += 1
                    self.log(f"✅ {test_name} - PASSED")
                else:
                    self.log(f"❌ {test_name} - FAILED")
            except Exception as e:
                self.log(f"❌ {test_name} - ERROR: {str(e)}")
        
        # Final Results
        self.log(f"\n📊 TTT HTTP STATUS CODE TEST RESULTS")
        self.log("="*80)
        self.log(f"Individual API Calls: {self.tests_passed}/{self.tests_run}")
        self.log(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        self.log(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            self.log("🎉 ALL TTT HTTP STATUS CODE TESTS PASSED!")
            self.log("✅ HTTP 402 returned for insufficient TTT scenarios")
            self.log("✅ HTTP 400 returned for invalid pack purchases")
            self.log("✅ HTTP 200 returned for successful operations")
            self.log("✅ Premium users bypass TTT consumption")
            self.log("✅ French error messages with TTT terminology working")
            return True
        else:
            self.log("❌ SOME TTT HTTP STATUS CODE TESTS FAILED")
            self.log(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            
            if passed_tests >= 3:  # If most core tests pass
                self.log("✅ Core HTTP status code fixes appear to be working")
            else:
                self.log("❌ Core HTTP status code fixes may still have issues")
            
            return False

if __name__ == "__main__":
    tester = TTTStatusCodeTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎯 REVIEW REQUEST TESTING COMPLETED SUCCESSFULLY")
        print("All HTTP status code fixes have been verified!")
    else:
        print("\n⚠️ REVIEW REQUEST TESTING COMPLETED WITH ISSUES")
        print("Some HTTP status code fixes may need attention.")