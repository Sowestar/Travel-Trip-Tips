#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Travel Trip & Tips (TTT) Application
Testing all main endpoints after frontend design and translation improvements
"""

import requests
import sys
import json
from datetime import datetime
import time
import os

class ComprehensiveBackendTester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"comprehensive_test_user_{datetime.now().strftime('%H%M%S')}"
        self.premium_user_session = f"premium_test_user_{datetime.now().strftime('%H%M%S')}"
        self.failed_tests = []
        self.critical_failures = []

    def log_result(self, test_name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {test_name}")
            if details:
                print(f"   {details}")
        else:
            self.failed_tests.append(test_name)
            print(f"❌ {test_name}")
            if details:
                print(f"   {details}")

    def run_api_test(self, name, method, endpoint, expected_status, data=None, params=None, timeout=30):
        """Run a single API test with comprehensive error handling"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=timeout)

            success = response.status_code == expected_status
            
            if success:
                print(f"   Status: {response.status_code} ✅")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"   Status: {response.status_code} ❌ (Expected: {expected_status})")
                try:
                    error_data = response.json()
                    print(f"   Error: {json.dumps(error_data, indent=2)}")
                    return False, error_data
                except:
                    print(f"   Error: {response.text}")
                    return False, {}

        except requests.exceptions.Timeout:
            print(f"   ❌ Timeout after {timeout}s")
            self.critical_failures.append(f"{name} - Timeout")
            return False, {}
        except requests.exceptions.ConnectionError:
            print(f"   ❌ Connection Error")
            self.critical_failures.append(f"{name} - Connection Error")
            return False, {}
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            self.critical_failures.append(f"{name} - {str(e)}")
            return False, {}

    def test_1_api_functionality_check(self):
        """Test 1: API Functionality Check - All main endpoints"""
        print(f"\n{'='*80}")
        print(f"TEST 1: API FUNCTIONALITY CHECK")
        print(f"Testing all main endpoints: credits, premium, activities, cultural tips, weather, cost of living")
        print(f"{'='*80}")
        
        test_results = []
        
        # 1.1 Credits System
        print(f"\n📊 1.1 Testing Credits System")
        success, response = self.run_api_test(
            "Credits Balance Endpoint",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success:
            ttt_balance = response.get('ttt_balance', 0)
            currency = response.get('currency', '')
            can_search = response.get('can_search', False)
            
            if ttt_balance == 10 and currency == "TTT" and can_search:
                self.log_result("Credits Balance - New User (10 TTT)", True, f"Balance: {ttt_balance} {currency}, Can search: {can_search}")
                test_results.append(True)
            else:
                self.log_result("Credits Balance - New User (10 TTT)", False, f"Expected: 10 TTT, Got: {ttt_balance} {currency}")
                test_results.append(False)
        else:
            self.log_result("Credits Balance - New User (10 TTT)", False, "API call failed")
            test_results.append(False)
        
        # 1.2 Premium System
        print(f"\n👑 1.2 Testing Premium System")
        success, response = self.run_api_test(
            "Premium Categories Endpoint",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            categories = response['categories']
            category_count = len(categories)
            self.log_result("Premium Categories", True, f"Retrieved {category_count} premium categories")
            test_results.append(True)
        else:
            self.log_result("Premium Categories", False, "Failed to retrieve categories")
            test_results.append(False)
        
        # 1.3 Activities Generation
        print(f"\n🎯 1.3 Testing Activities Generation")
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.test_user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.run_api_test(
            "Activities Generation",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=60  # Longer timeout for AI generation
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            activity_count = len(activities)
            if activity_count > 0:
                self.log_result("Activities Generation", True, f"Generated {activity_count} activities")
                test_results.append(True)
            else:
                self.log_result("Activities Generation", False, "No activities generated")
                test_results.append(False)
        else:
            self.log_result("Activities Generation", False, "Failed to generate activities")
            test_results.append(False)
        
        # 1.4 Cultural Tips
        print(f"\n🌍 1.4 Testing Cultural Tips")
        success, response = self.run_api_test(
            "Cultural Tips - Paris",
            "GET",
            "cultural-tips/Paris, France",
            200
        )
        
        if success and 'cultural_info' in response:
            cultural_info = response['cultural_info']
            required_fields = ['currency', 'language', 'tipping', 'cultural_norms', 'safety_tips']
            missing_fields = [field for field in required_fields if field not in cultural_info]
            
            if not missing_fields:
                self.log_result("Cultural Tips", True, f"All required fields present: {required_fields}")
                test_results.append(True)
            else:
                self.log_result("Cultural Tips", False, f"Missing fields: {missing_fields}")
                test_results.append(False)
        else:
            self.log_result("Cultural Tips", False, "Failed to retrieve cultural tips")
            test_results.append(False)
        
        # 1.5 Weather Information
        print(f"\n🌤️ 1.5 Testing Weather Information")
        success, response = self.run_api_test(
            "Weather Info - Paris",
            "GET",
            "weather/Paris, France",
            200
        )
        
        if success and 'weather' in response:
            weather = response['weather']
            required_fields = ['current', 'forecast', 'climate_info']
            missing_fields = [field for field in required_fields if field not in weather]
            
            if not missing_fields:
                current_temp = weather['current'].get('temperature', 'N/A')
                forecast_days = len(weather.get('forecast', []))
                self.log_result("Weather Information", True, f"Current: {current_temp}°C, Forecast: {forecast_days} days")
                test_results.append(True)
            else:
                self.log_result("Weather Information", False, f"Missing fields: {missing_fields}")
                test_results.append(False)
        else:
            self.log_result("Weather Information", False, "Failed to retrieve weather info")
            test_results.append(False)
        
        # 1.6 Cost of Living
        print(f"\n💰 1.6 Testing Cost of Living")
        success, response = self.run_api_test(
            "Cost of Living - Paris",
            "GET",
            "cost-of-living/Paris, France",
            200
        )
        
        if success and 'cost_data' in response:
            cost_data = response['cost_data']
            required_fields = ['cost_index', 'rent_index', 'restaurant_price_index']
            missing_fields = [field for field in required_fields if field not in cost_data]
            
            if not missing_fields:
                cost_index = cost_data.get('cost_index', 'N/A')
                self.log_result("Cost of Living", True, f"Cost index: {cost_index}")
                test_results.append(True)
            else:
                self.log_result("Cost of Living", False, f"Missing fields: {missing_fields}")
                test_results.append(False)
        else:
            self.log_result("Cost of Living", False, "Failed to retrieve cost of living data")
            test_results.append(False)
        
        # Summary for Test 1
        passed_count = sum(test_results)
        total_count = len(test_results)
        print(f"\n📊 TEST 1 SUMMARY: {passed_count}/{total_count} endpoints working")
        
        return passed_count == total_count

    def test_2_translation_support(self):
        """Test 2: Translation Support - Verify backend handles language parameters"""
        print(f"\n{'='*80}")
        print(f"TEST 2: TRANSLATION SUPPORT")
        print(f"Testing backend language parameter support (fr, en, es, de)")
        print(f"{'='*80}")
        
        test_results = []
        languages = ["fr", "en", "es", "de"]
        test_city = "Paris, France"
        
        for lang in languages:
            print(f"\n🌐 2.{languages.index(lang)+1} Testing Language: {lang.upper()}")
            
            # Test Weather with language parameter
            success, response = self.run_api_test(
                f"Weather with Language {lang.upper()}",
                "GET",
                f"weather/{test_city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                forecast = weather.get('forecast', [])
                if forecast and len(forecast) > 0:
                    day_name = forecast[0].get('day', '')
                    condition = forecast[0].get('condition', '')
                    self.log_result(f"Weather Translation ({lang})", True, f"Day: {day_name}, Condition: {condition}")
                    test_results.append(True)
                else:
                    self.log_result(f"Weather Translation ({lang})", False, "No forecast data")
                    test_results.append(False)
            else:
                self.log_result(f"Weather Translation ({lang})", False, "API call failed")
                test_results.append(False)
            
            # Test Cultural Tips with language parameter
            success, response = self.run_api_test(
                f"Cultural Tips with Language {lang.upper()}",
                "GET",
                f"cultural-tips/{test_city}",
                200,
                params={"lang": lang}
            )
            
            if success and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                currency = cultural_info.get('currency', '')
                language_field = cultural_info.get('language', '')
                self.log_result(f"Cultural Tips Translation ({lang})", True, f"Currency: {currency}, Language: {language_field}")
                test_results.append(True)
            else:
                self.log_result(f"Cultural Tips Translation ({lang})", False, "API call failed")
                test_results.append(False)
        
        # Summary for Test 2
        passed_count = sum(test_results)
        total_count = len(test_results)
        print(f"\n📊 TEST 2 SUMMARY: {passed_count}/{total_count} translation tests passed")
        
        return passed_count == total_count

    def test_3_premium_features(self):
        """Test 3: Premium Features - Check premium subscription and advanced search"""
        print(f"\n{'='*80}")
        print(f"TEST 3: PREMIUM FEATURES")
        print(f"Testing premium subscription and advanced search functionality")
        print(f"{'='*80}")
        
        test_results = []
        
        # 3.1 Premium Subscription Creation
        print(f"\n👑 3.1 Testing Premium Subscription")
        success, response = self.run_api_test(
            "Premium Subscription - Monthly",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": self.premium_user_session, "subscription_type": "monthly"}
        )
        
        if success:
            subscription_type = response.get('subscription_type', '')
            end_date = response.get('end_date', '')
            self.log_result("Premium Subscription Creation", True, f"Type: {subscription_type}, End: {end_date}")
            test_results.append(True)
        else:
            self.log_result("Premium Subscription Creation", False, "Failed to create subscription")
            test_results.append(False)
        
        # 3.2 Premium Status Check
        print(f"\n📋 3.2 Testing Premium Status")
        success, response = self.run_api_test(
            "Premium Status Check",
            "GET",
            f"premium/status/{self.premium_user_session}",
            200
        )
        
        if success:
            is_premium = response.get('is_premium', False)
            subscription_type = response.get('subscription_type', '')
            if is_premium:
                self.log_result("Premium Status Check", True, f"Premium: {is_premium}, Type: {subscription_type}")
                test_results.append(True)
            else:
                self.log_result("Premium Status Check", False, f"User not premium after subscription")
                test_results.append(False)
        else:
            self.log_result("Premium Status Check", False, "API call failed")
            test_results.append(False)
        
        # 3.3 Premium Categories (Advanced Search)
        print(f"\n🔍 3.3 Testing Premium Advanced Search")
        success, response = self.run_api_test(
            "Premium Categories for Advanced Search",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            categories = response['categories']
            # Check for specific premium categories
            expected_categories = ['culture_heritage', 'gastronomy_drinks', 'nature_outdoors']
            found_categories = [cat for cat in expected_categories if cat in categories]
            
            if len(found_categories) == len(expected_categories):
                self.log_result("Premium Advanced Search Categories", True, f"Found: {found_categories}")
                test_results.append(True)
            else:
                missing = [cat for cat in expected_categories if cat not in categories]
                self.log_result("Premium Advanced Search Categories", False, f"Missing: {missing}")
                test_results.append(False)
        else:
            self.log_result("Premium Advanced Search Categories", False, "Failed to retrieve categories")
            test_results.append(False)
        
        # 3.4 Off-the-beaten-path Info
        print(f"\n🗺️ 3.4 Testing Off-the-beaten-path Feature")
        success, response = self.run_api_test(
            "Off-the-beaten-path Info",
            "GET",
            "premium/off-beaten-path-info",
            200
        )
        
        if success and 'algorithm_info' in response:
            algorithm_info = response['algorithm_info']
            scoring_criteria = algorithm_info.get('scoring_criteria', {})
            if 'popularity' in scoring_criteria and 'location' in scoring_criteria:
                self.log_result("Off-the-beaten-path Feature", True, "Algorithm info available")
                test_results.append(True)
            else:
                self.log_result("Off-the-beaten-path Feature", False, "Incomplete algorithm info")
                test_results.append(False)
        else:
            self.log_result("Off-the-beaten-path Feature", False, "API call failed")
            test_results.append(False)
        
        # Summary for Test 3
        passed_count = sum(test_results)
        total_count = len(test_results)
        print(f"\n📊 TEST 3 SUMMARY: {passed_count}/{total_count} premium features working")
        
        return passed_count == total_count

    def test_4_database_operations(self):
        """Test 4: Database Operations - User profiles, preferences, and search history"""
        print(f"\n{'='*80}")
        print(f"TEST 4: DATABASE OPERATIONS")
        print(f"Testing user profiles, travel preferences, and search history")
        print(f"{'='*80}")
        
        test_results = []
        
        # 4.1 Generate Activities (creates search history)
        print(f"\n📝 4.1 Testing Search History Creation")
        test_profile = {
            "travelers_count": 3,
            "has_children": True,
            "interests": ["culture", "famille"],
            "language": "fr",
            "transport_mode": "driving",
            "user_session": self.test_user_session
        }
        
        request_data = {
            "destination": "Lyon, France",
            "profile": test_profile
        }
        
        success, response = self.run_api_test(
            "Generate Activities (Create Search History)",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=60
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            if len(activities) > 0:
                self.log_result("Search History Creation", True, f"Generated {len(activities)} activities")
                test_results.append(True)
                
                # Store first activity for favorites test
                self.test_activity = activities[0]
            else:
                self.log_result("Search History Creation", False, "No activities generated")
                test_results.append(False)
                self.test_activity = None
        else:
            self.log_result("Search History Creation", False, "Failed to generate activities")
            test_results.append(False)
            self.test_activity = None
        
        # 4.2 Add to Favorites
        if self.test_activity:
            print(f"\n⭐ 4.2 Testing Favorites System")
            activity_id = self.test_activity.get('id')
            
            success, response = self.run_api_test(
                "Add to Favorites",
                "POST",
                f"favorites/{activity_id}",
                200,
                params={"user_session": self.test_user_session}
            )
            
            if success:
                self.log_result("Add to Favorites", True, f"Added activity {activity_id}")
                test_results.append(True)
            else:
                self.log_result("Add to Favorites", False, "Failed to add favorite")
                test_results.append(False)
            
            # 4.3 Get Favorites
            success, response = self.run_api_test(
                "Get User Favorites",
                "GET",
                f"favorites/{self.test_user_session}",
                200
            )
            
            if success and 'favorites' in response:
                favorites = response['favorites']
                if len(favorites) > 0:
                    self.log_result("Get User Favorites", True, f"Retrieved {len(favorites)} favorites")
                    test_results.append(True)
                else:
                    self.log_result("Get User Favorites", False, "No favorites found")
                    test_results.append(False)
            else:
                self.log_result("Get User Favorites", False, "Failed to retrieve favorites")
                test_results.append(False)
        else:
            # Skip favorites tests if no activity available
            self.log_result("Add to Favorites", False, "Skipped - no test activity")
            self.log_result("Get User Favorites", False, "Skipped - no test activity")
            test_results.extend([False, False])
        
        # 4.4 Search History
        print(f"\n📚 4.4 Testing Search History Retrieval")
        success, response = self.run_api_test(
            "Get Search History",
            "GET",
            f"search-history/{self.test_user_session}",
            200
        )
        
        if success and 'search_history' in response:
            history = response['search_history']
            if len(history) > 0:
                latest_search = history[0]
                destination = latest_search.get('destination', '')
                interests = latest_search.get('interests', [])
                self.log_result("Search History Retrieval", True, f"Found searches, latest: {destination}")
                test_results.append(True)
            else:
                self.log_result("Search History Retrieval", False, "No search history found")
                test_results.append(False)
        else:
            self.log_result("Search History Retrieval", False, "Failed to retrieve search history")
            test_results.append(False)
        
        # 4.5 User Preferences Analysis
        print(f"\n🎯 4.5 Testing User Preferences")
        success, response = self.run_api_test(
            "Get User Preferences",
            "GET",
            f"user-preferences/{self.test_user_session}",
            200
        )
        
        if success:
            # Even if no preferences exist yet, API should respond successfully
            self.log_result("User Preferences", True, "Preferences endpoint accessible")
            test_results.append(True)
        else:
            self.log_result("User Preferences", False, "Failed to access preferences")
            test_results.append(False)
        
        # Summary for Test 4
        passed_count = sum(test_results)
        total_count = len(test_results)
        print(f"\n📊 TEST 4 SUMMARY: {passed_count}/{total_count} database operations working")
        
        return passed_count == total_count

    def test_5_critical_integrations(self):
        """Test 5: Critical Third-party Integrations"""
        print(f"\n{'='*80}")
        print(f"TEST 5: CRITICAL INTEGRATIONS")
        print(f"Testing key third-party integrations and services")
        print(f"{'='*80}")
        
        test_results = []
        
        # 5.1 Unsplash Image Service
        print(f"\n📸 5.1 Testing Unsplash Integration")
        # Test through activity generation which uses Unsplash
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"unsplash_test_{int(time.time())}"
        }
        
        request_data = {
            "destination": "Rome, Italy",
            "profile": test_profile
        }
        
        success, response = self.run_api_test(
            "Unsplash Integration (via Activities)",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=60
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            if activities and len(activities) > 0:
                # Check if activities have image URLs
                has_images = all('image_url' in activity for activity in activities)
                unsplash_images = sum(1 for activity in activities if 'unsplash.com' in activity.get('image_url', ''))
                
                if has_images and unsplash_images > 0:
                    self.log_result("Unsplash Integration", True, f"{unsplash_images}/{len(activities)} activities have Unsplash images")
                    test_results.append(True)
                else:
                    self.log_result("Unsplash Integration", False, f"Only {unsplash_images} Unsplash images found")
                    test_results.append(False)
            else:
                self.log_result("Unsplash Integration", False, "No activities generated")
                test_results.append(False)
        else:
            self.log_result("Unsplash Integration", False, "Failed to test via activities")
            test_results.append(False)
        
        # 5.2 Google Places API
        print(f"\n🗺️ 5.2 Testing Google Places Integration")
        success, response = self.run_api_test(
            "Google Places Autocomplete",
            "GET",
            "places/autocomplete",
            200,
            params={"query": "Paris", "types": "cities"}
        )
        
        if success and 'predictions' in response:
            predictions = response['predictions']
            if len(predictions) > 0:
                first_prediction = predictions[0]
                if 'place_id' in first_prediction and 'description' in first_prediction:
                    self.log_result("Google Places Integration", True, f"Found {len(predictions)} predictions")
                    test_results.append(True)
                else:
                    self.log_result("Google Places Integration", False, "Invalid prediction structure")
                    test_results.append(False)
            else:
                self.log_result("Google Places Integration", False, "No predictions returned")
                test_results.append(False)
        else:
            self.log_result("Google Places Integration", False, "API call failed")
            test_results.append(False)
        
        # 5.3 Emergent LLM Integration
        print(f"\n🤖 5.3 Testing Emergent LLM Integration")
        success, response = self.run_api_test(
            "AI Recommendations (Emergent LLM)",
            "GET",
            f"ai-recommendations/{self.test_user_session}",
            200,
            params={"destination": "Barcelona, Spain"}
        )
        
        if success and 'ai_recommendations' in response:
            recommendations = response['ai_recommendations']
            if len(recommendations) > 0:
                first_rec = recommendations[0]
                if 'title' in first_rec and 'description' in first_rec:
                    self.log_result("Emergent LLM Integration", True, f"Generated {len(recommendations)} AI recommendations")
                    test_results.append(True)
                else:
                    self.log_result("Emergent LLM Integration", False, "Invalid recommendation structure")
                    test_results.append(False)
            else:
                self.log_result("Emergent LLM Integration", False, "No recommendations generated")
                test_results.append(False)
        else:
            self.log_result("Emergent LLM Integration", False, "API call failed")
            test_results.append(False)
        
        # 5.4 AdSense Configuration
        print(f"\n💰 5.4 Testing AdSense Configuration")
        success, response = self.run_api_test(
            "AdSense Configuration",
            "GET",
            "adsense-config",
            200
        )
        
        if success and 'config' in response:
            config = response['config']
            app_id = config.get('app_id', '')
            ad_unit_id = config.get('ad_unit_id', '')
            
            if app_id.startswith('ca-app-pub-') and ad_unit_id.startswith('ca-app-pub-'):
                self.log_result("AdSense Configuration", True, "Valid AdSense IDs configured")
                test_results.append(True)
            else:
                self.log_result("AdSense Configuration", False, "Invalid AdSense ID format")
                test_results.append(False)
        else:
            self.log_result("AdSense Configuration", False, "API call failed")
            test_results.append(False)
        
        # Summary for Test 5
        passed_count = sum(test_results)
        total_count = len(test_results)
        print(f"\n📊 TEST 5 SUMMARY: {passed_count}/{total_count} integrations working")
        
        return passed_count == total_count

    def run_comprehensive_tests(self):
        """Run all comprehensive backend tests"""
        print(f"🚀 STARTING COMPREHENSIVE BACKEND TESTING")
        print(f"Testing all backend services after frontend design and translation improvements")
        print(f"{'='*80}")
        
        start_time = time.time()
        
        # Run all test suites
        test_suites = [
            ("API Functionality Check", self.test_1_api_functionality_check),
            ("Translation Support", self.test_2_translation_support),
            ("Premium Features", self.test_3_premium_features),
            ("Database Operations", self.test_4_database_operations),
            ("Critical Integrations", self.test_5_critical_integrations)
        ]
        
        suite_results = []
        
        for suite_name, test_func in test_suites:
            print(f"\n🔄 Running {suite_name}...")
            try:
                result = test_func()
                suite_results.append(result)
                if result:
                    print(f"✅ {suite_name} - PASSED")
                else:
                    print(f"❌ {suite_name} - FAILED")
            except Exception as e:
                print(f"❌ {suite_name} - ERROR: {str(e)}")
                suite_results.append(False)
                self.critical_failures.append(f"{suite_name} - {str(e)}")
        
        # Final Results
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"\n{'='*80}")
        print(f"📊 COMPREHENSIVE BACKEND TEST RESULTS")
        print(f"{'='*80}")
        print(f"Total Test Duration: {duration:.2f} seconds")
        print(f"Individual API Tests: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {sum(suite_results)}/{len(suite_results)}")
        
        success_rate = (sum(suite_results) / len(suite_results)) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ FAILED TESTS ({len(self.failed_tests)}):")
            for failed_test in self.failed_tests:
                print(f"   • {failed_test}")
        
        if self.critical_failures:
            print(f"\n🚨 CRITICAL FAILURES ({len(self.critical_failures)}):")
            for critical_failure in self.critical_failures:
                print(f"   • {critical_failure}")
        
        if sum(suite_results) == len(suite_results):
            print(f"\n🎉 ALL BACKEND SERVICES WORKING CORRECTLY!")
            print(f"✅ API functionality verified")
            print(f"✅ Translation support confirmed")
            print(f"✅ Premium features operational")
            print(f"✅ Database operations functional")
            print(f"✅ Critical integrations working")
            return True
        else:
            failed_suites = len(suite_results) - sum(suite_results)
            print(f"\n❌ {failed_suites} TEST SUITE(S) FAILED")
            print(f"❌ Backend services need attention")
            return False

def main():
    """Main function to run comprehensive backend tests"""
    print("Starting Comprehensive Backend Testing...")
    
    # Get backend URL from environment or use default
    backend_url = os.environ.get('REACT_APP_BACKEND_URL', 'https://travel-geo-monetize.preview.emergentagent.com')
    
    tester = ComprehensiveBackendTester(backend_url)
    success = tester.run_comprehensive_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()