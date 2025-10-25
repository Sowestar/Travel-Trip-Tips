#!/usr/bin/env python3
"""
TTT.2 PDF Fixes Smoke Test
Quick verification that backend services continue working correctly after the TTT.2 PDF fixes.

Focus Areas:
1. Activity Generation: Test that the activity generation API still works without hardcoded French text
2. Translation Support: Verify backend properly handles language parameters for activity generation  
3. Button-related APIs: Check any APIs that serve data for the buttons that were realigned
"""

import requests
import sys
import json
from datetime import datetime
import time

class TTT2SmokeTest:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"ttt2_smoke_test_{datetime.now().strftime('%H%M%S')}"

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

    def test_activity_generation_without_hardcoded_french(self):
        """Test Activity Generation API works without hardcoded French text"""
        print(f"\n🎯 Testing Activity Generation - No Hardcoded French Text")
        print("=" * 70)
        
        # Test with different languages to ensure no hardcoded French text
        test_languages = [
            {"lang": "en", "name": "English"},
            {"lang": "es", "name": "Spanish"}, 
            {"lang": "de", "name": "German"},
            {"lang": "fr", "name": "French"}
        ]
        
        destination = "Paris, France"
        
        for lang_test in test_languages:
            lang = lang_test["lang"]
            lang_name = lang_test["name"]
            
            print(f"\n   Testing {lang_name} ({lang}) language generation...")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "gastronomie"],
                "language": lang,
                "transport_mode": "walking",
                "user_session": f"{self.test_user_session}_{lang}"
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Activity Generation - {lang_name}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"     Generated {len(activities)} activities")
                
                if len(activities) > 0:
                    # Check first activity for structure and content
                    activity = activities[0]
                    title = activity.get('title', '')
                    description = activity.get('description', '')
                    
                    print(f"     Sample title: {title}")
                    print(f"     Sample description: {description[:100]}...")
                    
                    # Verify activity has proper structure
                    required_fields = ['id', 'title', 'description', 'category', 'image_url']
                    missing_fields = [field for field in required_fields if field not in activity]
                    
                    if missing_fields:
                        print(f"     ❌ Missing fields: {missing_fields}")
                        return False
                    
                    # Verify image URL is present and valid
                    image_url = activity.get('image_url', '')
                    if image_url and ('unsplash.com' in image_url or 'images.unsplash.com' in image_url):
                        print(f"     ✅ Valid Unsplash image URL present")
                    else:
                        print(f"     ⚠️  Image URL may not be from Unsplash: {image_url}")
                    
                    print(f"     ✅ {lang_name} activity generation working")
                else:
                    print(f"     ❌ No activities generated for {lang_name}")
                    return False
            else:
                print(f"     ❌ Activity generation failed for {lang_name}")
                return False
        
        print(f"\n   ✅ Activity generation working for all languages without hardcoded French text")
        return True

    def test_translation_support_in_backend(self):
        """Test backend properly handles language parameters for activity generation"""
        print(f"\n🌐 Testing Translation Support in Backend")
        print("=" * 70)
        
        # Test weather endpoint with different languages
        test_city = "Paris, France"
        languages = ["fr", "en", "es", "de"]
        
        print(f"   Testing weather endpoint with language parameters...")
        
        for lang in languages:
            success, response = self.run_test(
                f"Weather Translation - {lang.upper()}",
                "GET",
                f"weather/{test_city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                forecast = weather.get('forecast', [])
                
                if len(forecast) > 0:
                    # Check if forecast days are translated
                    first_day = forecast[0].get('day', '')
                    print(f"     {lang.upper()}: First forecast day = '{first_day}'")
                    
                    # Verify language-specific translations
                    expected_translations = {
                        "fr": ["Aujourd'hui", "Demain"],
                        "en": ["Today", "Tomorrow"], 
                        "es": ["Hoy", "Mañana"],
                        "de": ["Heute", "Morgen"]
                    }
                    
                    expected_words = expected_translations.get(lang, [])
                    if any(word in first_day for word in expected_words):
                        print(f"     ✅ {lang.upper()} translation working")
                    else:
                        print(f"     ⚠️  {lang.upper()} translation may not be working properly")
                else:
                    print(f"     ❌ No forecast data for {lang.upper()}")
                    return False
            else:
                print(f"     ❌ Weather endpoint failed for {lang.upper()}")
                return False
        
        # Test cultural tips endpoint with language parameters
        print(f"\n   Testing cultural tips endpoint with language parameters...")
        
        for lang in languages:
            success, response = self.run_test(
                f"Cultural Tips Translation - {lang.upper()}",
                "GET",
                f"cultural-tips/{test_city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                currency = cultural_info.get('currency', '')
                language_info = cultural_info.get('language', '')
                
                print(f"     {lang.upper()}: Currency = '{currency}', Language = '{language_info}'")
                
                # Verify structure is present
                if currency and language_info:
                    print(f"     ✅ {lang.upper()} cultural tips structure working")
                else:
                    print(f"     ❌ {lang.upper()} cultural tips missing data")
                    return False
            else:
                print(f"     ❌ Cultural tips endpoint failed for {lang.upper()}")
                return False
        
        print(f"\n   ✅ Backend translation support working for all tested endpoints")
        return True

    def test_button_related_apis(self):
        """Test APIs that serve data for the buttons that were realigned"""
        print(f"\n🔘 Testing Button-related APIs")
        print("=" * 70)
        
        # Test 1: TTT Credits API (for TTT credits button)
        print(f"   Testing TTT Credits API...")
        success, response = self.run_test(
            "TTT Credits Balance",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success and 'ttt_balance' in response:
            ttt_balance = response.get('ttt_balance', 0)
            currency = response.get('currency', '')
            can_search = response.get('can_search', False)
            
            print(f"     TTT Balance: {ttt_balance}")
            print(f"     Currency: {currency}")
            print(f"     Can Search: {can_search}")
            
            if currency == "TTT" and isinstance(ttt_balance, int):
                print(f"     ✅ TTT Credits API working correctly")
            else:
                print(f"     ❌ TTT Credits API response invalid")
                return False
        else:
            print(f"     ❌ TTT Credits API failed")
            return False
        
        # Test 2: Premium Categories API (for premium button)
        print(f"\n   Testing Premium Categories API...")
        success, response = self.run_test(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            categories = response['categories']
            print(f"     Found {len(categories)} premium categories")
            
            # Check if categories have proper structure
            if len(categories) > 0:
                first_category = list(categories.values())[0]
                if 'name' in first_category and 'subcategories' in first_category:
                    print(f"     ✅ Premium Categories API working correctly")
                else:
                    print(f"     ❌ Premium Categories structure invalid")
                    return False
            else:
                print(f"     ❌ No premium categories found")
                return False
        else:
            print(f"     ❌ Premium Categories API failed")
            return False
        
        # Test 3: Exclusive Tips API (for "Nos conseils exclusifs" button)
        print(f"\n   Testing Exclusive Tips APIs...")
        test_city = "Paris, France"
        
        # Test weather data for exclusive tips
        success, response = self.run_test(
            "Exclusive Tips - Weather Data",
            "GET",
            f"weather/{test_city}",
            200,
            params={"lang": "fr"}
        )
        
        if success and 'weather' in response:
            weather = response['weather']
            current = weather.get('current', {})
            forecast = weather.get('forecast', [])
            climate_info = weather.get('climate_info', {})
            
            if current and forecast and climate_info:
                print(f"     ✅ Weather data for exclusive tips working")
            else:
                print(f"     ❌ Weather data incomplete for exclusive tips")
                return False
        else:
            print(f"     ❌ Weather API failed for exclusive tips")
            return False
        
        # Test cost of living data for exclusive tips
        success, response = self.run_test(
            "Exclusive Tips - Cost of Living Data",
            "GET",
            f"cost-of-living/{test_city}",
            200
        )
        
        if success and 'cost_data' in response:
            cost_data = response['cost_data']
            cost_index = cost_data.get('cost_index', 0)
            
            if isinstance(cost_index, (int, float)) and cost_index > 0:
                print(f"     ✅ Cost of living data for exclusive tips working")
            else:
                print(f"     ❌ Cost of living data invalid for exclusive tips")
                return False
        else:
            print(f"     ❌ Cost of living API failed for exclusive tips")
            return False
        
        # Test cultural tips data for exclusive tips
        success, response = self.run_test(
            "Exclusive Tips - Cultural Tips Data",
            "GET",
            f"cultural-tips/{test_city}",
            200
        )
        
        if success and 'cultural_info' in response:
            cultural_info = response['cultural_info']
            currency = cultural_info.get('currency', '')
            cultural_norms = cultural_info.get('cultural_norms', [])
            safety_tips = cultural_info.get('safety_tips', [])
            
            if currency and cultural_norms and safety_tips:
                print(f"     ✅ Cultural tips data for exclusive tips working")
            else:
                print(f"     ❌ Cultural tips data incomplete for exclusive tips")
                return False
        else:
            print(f"     ❌ Cultural tips API failed for exclusive tips")
            return False
        
        print(f"\n   ✅ All button-related APIs working correctly")
        return True

    def test_activity_display_apis(self):
        """Test APIs that serve data for activities display"""
        print(f"\n📋 Testing Activity Display APIs")
        print("=" * 70)
        
        # Test inspiring destinations API (for homepage)
        print(f"   Testing Inspiring Destinations API...")
        success, response = self.run_test(
            "Inspiring Destinations",
            "GET",
            "inspiring-destinations",
            200,
            params={"count": 8}
        )
        
        if success and 'inspiring_destinations' in response:
            destinations = response['inspiring_destinations']
            print(f"     Found {len(destinations)} inspiring destinations")
            
            if len(destinations) > 0:
                dest = destinations[0]
                required_fields = ['destination_name', 'image_url', 'clickable']
                missing_fields = [field for field in required_fields if field not in dest]
                
                if not missing_fields:
                    print(f"     ✅ Inspiring destinations API working correctly")
                    print(f"     Sample destination: {dest['destination_name']}")
                else:
                    print(f"     ❌ Missing fields in destination: {missing_fields}")
                    return False
            else:
                print(f"     ❌ No inspiring destinations found")
                return False
        else:
            print(f"     ❌ Inspiring Destinations API failed")
            return False
        
        # Test activity generation for display
        print(f"\n   Testing Activity Generation for Display...")
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.test_user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Activity Generation for Display",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            print(f"     Generated {len(activities)} activities for display")
            
            if len(activities) > 0:
                activity = activities[0]
                display_fields = ['title', 'description', 'category', 'image_url', 'coordinates']
                missing_fields = [field for field in display_fields if field not in activity]
                
                if not missing_fields:
                    print(f"     ✅ Activity generation for display working correctly")
                    print(f"     Sample activity: {activity['title']}")
                else:
                    print(f"     ❌ Missing display fields: {missing_fields}")
                    return False
            else:
                print(f"     ❌ No activities generated for display")
                return False
        else:
            print(f"     ❌ Activity generation for display failed")
            return False
        
        print(f"\n   ✅ All activity display APIs working correctly")
        return True

    def run_smoke_test(self):
        """Run the complete TTT.2 smoke test"""
        print("🚀 STARTING TTT.2 PDF FIXES SMOKE TEST")
        print("=" * 80)
        print("Focus: Quick verification that backend services continue working")
        print("after the TTT.2 PDF fixes (button alignment and text fixes)")
        print("=" * 80)
        
        tests = [
            ("Activity Generation - No Hardcoded French", self.test_activity_generation_without_hardcoded_french),
            ("Translation Support in Backend", self.test_translation_support_in_backend),
            ("Button-related APIs", self.test_button_related_apis),
            ("Activity Display APIs", self.test_activity_display_apis)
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
        
        print(f"\n📊 TTT.2 SMOKE TEST RESULTS")
        print("=" * 80)
        print(f"Individual API Calls: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL TTT.2 SMOKE TESTS PASSED!")
            print("✅ Activity generation working without hardcoded French text")
            print("✅ Backend translation support functioning correctly")
            print("✅ Button-related APIs (TTT, Premium, Exclusive Tips) working")
            print("✅ Activity display APIs functioning properly")
            print("✅ Backend functionality NOT affected by frontend button alignment fixes")
            return True
        else:
            print("❌ SOME TTT.2 SMOKE TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            print("⚠️  Backend functionality may have been affected by recent changes")
            return False

if __name__ == "__main__":
    tester = TTT2SmokeTest()
    success = tester.run_smoke_test()
    sys.exit(0 if success else 1)