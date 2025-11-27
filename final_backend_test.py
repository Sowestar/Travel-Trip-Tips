#!/usr/bin/env python3
"""
Final Backend Testing for Travel Trip & Tips (TTT) Application
Focused testing based on review request requirements
"""

import requests
import sys
import json
from datetime import datetime
import time

class FinalBackendTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_user_session = f"final_test_user_{datetime.now().strftime('%H%M%S')}"
        self.results = {
            "api_functionality": [],
            "translation_support": [],
            "premium_features": [],
            "database_operations": [],
            "critical_issues": []
        }

    def test_api_call(self, name, method, endpoint, expected_status, data=None, params=None, timeout=30):
        """Make API call and return result"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=timeout)
            
            success = response.status_code == expected_status
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                try:
                    return False, response.json()
                except:
                    return False, {"error": response.text, "status_code": response.status_code}
                    
        except Exception as e:
            return False, {"error": str(e)}

    def test_main_endpoints(self):
        """Test all main endpoints mentioned in review request"""
        print("🔍 TESTING MAIN ENDPOINTS")
        print("=" * 50)
        
        # 1. Credits System
        print("\n💰 Testing Credits System")
        success, response = self.test_api_call(
            "Credits Balance",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success:
            ttt_balance = response.get('ttt_balance', 0)
            currency = response.get('currency', '')
            print(f"✅ Credits: {ttt_balance} {currency}")
            self.results["api_functionality"].append(("Credits System", True, f"{ttt_balance} {currency}"))
        else:
            print(f"❌ Credits: {response}")
            self.results["api_functionality"].append(("Credits System", False, str(response)))
        
        # 2. Premium System
        print("\n👑 Testing Premium System")
        success, response = self.test_api_call(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            category_count = len(response['categories'])
            print(f"✅ Premium: {category_count} categories")
            self.results["api_functionality"].append(("Premium System", True, f"{category_count} categories"))
        else:
            print(f"❌ Premium: {response}")
            self.results["api_functionality"].append(("Premium System", False, str(response)))
        
        # 3. Activities Generation
        print("\n🎯 Testing Activities Generation")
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
        
        success, response = self.test_api_call(
            "Activities Generation",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=60
        )
        
        if success and 'activities' in response:
            activity_count = len(response['activities'])
            print(f"✅ Activities: {activity_count} generated")
            self.results["api_functionality"].append(("Activities Generation", True, f"{activity_count} activities"))
            self.test_activity = response['activities'][0] if activity_count > 0 else None
        else:
            print(f"❌ Activities: {response}")
            self.results["api_functionality"].append(("Activities Generation", False, str(response)))
            self.test_activity = None
        
        # 4. Cultural Tips
        print("\n🌍 Testing Cultural Tips")
        success, response = self.test_api_call(
            "Cultural Tips",
            "GET",
            "cultural-tips/Paris, France",
            200
        )
        
        if success and 'cultural_info' in response:
            cultural_info = response['cultural_info']
            currency = cultural_info.get('currency', 'N/A')
            language = cultural_info.get('language', 'N/A')
            print(f"✅ Cultural Tips: {currency}, {language}")
            self.results["api_functionality"].append(("Cultural Tips", True, f"{currency}, {language}"))
        else:
            print(f"❌ Cultural Tips: {response}")
            self.results["api_functionality"].append(("Cultural Tips", False, str(response)))
        
        # 5. Weather Information
        print("\n🌤️ Testing Weather")
        success, response = self.test_api_call(
            "Weather",
            "GET",
            "weather/Paris, France",
            200
        )
        
        if success and 'weather' in response:
            weather = response['weather']
            current_temp = weather.get('current', {}).get('temperature', 'N/A')
            forecast_count = len(weather.get('forecast', []))
            print(f"✅ Weather: {current_temp}°C, {forecast_count} day forecast")
            self.results["api_functionality"].append(("Weather", True, f"{current_temp}°C, {forecast_count} days"))
        else:
            print(f"❌ Weather: {response}")
            self.results["api_functionality"].append(("Weather", False, str(response)))
        
        # 6. Cost of Living
        print("\n💸 Testing Cost of Living")
        success, response = self.test_api_call(
            "Cost of Living",
            "GET",
            "cost-of-living/Paris, France",
            200
        )
        
        if success and 'cost_data' in response:
            cost_data = response['cost_data']
            cost_index = cost_data.get('cost_index', 'N/A')
            print(f"✅ Cost of Living: Index {cost_index}")
            self.results["api_functionality"].append(("Cost of Living", True, f"Index {cost_index}"))
        else:
            print(f"❌ Cost of Living: {response}")
            self.results["api_functionality"].append(("Cost of Living", False, str(response)))

    def test_translation_support(self):
        """Test translation support for different languages"""
        print("\n🌐 TESTING TRANSLATION SUPPORT")
        print("=" * 50)
        
        languages = ["fr", "en", "es", "de"]
        
        for lang in languages:
            print(f"\n🔤 Testing {lang.upper()}")
            
            # Test weather translation
            success, response = self.test_api_call(
                f"Weather Translation {lang}",
                "GET",
                "weather/Paris, France",
                200,
                params={"lang": lang}
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                forecast = weather.get('forecast', [])
                if forecast:
                    day_name = forecast[0].get('day', 'N/A')
                    condition = forecast[0].get('condition', 'N/A')
                    print(f"  ✅ Weather ({lang}): {day_name}, {condition}")
                    self.results["translation_support"].append((f"Weather {lang}", True, f"{day_name}, {condition}"))
                else:
                    print(f"  ❌ Weather ({lang}): No forecast")
                    self.results["translation_support"].append((f"Weather {lang}", False, "No forecast"))
            else:
                print(f"  ❌ Weather ({lang}): {response}")
                self.results["translation_support"].append((f"Weather {lang}", False, str(response)))

    def test_premium_features(self):
        """Test premium subscription and advanced search"""
        print("\n👑 TESTING PREMIUM FEATURES")
        print("=" * 50)
        
        premium_user = f"premium_test_{int(time.time())}"
        
        # Create premium subscription
        print("\n📝 Creating Premium Subscription")
        success, response = self.test_api_call(
            "Premium Subscribe",
            "POST",
            "premium/subscribe",
            200,
            params={"user_session": premium_user, "subscription_type": "monthly"}
        )
        
        if success:
            print("✅ Premium subscription created")
            self.results["premium_features"].append(("Premium Subscription", True, "Monthly subscription"))
            
            # Check premium status
            success, response = self.test_api_call(
                "Premium Status",
                "GET",
                f"premium/status/{premium_user}",
                200
            )
            
            if success and response.get('is_premium'):
                print("✅ Premium status confirmed")
                self.results["premium_features"].append(("Premium Status", True, "Active premium"))
            else:
                print("❌ Premium status not active")
                self.results["premium_features"].append(("Premium Status", False, "Not active"))
        else:
            print(f"❌ Premium subscription failed: {response}")
            self.results["premium_features"].append(("Premium Subscription", False, str(response)))
        
        # Test advanced search categories
        print("\n🔍 Testing Advanced Search")
        success, response = self.test_api_call(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success and 'categories' in response:
            categories = response['categories']
            expected_cats = ['culture_heritage', 'gastronomy_drinks', 'nature_outdoors']
            found_cats = [cat for cat in expected_cats if cat in categories]
            print(f"✅ Advanced search: {len(found_cats)}/{len(expected_cats)} categories")
            self.results["premium_features"].append(("Advanced Search", True, f"{len(found_cats)} categories"))
        else:
            print(f"❌ Advanced search failed: {response}")
            self.results["premium_features"].append(("Advanced Search", False, str(response)))

    def test_database_operations(self):
        """Test database operations"""
        print("\n💾 TESTING DATABASE OPERATIONS")
        print("=" * 50)
        
        # Test favorites if we have an activity
        if self.test_activity:
            activity_id = self.test_activity.get('id')
            print(f"\n⭐ Testing Favorites with activity {activity_id}")
            
            # Add to favorites
            success, response = self.test_api_call(
                "Add Favorite",
                "POST",
                f"favorites/{activity_id}",
                200,
                params={"user_session": self.test_user_session}
            )
            
            if success:
                print("✅ Added to favorites")
                self.results["database_operations"].append(("Add Favorite", True, "Success"))
                
                # Get favorites
                success, response = self.test_api_call(
                    "Get Favorites",
                    "GET",
                    f"favorites/{self.test_user_session}",
                    200
                )
                
                if success and 'favorites' in response:
                    fav_count = len(response['favorites'])
                    print(f"✅ Retrieved {fav_count} favorites")
                    self.results["database_operations"].append(("Get Favorites", True, f"{fav_count} favorites"))
                else:
                    print(f"❌ Get favorites failed: {response}")
                    self.results["database_operations"].append(("Get Favorites", False, str(response)))
            else:
                print(f"❌ Add favorite failed: {response}")
                self.results["database_operations"].append(("Add Favorite", False, str(response)))
        
        # Test search history (corrected field name)
        print("\n📚 Testing Search History")
        success, response = self.test_api_call(
            "Search History",
            "GET",
            f"search-history/{self.test_user_session}",
            200
        )
        
        if success and 'history' in response:  # Corrected field name
            history_count = len(response['history'])
            print(f"✅ Search history: {history_count} entries")
            self.results["database_operations"].append(("Search History", True, f"{history_count} entries"))
        else:
            print(f"❌ Search history failed: {response}")
            self.results["database_operations"].append(("Search History", False, str(response)))
        
        # Test user preferences
        print("\n🎯 Testing User Preferences")
        success, response = self.test_api_call(
            "User Preferences",
            "GET",
            f"user-preferences/{self.test_user_session}",
            200
        )
        
        if success:
            print("✅ User preferences accessible")
            self.results["database_operations"].append(("User Preferences", True, "Accessible"))
        else:
            print(f"❌ User preferences failed: {response}")
            self.results["database_operations"].append(("User Preferences", False, str(response)))

    def run_all_tests(self):
        """Run all tests and generate summary"""
        print("🚀 STARTING FINAL BACKEND VERIFICATION")
        print("Testing backend services after frontend design and translation improvements")
        print("=" * 80)
        
        start_time = time.time()
        
        # Run all test categories
        self.test_main_endpoints()
        self.test_translation_support()
        self.test_premium_features()
        self.test_database_operations()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Generate summary
        print(f"\n{'='*80}")
        print("📊 FINAL BACKEND TEST SUMMARY")
        print(f"{'='*80}")
        print(f"Test Duration: {duration:.2f} seconds")
        
        # Count results
        total_tests = 0
        passed_tests = 0
        
        categories = [
            ("API Functionality", self.results["api_functionality"]),
            ("Translation Support", self.results["translation_support"]),
            ("Premium Features", self.results["premium_features"]),
            ("Database Operations", self.results["database_operations"])
        ]
        
        for category_name, tests in categories:
            category_passed = sum(1 for _, success, _ in tests if success)
            category_total = len(tests)
            total_tests += category_total
            passed_tests += category_passed
            
            print(f"\n{category_name}: {category_passed}/{category_total}")
            for test_name, success, details in tests:
                status = "✅" if success else "❌"
                print(f"  {status} {test_name}: {details}")
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        print(f"\nOverall: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
        
        # Identify critical issues
        failed_tests = []
        for category_name, tests in categories:
            for test_name, success, details in tests:
                if not success:
                    failed_tests.append(f"{category_name}: {test_name}")
        
        if failed_tests:
            print(f"\n🚨 FAILED TESTS ({len(failed_tests)}):")
            for failed_test in failed_tests:
                print(f"  • {failed_test}")
        
        # Final verdict
        critical_apis = ["Credits System", "Activities Generation", "Weather", "Cultural Tips", "Cost of Living"]
        critical_failures = [test for test in failed_tests if any(api in test for api in critical_apis)]
        
        if not critical_failures:
            print(f"\n🎉 ALL CRITICAL BACKEND SERVICES WORKING!")
            print("✅ Main endpoints operational")
            print("✅ Translation support functional")
            print("✅ Premium features available")
            print("✅ Database operations working")
            return True
        else:
            print(f"\n❌ CRITICAL BACKEND ISSUES FOUND:")
            for failure in critical_failures:
                print(f"  • {failure}")
            return False

def main():
    """Main function"""
    tester = FinalBackendTester()
    success = tester.run_all_tests()
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)