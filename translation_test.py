import requests
import sys
import json
from datetime import datetime
import time

class TranslationTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"translation_test_user_{datetime.now().strftime('%H%M%S')}"
        self.premium_user_session = f"premium_translation_user_{datetime.now().strftime('%H%M%S')}"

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
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:300]}...")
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

    def test_translation_endpoints_consistency(self):
        """Test that API endpoints return consistent data regardless of language parameter"""
        print(f"\n🌐 Testing Translation Endpoints Consistency")
        print("=" * 70)
        
        # Test endpoints that should support language parameters
        test_endpoints = [
            {
                "name": "Weather Endpoint",
                "endpoint": "weather/Paris, France",
                "languages": ["fr", "en", "es", "de"]
            },
            {
                "name": "Cultural Tips Endpoint", 
                "endpoint": "cultural-tips/Paris, France",
                "languages": ["fr", "en", "es", "de"]
            },
            {
                "name": "Premium Categories Endpoint",
                "endpoint": "premium/categories",
                "languages": ["fr", "en", "es", "de"]
            },
            {
                "name": "Off-Beaten-Path Info Endpoint",
                "endpoint": "premium/off-beaten-path-info", 
                "languages": ["fr", "en", "es", "de"]
            }
        ]
        
        passed_endpoints = 0
        total_endpoints = len(test_endpoints)
        
        for endpoint_test in test_endpoints:
            endpoint_name = endpoint_test["name"]
            endpoint = endpoint_test["endpoint"]
            languages = endpoint_test["languages"]
            
            print(f"\n📋 Testing {endpoint_name}")
            print("-" * 50)
            
            endpoint_passed = True
            base_response = None
            
            for lang in languages:
                print(f"   Testing language: {lang}")
                
                success, response = self.run_test(
                    f"{endpoint_name} ({lang})",
                    "GET",
                    endpoint,
                    200,
                    params={"lang": lang}
                )
                
                if not success:
                    print(f"   ❌ Failed for language: {lang}")
                    endpoint_passed = False
                    continue
                
                # Store base response for comparison
                if base_response is None:
                    base_response = response
                    print(f"   ✅ Base response established for {lang}")
                else:
                    # Compare structure consistency
                    if self.compare_response_structure(base_response, response):
                        print(f"   ✅ Structure consistent for {lang}")
                    else:
                        print(f"   ❌ Structure inconsistent for {lang}")
                        endpoint_passed = False
            
            if endpoint_passed:
                print(f"   🎉 {endpoint_name} - ALL LANGUAGES CONSISTENT")
                passed_endpoints += 1
            else:
                print(f"   ❌ {endpoint_name} - INCONSISTENCIES FOUND")
        
        print(f"\n📊 Translation Endpoints Consistency Results")
        print("=" * 70)
        print(f"Consistent Endpoints: {passed_endpoints}/{total_endpoints}")
        
        if passed_endpoints == total_endpoints:
            print("🎉 ALL ENDPOINTS RETURN CONSISTENT DATA ACROSS LANGUAGES!")
            return True
        else:
            print("❌ SOME ENDPOINTS HAVE TRANSLATION INCONSISTENCIES")
            return False

    def compare_response_structure(self, response1, response2):
        """Compare the structure of two responses to ensure consistency"""
        try:
            # Compare top-level keys
            keys1 = set(response1.keys()) if isinstance(response1, dict) else set()
            keys2 = set(response2.keys()) if isinstance(response2, dict) else set()
            
            if keys1 != keys2:
                print(f"     Key mismatch: {keys1} vs {keys2}")
                return False
            
            # For nested structures, check if they have the same structure
            for key in keys1:
                if isinstance(response1[key], dict) and isinstance(response2[key], dict):
                    if not self.compare_response_structure(response1[key], response2[key]):
                        return False
                elif isinstance(response1[key], list) and isinstance(response2[key], list):
                    if len(response1[key]) != len(response2[key]):
                        print(f"     List length mismatch for key '{key}': {len(response1[key])} vs {len(response2[key])}")
                        return False
            
            return True
        except Exception as e:
            print(f"     Error comparing structures: {e}")
            return False

    def test_core_functionality_endpoints(self):
        """Test that core functionality endpoints are still working correctly"""
        print(f"\n⚙️ Testing Core Functionality Endpoints")
        print("=" * 70)
        
        core_tests = []
        
        # Test 1: Credits Balance Endpoint
        print(f"\n💰 Testing Credits Balance Endpoint")
        success, response = self.run_test(
            "Credits Balance",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success:
            required_fields = ['ttt_balance', 'currency', 'can_search']
            missing_fields = [field for field in required_fields if field not in response]
            
            if not missing_fields and response.get('currency') == 'TTT':
                print(f"   ✅ Credits balance endpoint working correctly")
                core_tests.append(True)
            else:
                print(f"   ❌ Credits balance endpoint has issues: missing {missing_fields}")
                core_tests.append(False)
        else:
            core_tests.append(False)
        
        # Test 2: Premium Status Endpoint
        print(f"\n👑 Testing Premium Status Endpoint")
        success, response = self.run_test(
            "Premium Status",
            "GET",
            f"premium/status/{self.test_user_session}",
            200
        )
        
        if success:
            if 'is_premium' in response:
                print(f"   ✅ Premium status endpoint working correctly")
                core_tests.append(True)
            else:
                print(f"   ❌ Premium status endpoint missing is_premium field")
                core_tests.append(False)
        else:
            core_tests.append(False)
        
        # Test 3: Premium Categories Endpoint
        print(f"\n📂 Testing Premium Categories Endpoint")
        success, response = self.run_test(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success:
            if 'categories' in response and 'success' in response:
                categories = response['categories']
                if len(categories) > 0:
                    print(f"   ✅ Premium categories endpoint working correctly ({len(categories)} categories)")
                    core_tests.append(True)
                else:
                    print(f"   ❌ Premium categories endpoint returned no categories")
                    core_tests.append(False)
            else:
                print(f"   ❌ Premium categories endpoint missing required fields")
                core_tests.append(False)
        else:
            core_tests.append(False)
        
        # Test 4: Off-Beaten-Path Info Endpoint
        print(f"\n🗺️ Testing Off-Beaten-Path Info Endpoint")
        success, response = self.run_test(
            "Off-Beaten-Path Info",
            "GET",
            "premium/off-beaten-path-info",
            200
        )
        
        if success:
            if 'algorithm_info' in response:
                algorithm_info = response['algorithm_info']
                required_fields = ['description', 'scoring_criteria', 'score_interpretation']
                missing_fields = [field for field in required_fields if field not in algorithm_info]
                
                if not missing_fields:
                    print(f"   ✅ Off-beaten-path info endpoint working correctly")
                    core_tests.append(True)
                else:
                    print(f"   ❌ Off-beaten-path info endpoint missing fields: {missing_fields}")
                    core_tests.append(False)
            else:
                print(f"   ❌ Off-beaten-path info endpoint missing algorithm_info")
                core_tests.append(False)
        else:
            core_tests.append(False)
        
        passed_core_tests = sum(core_tests)
        total_core_tests = len(core_tests)
        
        print(f"\n📊 Core Functionality Test Results")
        print("=" * 70)
        print(f"Passed: {passed_core_tests}/{total_core_tests}")
        
        if passed_core_tests == total_core_tests:
            print("🎉 ALL CORE FUNCTIONALITY ENDPOINTS WORKING!")
            return True
        else:
            print("❌ SOME CORE FUNCTIONALITY ENDPOINTS HAVE ISSUES")
            return False

    def test_ttt_shop_endpoints(self):
        """Test TTT purchase endpoints with different amounts (5, 20, 50)"""
        print(f"\n🛒 Testing TTT Shop Endpoints")
        print("=" * 70)
        
        ttt_packs = [
            {"amount": 5, "expected_price": "1.99€"},
            {"amount": 20, "expected_price": "5.99€"}, 
            {"amount": 50, "expected_price": "12.99€"}
        ]
        
        shop_tests = []
        shop_user = f"ttt_shop_user_{int(time.time())}"
        
        for pack in ttt_packs:
            amount = pack["amount"]
            expected_price = pack["expected_price"]
            
            print(f"\n💳 Testing TTT Pack: {amount} TTT ({expected_price})")
            
            # Test TTT purchase endpoint
            purchase_data = {
                "user_session": shop_user,
                "ttt_amount": amount,
                "payment_method": "stripe"
            }
            
            success, response = self.run_test(
                f"TTT Purchase - {amount} TTT",
                "POST",
                "credits/purchase",
                200,
                data=purchase_data
            )
            
            if success:
                # Verify response structure
                required_fields = ['ttt_purchased', 'pack_price', 'new_balance', 'currency']
                missing_fields = [field for field in required_fields if field not in response]
                
                if not missing_fields:
                    ttt_purchased = response.get('ttt_purchased', 0)
                    pack_price = response.get('pack_price', '')
                    currency = response.get('currency', '')
                    
                    # Verify correct amount and pricing
                    if (ttt_purchased == amount and 
                        pack_price == expected_price and 
                        currency == 'TTT'):
                        print(f"   ✅ {amount} TTT pack working correctly")
                        shop_tests.append(True)
                    else:
                        print(f"   ❌ {amount} TTT pack has incorrect values")
                        print(f"      Expected: {amount} TTT, {expected_price}, TTT currency")
                        print(f"      Got: {ttt_purchased} TTT, {pack_price}, {currency} currency")
                        shop_tests.append(False)
                else:
                    print(f"   ❌ {amount} TTT pack missing fields: {missing_fields}")
                    shop_tests.append(False)
            else:
                print(f"   ❌ {amount} TTT pack purchase failed")
                shop_tests.append(False)
        
        # Test invalid pack sizes
        print(f"\n🚫 Testing Invalid TTT Pack Sizes")
        invalid_amounts = [1, 3, 10, 100]
        
        for invalid_amount in invalid_amounts:
            purchase_data = {
                "user_session": f"invalid_user_{int(time.time())}",
                "ttt_amount": invalid_amount,
                "payment_method": "stripe"
            }
            
            success, response = self.run_test(
                f"Invalid TTT Purchase - {invalid_amount} TTT (Expect 400)",
                "POST",
                "credits/purchase",
                400,  # Expecting error
                data=purchase_data
            )
            
            if success:
                # Check if error is in detail field (FastAPI format) or direct response
                error_field = response.get('error') or response.get('detail', {}).get('error')
                valid_packs_field = response.get('valid_packs') or response.get('detail', {}).get('valid_packs')
                
                if (error_field == 'invalid_pack_size' and 
                    valid_packs_field == [5, 20, 50]):
                    print(f"   ✅ Invalid pack {invalid_amount} correctly rejected")
                    shop_tests.append(True)
                else:
                    print(f"   ❌ Invalid pack {invalid_amount} not properly handled")
                    shop_tests.append(False)
            else:
                print(f"   ❌ Invalid pack {invalid_amount} test failed")
                shop_tests.append(False)
        
        passed_shop_tests = sum(shop_tests)
        total_shop_tests = len(shop_tests)
        
        print(f"\n📊 TTT Shop Test Results")
        print("=" * 70)
        print(f"Passed: {passed_shop_tests}/{total_shop_tests}")
        
        if passed_shop_tests == total_shop_tests:
            print("🎉 ALL TTT SHOP ENDPOINTS WORKING!")
            return True
        else:
            print("❌ SOME TTT SHOP ENDPOINTS HAVE ISSUES")
            return False

    def test_premium_subscription_endpoints(self):
        """Test premium subscription status endpoints"""
        print(f"\n👑 Testing Premium Subscription Endpoints")
        print("=" * 70)
        
        premium_tests = []
        premium_user = f"premium_test_user_{int(time.time())}"
        
        # Test 1: Premium Status for Non-Premium User
        print(f"\n📋 Testing Premium Status - Non-Premium User")
        success, response = self.run_test(
            "Premium Status - Non-Premium",
            "GET",
            f"premium/status/{premium_user}",
            200
        )
        
        if success:
            if response.get('is_premium') == False:
                print(f"   ✅ Non-premium user status correct")
                premium_tests.append(True)
            else:
                print(f"   ❌ Non-premium user status incorrect")
                premium_tests.append(False)
        else:
            premium_tests.append(False)
        
        # Test 2: Premium Subscription Creation
        print(f"\n💳 Testing Premium Subscription Creation")
        success, response = self.run_test(
            "Premium Subscribe - Monthly",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": premium_user, "subscription_type": "monthly"}
        )
        
        if success:
            if 'end_date' in response:
                print(f"   ✅ Premium subscription created successfully")
                premium_tests.append(True)
            else:
                print(f"   ❌ Premium subscription creation failed: missing end_date")
                premium_tests.append(False)
        else:
            premium_tests.append(False)
        
        # Test 3: Premium Status for Premium User
        print(f"\n👑 Testing Premium Status - Premium User")
        success, response = self.run_test(
            "Premium Status - Premium User",
            "GET",
            f"premium/status/{premium_user}",
            200
        )
        
        if success:
            if (response.get('is_premium') == True and 
                'subscription_type' in response and
                'end_date' in response):
                print(f"   ✅ Premium user status correct")
                premium_tests.append(True)
            else:
                print(f"   ❌ Premium user status incorrect")
                premium_tests.append(False)
        else:
            premium_tests.append(False)
        
        # Test 4: Premium Subscription Update
        print(f"\n🔄 Testing Premium Subscription Update")
        success, response = self.run_test(
            "Premium Subscribe - Yearly Update",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": premium_user, "subscription_type": "yearly"}
        )
        
        if success:
            if 'end_date' in response:
                print(f"   ✅ Premium subscription updated to yearly")
                premium_tests.append(True)
            else:
                print(f"   ❌ Premium subscription update failed")
                premium_tests.append(False)
        else:
            premium_tests.append(False)
        
        passed_premium_tests = sum(premium_tests)
        total_premium_tests = len(premium_tests)
        
        print(f"\n📊 Premium Subscription Test Results")
        print("=" * 70)
        print(f"Passed: {passed_premium_tests}/{total_premium_tests}")
        
        if passed_premium_tests == total_premium_tests:
            print("🎉 ALL PREMIUM SUBSCRIPTION ENDPOINTS WORKING!")
            return True
        else:
            print("❌ SOME PREMIUM SUBSCRIPTION ENDPOINTS HAVE ISSUES")
            return False

    def test_error_handling_and_status_codes(self):
        """Test error handling and status codes remain correct"""
        print(f"\n🚨 Testing Error Handling and Status Codes")
        print("=" * 70)
        
        error_tests = []
        
        # Test 1: Invalid User Session (422 Validation Error)
        print(f"\n❌ Testing Invalid User Session")
        success, response = self.run_test(
            "Invalid User Session (Expect 422)",
            "GET",
            "credits/balance/",  # Empty user session
            404  # Expecting 404 for invalid route
        )
        error_tests.append(success)
        
        # Test 2: Insufficient TTT (402 Payment Required)
        print(f"\n💸 Testing Insufficient TTT Error")
        zero_ttt_user = f"zero_ttt_user_{int(time.time())}"
        
        # First consume all TTT
        balance_success, balance_response = self.run_test(
            "Get Balance for Zero TTT Test",
            "GET",
            f"credits/balance/{zero_ttt_user}",
            200
        )
        
        if balance_success:
            initial_balance = balance_response.get('ttt_balance', 0)
            if initial_balance > 0:
                # Consume all TTT
                consumption_data = {
                    "user_session": zero_ttt_user,
                    "ttt_amount": initial_balance,
                    "activity_type": "test",
                    "description": "Consume all TTT for error test"
                }
                
                self.run_test(
                    "Consume All TTT",
                    "POST",
                    "credits/consume",
                    200,
                    data=consumption_data
                )
        
        # Now test insufficient TTT error
        insufficient_data = {
            "user_session": zero_ttt_user,
            "ttt_amount": 1,
            "activity_type": "search",
            "description": "Test insufficient TTT error"
        }
        
        success, response = self.run_test(
            "Insufficient TTT Error (Expect 402)",
            "POST",
            "credits/consume",
            402,  # Expecting Payment Required
            data=insufficient_data
        )
        
        if success:
            # Check if error is in detail field (FastAPI format) or direct response
            error_field = response.get('error') or response.get('detail', {}).get('error')
            
            if error_field == 'insufficient_ttt':
                print(f"   ✅ Insufficient TTT error handled correctly")
                error_tests.append(True)
            else:
                print(f"   ❌ Insufficient TTT error not handled correctly")
                error_tests.append(False)
        
        # Test 3: Invalid Pack Size (400 Bad Request)
        print(f"\n📦 Testing Invalid Pack Size Error")
        invalid_pack_data = {
            "user_session": f"invalid_pack_user_{int(time.time())}",
            "ttt_amount": 99,  # Invalid pack size
            "payment_method": "stripe"
        }
        
        success, response = self.run_test(
            "Invalid Pack Size Error (Expect 400)",
            "POST",
            "credits/purchase",
            400,  # Expecting Bad Request
            data=invalid_pack_data
        )
        
        if success:
            # Check if error is in detail field (FastAPI format) or direct response
            error_field = response.get('error') or response.get('detail', {}).get('error')
            
            if error_field == 'invalid_pack_size':
                print(f"   ✅ Invalid pack size error handled correctly")
                error_tests.append(True)
            else:
                print(f"   ❌ Invalid pack size error not handled correctly")
                error_tests.append(False)
        
        # Test 4: Non-existent Endpoint (404 Not Found)
        print(f"\n🔍 Testing Non-existent Endpoint")
        success, response = self.run_test(
            "Non-existent Endpoint (Expect 404)",
            "GET",
            "non-existent-endpoint",
            404  # Expecting Not Found
        )
        error_tests.append(success)
        
        passed_error_tests = sum(error_tests)
        total_error_tests = len(error_tests)
        
        print(f"\n📊 Error Handling Test Results")
        print("=" * 70)
        print(f"Passed: {passed_error_tests}/{total_error_tests}")
        
        if passed_error_tests == total_error_tests:
            print("🎉 ALL ERROR HANDLING WORKING CORRECTLY!")
            return True
        else:
            print("❌ SOME ERROR HANDLING HAS ISSUES")
            return False

    def run_all_translation_tests(self):
        """Run all translation functionality tests"""
        print("🌐 STARTING TRANSLATION FUNCTIONALITY TESTING")
        print("=" * 80)
        print("Focus: Ensuring backend stability after frontend translation changes")
        print("Key endpoints: /api/credits/balance, /api/premium/categories, /api/premium/off-beaten-path-info, /api/premium/subscribe")
        print("=" * 80)
        
        tests = [
            ("Translation Endpoints Consistency", self.test_translation_endpoints_consistency),
            ("Core Functionality Endpoints", self.test_core_functionality_endpoints),
            ("TTT Shop Endpoints", self.test_ttt_shop_endpoints),
            ("Premium Subscription Endpoints", self.test_premium_subscription_endpoints),
            ("Error Handling and Status Codes", self.test_error_handling_and_status_codes)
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
        
        print(f"\n📊 TRANSLATION FUNCTIONALITY TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL TRANSLATION FUNCTIONALITY TESTS PASSED!")
            print("✅ Backend is stable after frontend translation changes")
            print("✅ All API endpoints return consistent data regardless of language")
            print("✅ Core functionality (credits, TTT, premium) working correctly")
            print("✅ TTT shop endpoints working with all pack sizes")
            print("✅ Premium subscription endpoints functioning properly")
            print("✅ Error handling and status codes remain correct")
            return True
        else:
            print("❌ SOME TRANSLATION FUNCTIONALITY TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            return False

if __name__ == "__main__":
    print("🚀 Starting Translation Functionality Testing...")
    
    tester = TranslationTester()
    success = tester.run_all_translation_tests()
    
    if success:
        print("\n🎉 TRANSLATION TESTING COMPLETED SUCCESSFULLY!")
        sys.exit(0)
    else:
        print("\n❌ TRANSLATION TESTING COMPLETED WITH FAILURES!")
        sys.exit(1)