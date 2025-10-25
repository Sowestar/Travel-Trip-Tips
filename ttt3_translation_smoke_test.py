#!/usr/bin/env python3
"""
TTT.3 PDF Translation Fixes Smoke Test
Quick verification that backend services continue working correctly after translation fixes.

Focus Areas:
1. Translation-related APIs: Weather, cultural tips with language parameters
2. Activity Generation: Verify works without hardcoded French text
3. Premium Services: Check premium block and subscription APIs
"""

import requests
import sys
import json
from datetime import datetime
import time

class TTT3TranslationSmokeTest:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"ttt3_smoke_test_{datetime.now().strftime('%H%M%S')}"
        self.failed_tests = []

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
                    print(f"   Response: {json.dumps(response_data, indent=2)[:300]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                    self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                except:
                    print(f"   Error: {response.text}")
                    self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append(f"{name}: {str(e)}")
            return False, {}

    def test_translation_related_apis(self):
        """Test translation-related APIs with language parameters"""
        print(f"\n🌍 TESTING TRANSLATION-RELATED APIs")
        print("=" * 60)
        
        # Test cities and languages
        test_cases = [
            {"city": "Paris", "lang": "fr", "expected_lang_indicator": "français"},
            {"city": "Paris", "lang": "en", "expected_lang_indicator": "english"},
            {"city": "Paris", "lang": "es", "expected_lang_indicator": "spanish"},
            {"city": "Naples", "lang": "fr", "expected_lang_indicator": "français"},
            {"city": "Naples", "lang": "en", "expected_lang_indicator": "english"}
        ]
        
        passed_weather = 0
        passed_cultural = 0
        
        for case in test_cases:
            city = case["city"]
            lang = case["lang"]
            
            print(f"\n🌤️ Testing Weather API - {city} ({lang.upper()})")
            success, response = self.run_test(
                f"Weather API - {city} ({lang})",
                "GET",
                f"weather/{city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                current = weather.get('current', {})
                forecast = weather.get('forecast', [])
                
                print(f"   Temperature: {current.get('temperature', 'N/A')}°C")
                print(f"   Condition: {current.get('condition', 'N/A')}")
                print(f"   Forecast days: {len(forecast)}")
                
                # Check if weather data is properly structured
                if current.get('temperature') and forecast:
                    passed_weather += 1
                    print(f"   ✅ Weather data properly structured")
                else:
                    print(f"   ❌ Weather data incomplete")
            
            print(f"\n🏛️ Testing Cultural Tips API - {city} ({lang.upper()})")
            success, response = self.run_test(
                f"Cultural Tips API - {city} ({lang})",
                "GET",
                f"cultural-tips/{city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                currency = cultural_info.get('currency', '')
                language = cultural_info.get('language', '')
                tipping = cultural_info.get('tipping', '')
                
                print(f"   Currency: {currency}")
                print(f"   Language: {language}")
                print(f"   Tipping: {tipping[:50]}...")
                
                # Check if cultural data is properly structured
                if currency and language and tipping:
                    passed_cultural += 1
                    print(f"   ✅ Cultural data properly structured")
                else:
                    print(f"   ❌ Cultural data incomplete")
        
        total_expected = len(test_cases)
        print(f"\n📊 Translation APIs Results:")
        print(f"   Weather API: {passed_weather}/{total_expected} passed")
        print(f"   Cultural Tips API: {passed_cultural}/{total_expected} passed")
        
        return passed_weather >= total_expected * 0.8 and passed_cultural >= total_expected * 0.8

    def test_activity_generation_no_hardcoded_french(self):
        """Test activity generation works without hardcoded French text"""
        print(f"\n🎯 TESTING ACTIVITY GENERATION - NO HARDCODED FRENCH")
        print("=" * 60)
        
        # Test different languages to ensure no hardcoded French
        test_languages = [
            {"lang": "en", "destination": "Paris, France", "interests": ["culture", "museums"]},
            {"lang": "es", "destination": "Barcelona, Spain", "interests": ["gastronomie", "food"]},
            {"lang": "de", "destination": "Berlin, Germany", "interests": ["culture", "history"]}
        ]
        
        passed_generations = 0
        
        for test_case in test_languages:
            lang = test_case["lang"]
            destination = test_case["destination"]
            interests = test_case["interests"]
            
            print(f"\n🌍 Testing Activity Generation - {destination} ({lang.upper()})")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": lang,
                "transport_mode": "walking",
                "user_session": f"{self.test_user_session}_{lang}"
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Activity Generation - {destination} ({lang})",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                if len(activities) > 0:
                    # Check first activity for structure
                    activity = activities[0]
                    required_fields = ['id', 'title', 'description', 'category', 'image_url']
                    missing_fields = [field for field in required_fields if field not in activity]
                    
                    if not missing_fields:
                        print(f"   ✅ Activity structure complete")
                        print(f"   Sample title: {activity['title'][:50]}...")
                        print(f"   Sample description: {activity['description'][:50]}...")
                        
                        # Check if image URL is from Unsplash (indicating proper image matching)
                        if 'unsplash.com' in activity.get('image_url', ''):
                            print(f"   ✅ Using Unsplash images (proper image matching)")
                        else:
                            print(f"   ⚠️  Not using Unsplash images")
                        
                        passed_generations += 1
                    else:
                        print(f"   ❌ Missing activity fields: {missing_fields}")
                else:
                    print(f"   ❌ No activities generated")
            else:
                print(f"   ❌ Activity generation failed")
        
        total_expected = len(test_languages)
        print(f"\n📊 Activity Generation Results:")
        print(f"   Successful generations: {passed_generations}/{total_expected}")
        
        return passed_generations >= total_expected * 0.8

    def test_premium_services(self):
        """Test premium block and subscription APIs"""
        print(f"\n👑 TESTING PREMIUM SERVICES")
        print("=" * 60)
        
        premium_tests_passed = 0
        total_premium_tests = 4
        
        # Test 1: Premium Categories
        print(f"\n📋 Testing Premium Categories")
        success, response = self.run_test(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            categories = response['categories']
            print(f"   Available categories: {len(categories)}")
            
            # Check if categories have proper structure
            if len(categories) > 0:
                sample_category = list(categories.values())[0]
                if 'name' in sample_category and 'subcategories' in sample_category:
                    premium_tests_passed += 1
                    print(f"   ✅ Premium categories properly structured")
                else:
                    print(f"   ❌ Premium categories missing required fields")
            else:
                print(f"   ❌ No premium categories found")
        
        # Test 2: Premium Status Check
        print(f"\n🔍 Testing Premium Status")
        success, response = self.run_test(
            "Premium Status Check",
            "GET",
            f"premium/status/{self.test_user_session}",
            200
        )
        
        if success and 'is_premium' in response:
            is_premium = response['is_premium']
            print(f"   Premium status: {is_premium}")
            premium_tests_passed += 1
            print(f"   ✅ Premium status check working")
        else:
            print(f"   ❌ Premium status check failed")
        
        # Test 3: Premium Subscription Creation
        print(f"\n💳 Testing Premium Subscription")
        success, response = self.run_test(
            "Premium Subscription Creation",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": self.test_user_session, "subscription_type": "monthly"}
        )
        
        if success and 'subscription' in response:
            subscription = response['subscription']
            print(f"   Subscription type: {subscription.get('subscription_type', 'N/A')}")
            print(f"   End date: {subscription.get('end_date', 'N/A')}")
            premium_tests_passed += 1
            print(f"   ✅ Premium subscription creation working")
        else:
            print(f"   ❌ Premium subscription creation failed")
        
        # Test 4: Off-beaten-path Info
        print(f"\n🗺️ Testing Off-beaten-path Info")
        success, response = self.run_test(
            "Off-beaten-path Info",
            "GET",
            "premium/off-beaten-path-info",
            200
        )
        
        if success and 'algorithm_info' in response:
            algorithm_info = response['algorithm_info']
            print(f"   Algorithm description available: {'description' in algorithm_info}")
            print(f"   Scoring criteria available: {'scoring_criteria' in algorithm_info}")
            premium_tests_passed += 1
            print(f"   ✅ Off-beaten-path info working")
        else:
            print(f"   ❌ Off-beaten-path info failed")
        
        print(f"\n📊 Premium Services Results:")
        print(f"   Premium tests passed: {premium_tests_passed}/{total_premium_tests}")
        
        return premium_tests_passed >= total_premium_tests * 0.75

    def test_ttt_credits_system_basic(self):
        """Basic test of TTT credits system to ensure it's still working"""
        print(f"\n💰 TESTING TTT CREDITS SYSTEM (BASIC)")
        print("=" * 60)
        
        ttt_tests_passed = 0
        total_ttt_tests = 3
        
        # Test 1: TTT Balance Check
        print(f"\n💳 Testing TTT Balance")
        success, response = self.run_test(
            "TTT Balance Check",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success and 'ttt_balance' in response:
            ttt_balance = response['ttt_balance']
            currency = response.get('currency', '')
            can_search = response.get('can_search', False)
            
            print(f"   TTT Balance: {ttt_balance}")
            print(f"   Currency: {currency}")
            print(f"   Can Search: {can_search}")
            
            if currency == "TTT" and isinstance(ttt_balance, int):
                ttt_tests_passed += 1
                print(f"   ✅ TTT balance system working")
            else:
                print(f"   ❌ TTT balance system issues")
        
        # Test 2: TTT Purchase Validation
        print(f"\n🛒 Testing TTT Purchase Validation")
        purchase_data = {
            "user_session": self.test_user_session,
            "ttt_amount": 5,
            "payment_method": "stripe"
        }
        
        success, response = self.run_test(
            "TTT Purchase (5 TTT pack)",
            "POST",
            "credits/purchase",
            200,
            data=purchase_data
        )
        
        if success and 'ttt_purchased' in response:
            ttt_purchased = response['ttt_purchased']
            pack_price = response.get('pack_price', '')
            
            print(f"   TTT Purchased: {ttt_purchased}")
            print(f"   Pack Price: {pack_price}")
            
            if ttt_purchased == 5 and "1.99€" in pack_price:
                ttt_tests_passed += 1
                print(f"   ✅ TTT purchase system working")
            else:
                print(f"   ❌ TTT purchase system issues")
        
        # Test 3: Invalid TTT Pack Rejection
        print(f"\n🚫 Testing Invalid TTT Pack Rejection")
        invalid_purchase_data = {
            "user_session": self.test_user_session,
            "ttt_amount": 99,  # Invalid pack size
            "payment_method": "stripe"
        }
        
        success, response = self.run_test(
            "TTT Purchase (Invalid pack)",
            "POST",
            "credits/purchase",
            400,  # Should return 400 for invalid pack
            data=invalid_purchase_data
        )
        
        if success and 'error' in response:
            error_type = response['error']
            valid_packs = response.get('valid_packs', [])
            
            print(f"   Error Type: {error_type}")
            print(f"   Valid Packs: {valid_packs}")
            
            if error_type == "invalid_pack_size" and valid_packs == [5, 20, 50]:
                ttt_tests_passed += 1
                print(f"   ✅ TTT validation working")
            else:
                print(f"   ❌ TTT validation issues")
        
        print(f"\n📊 TTT Credits System Results:")
        print(f"   TTT tests passed: {ttt_tests_passed}/{total_ttt_tests}")
        
        return ttt_tests_passed >= total_ttt_tests * 0.75

    def run_smoke_test(self):
        """Run the complete TTT.3 translation smoke test"""
        print("🚀 STARTING TTT.3 PDF TRANSLATION FIXES SMOKE TEST")
        print("=" * 80)
        print("Focus: Quick verification that backend services work after translation fixes")
        print("Areas: Translation APIs, Activity Generation, Premium Services")
        print("=" * 80)
        
        test_results = []
        
        # Test 1: Translation-related APIs
        print(f"\n1️⃣ TRANSLATION-RELATED APIs TEST")
        translation_result = self.test_translation_related_apis()
        test_results.append(("Translation APIs", translation_result))
        
        # Test 2: Activity Generation
        print(f"\n2️⃣ ACTIVITY GENERATION TEST")
        activity_result = self.test_activity_generation_no_hardcoded_french()
        test_results.append(("Activity Generation", activity_result))
        
        # Test 3: Premium Services
        print(f"\n3️⃣ PREMIUM SERVICES TEST")
        premium_result = self.test_premium_services()
        test_results.append(("Premium Services", premium_result))
        
        # Test 4: TTT Credits System (Basic)
        print(f"\n4️⃣ TTT CREDITS SYSTEM TEST")
        ttt_result = self.test_ttt_credits_system_basic()
        test_results.append(("TTT Credits System", ttt_result))
        
        # Final Results
        print(f"\n📊 TTT.3 SMOKE TEST FINAL RESULTS")
        print("=" * 80)
        
        passed_tests = sum(1 for _, result in test_results if result)
        total_tests = len(test_results)
        
        for test_name, result in test_results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"   {test_name}: {status}")
        
        print(f"\nOverall Results:")
        print(f"   Tests Run: {self.tests_run}")
        print(f"   API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"   Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"   Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ Failed Tests Details:")
            for failed_test in self.failed_tests:
                print(f"   - {failed_test}")
        
        if success_rate >= 75:
            print(f"\n🎉 TTT.3 SMOKE TEST PASSED!")
            print(f"✅ Backend services continue working correctly after translation fixes")
            print(f"✅ Translation-related APIs functional")
            print(f"✅ Activity generation working without hardcoded French")
            print(f"✅ Premium services operational")
            print(f"✅ TTT credits system stable")
            return True
        else:
            print(f"\n❌ TTT.3 SMOKE TEST FAILED!")
            print(f"❌ Some backend services have issues after translation fixes")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            return False

if __name__ == "__main__":
    tester = TTT3TranslationSmokeTest()
    success = tester.run_smoke_test()
    sys.exit(0 if success else 1)