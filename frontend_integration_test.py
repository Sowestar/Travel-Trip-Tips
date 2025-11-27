import requests
import sys
import json
from datetime import datetime
import time

class FrontendIntegrationTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"frontend_test_user_{datetime.now().strftime('%H%M%S')}"
        self.failed_tests = []
        self.critical_issues = []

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
                    self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                except:
                    print(f"   Error: {response.text}")
                    self.failed_tests.append(f"{name}: Expected {expected_status}, got {response.status_code}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append(f"{name}: {str(e)}")
            return False, {}

    def test_translation_keys_backend_support(self):
        """Test backend support for specific translation keys mentioned in review request"""
        print(f"\n🌐 Testing Translation Keys Backend Support")
        print("=" * 60)
        
        # Test specific translation keys mentioned: "tell_about_you", "personalize_experience", "buy_credits", "discover_activities", "one_search_one_ttt"
        translation_key_tests = [
            {
                "name": "TTT Credits Balance (buy_credits support)",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "check_fields": ["ttt_balance", "currency", "can_search"],
                "translation_context": "buy_credits - TTT purchase functionality"
            },
            {
                "name": "Premium Categories (personalize_experience support)",
                "endpoint": "premium/categories",
                "check_fields": ["categories", "success"],
                "translation_context": "personalize_experience - Premium filtering"
            },
            {
                "name": "Activity Generation (discover_activities support)",
                "endpoint": "generate-activities",
                "method": "POST",
                "data": {
                    "destination": "Paris, France",
                    "profile": {
                        "travelers_count": 2,
                        "has_children": False,
                        "interests": ["culture"],
                        "language": "fr",
                        "transport_mode": "walking",
                        "user_session": self.test_user_session
                    }
                },
                "check_fields": ["activities"],
                "translation_context": "discover_activities - Activity discovery"
            },
            {
                "name": "TTT Consumption (one_search_one_ttt support)",
                "endpoint": "credits/consume",
                "method": "POST",
                "data": {
                    "user_session": self.test_user_session,
                    "ttt_amount": 1,
                    "activity_type": "search",
                    "description": "Test TTT consumption"
                },
                "check_fields": ["ttt_consumed", "remaining_ttt"],
                "translation_context": "one_search_one_ttt - TTT consumption messaging"
            }
        ]
        
        passed_translation_keys = 0
        total_translation_keys = len(translation_key_tests)
        
        for key_test in translation_key_tests:
            method = key_test.get("method", "GET")
            success, response = self.run_test(
                key_test["name"],
                method,
                key_test["endpoint"],
                200,
                data=key_test.get("data")
            )
            
            if success:
                missing_fields = [field for field in key_test["check_fields"] if field not in response]
                if missing_fields:
                    print(f"   ❌ Missing fields for {key_test['translation_context']}: {missing_fields}")
                    self.critical_issues.append(f"Translation key support missing: {key_test['translation_context']} - {missing_fields}")
                else:
                    print(f"   ✅ Backend supports {key_test['translation_context']}")
                    passed_translation_keys += 1
            else:
                self.critical_issues.append(f"Translation key backend failed: {key_test['translation_context']}")
        
        print(f"\n📊 Translation Keys Backend Support: {passed_translation_keys}/{total_translation_keys} passed")
        return passed_translation_keys == total_translation_keys

    def test_navigation_improvements_backend(self):
        """Test backend support for navigation improvements (UniversalHeader removal, ModernBottomNavigation)"""
        print(f"\n🧭 Testing Navigation Improvements Backend Support")
        print("=" * 60)
        
        # Test endpoints that would be used by ModernBottomNavigation
        navigation_tests = [
            {
                "name": "User Authentication Status",
                "endpoint": "auth/me",
                "check_fields": ["authenticated"],
                "navigation_context": "Authentication state for navigation"
            },
            {
                "name": "TTT Balance for Navigation",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "check_fields": ["ttt_balance", "can_search"],
                "navigation_context": "TTT status display in navigation"
            },
            {
                "name": "Premium Status for Navigation",
                "endpoint": f"premium/status/{self.test_user_session}",
                "check_fields": ["is_premium"],
                "navigation_context": "Premium status for navigation buttons"
            },
            {
                "name": "Inspiring Destinations for Home",
                "endpoint": "inspiring-destinations",
                "params": {"count": 8},
                "check_fields": ["inspiring_destinations"],
                "navigation_context": "Home page content for navigation"
            }
        ]
        
        passed_navigation = 0
        total_navigation = len(navigation_tests)
        
        for nav_test in navigation_tests:
            success, response = self.run_test(
                nav_test["name"],
                "GET",
                nav_test["endpoint"],
                200,
                params=nav_test.get("params")
            )
            
            if success:
                missing_fields = [field for field in nav_test["check_fields"] if field not in response]
                if missing_fields:
                    print(f"   ❌ Missing navigation fields for {nav_test['navigation_context']}: {missing_fields}")
                    self.critical_issues.append(f"Navigation backend missing: {nav_test['navigation_context']} - {missing_fields}")
                else:
                    print(f"   ✅ Navigation backend supports {nav_test['navigation_context']}")
                    passed_navigation += 1
            else:
                self.critical_issues.append(f"Navigation backend failed: {nav_test['navigation_context']}")
        
        print(f"\n📊 Navigation Backend Support: {passed_navigation}/{total_navigation} passed")
        return passed_navigation == total_navigation

    def test_design_consistency_apis(self):
        """Test design consistency for bottom navigation bar with correct translations"""
        print(f"\n🎨 Testing Design Consistency APIs")
        print("=" * 50)
        
        # Test APIs that provide data for consistent design elements
        design_tests = [
            {
                "name": "TTT Balance Consistency",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "consistency_checks": {
                    "currency": "TTT",
                    "ttt_balance": "integer",
                    "can_search": "boolean"
                }
            },
            {
                "name": "Premium Categories Consistency",
                "endpoint": "premium/categories",
                "consistency_checks": {
                    "categories": "object",
                    "success": "boolean"
                }
            },
            {
                "name": "Weather Data Consistency",
                "endpoint": "weather/Paris, France",
                "params": {"lang": "fr"},
                "consistency_checks": {
                    "city": "string",
                    "weather": "object"
                }
            }
        ]
        
        passed_design = 0
        total_design = len(design_tests)
        
        for design_test in design_tests:
            success, response = self.run_test(
                design_test["name"],
                "GET",
                design_test["endpoint"],
                200,
                params=design_test.get("params")
            )
            
            if success:
                consistency_issues = []
                for field, expected_type in design_test["consistency_checks"].items():
                    if field not in response:
                        consistency_issues.append(f"Missing field: {field}")
                    elif expected_type == "integer" and not isinstance(response[field], int):
                        consistency_issues.append(f"Field {field} should be integer")
                    elif expected_type == "boolean" and not isinstance(response[field], bool):
                        consistency_issues.append(f"Field {field} should be boolean")
                    elif expected_type == "string" and not isinstance(response[field], str):
                        consistency_issues.append(f"Field {field} should be string")
                    elif expected_type == "object" and not isinstance(response[field], dict):
                        consistency_issues.append(f"Field {field} should be object")
                    elif expected_type == "TTT" and response[field] != "TTT":
                        consistency_issues.append(f"Field {field} should be 'TTT'")
                
                if consistency_issues:
                    print(f"   ❌ Design consistency issues: {consistency_issues}")
                    self.critical_issues.extend([f"Design consistency: {issue}" for issue in consistency_issues])
                else:
                    print(f"   ✅ Design consistency maintained")
                    passed_design += 1
            else:
                self.critical_issues.append(f"Design consistency test failed: {design_test['name']}")
        
        print(f"\n📊 Design Consistency: {passed_design}/{total_design} passed")
        return passed_design == total_design

    def test_multilingual_support(self):
        """Test multilingual support for translation fixes"""
        print(f"\n🌍 Testing Multilingual Support")
        print("=" * 40)
        
        # Test endpoints with different language parameters
        languages = ["fr", "en", "es", "de"]
        multilingual_endpoints = [
            {
                "name": "Weather Multilingual",
                "endpoint": "weather/Paris, France",
                "expected_fields": ["weather", "city"]
            },
            {
                "name": "Cultural Tips Multilingual",
                "endpoint": "cultural-tips/Paris, France",
                "expected_fields": ["cultural_info", "city"]
            }
        ]
        
        passed_multilingual = 0
        total_multilingual = len(multilingual_endpoints) * len(languages)
        
        for endpoint_test in multilingual_endpoints:
            for lang in languages:
                test_name = f"{endpoint_test['name']} ({lang.upper()})"
                success, response = self.run_test(
                    test_name,
                    "GET",
                    endpoint_test["endpoint"],
                    200,
                    params={"lang": lang}
                )
                
                if success:
                    missing_fields = [field for field in endpoint_test["expected_fields"] if field not in response]
                    if missing_fields:
                        print(f"   ❌ Missing fields for {lang}: {missing_fields}")
                        self.critical_issues.append(f"Multilingual support missing for {lang}: {missing_fields}")
                    else:
                        print(f"   ✅ {lang.upper()} support working")
                        passed_multilingual += 1
                else:
                    self.critical_issues.append(f"Multilingual support failed for {lang}: {endpoint_test['name']}")
        
        print(f"\n📊 Multilingual Support: {passed_multilingual}/{total_multilingual} passed")
        return passed_multilingual == total_multilingual

    def test_frontend_critical_apis(self):
        """Test critical APIs that frontend depends on"""
        print(f"\n⚡ Testing Frontend Critical APIs")
        print("=" * 50)
        
        critical_apis = [
            {
                "name": "Homepage Inspiring Destinations",
                "endpoint": "inspiring-destinations",
                "params": {"count": 8},
                "critical_fields": ["inspiring_destinations"],
                "frontend_usage": "Homepage destination grid"
            },
            {
                "name": "Activity Generation",
                "endpoint": "generate-activities",
                "method": "POST",
                "data": {
                    "destination": "Paris, France",
                    "profile": {
                        "travelers_count": 2,
                        "has_children": False,
                        "interests": ["culture"],
                        "language": "fr",
                        "transport_mode": "walking",
                        "user_session": self.test_user_session
                    }
                },
                "critical_fields": ["activities"],
                "frontend_usage": "Main activity generation feature"
            },
            {
                "name": "TTT Balance Check",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "critical_fields": ["ttt_balance", "can_search"],
                "frontend_usage": "TTT status display and search enablement"
            },
            {
                "name": "Authentication Status",
                "endpoint": "auth/me",
                "critical_fields": ["authenticated"],
                "frontend_usage": "User authentication state"
            }
        ]
        
        passed_critical = 0
        total_critical = len(critical_apis)
        
        for api_test in critical_apis:
            method = api_test.get("method", "GET")
            success, response = self.run_test(
                api_test["name"],
                method,
                api_test["endpoint"],
                200,
                data=api_test.get("data"),
                params=api_test.get("params")
            )
            
            if success:
                missing_fields = [field for field in api_test["critical_fields"] if field not in response]
                if missing_fields:
                    print(f"   ❌ Critical fields missing for {api_test['frontend_usage']}: {missing_fields}")
                    self.critical_issues.append(f"Frontend critical API missing fields: {api_test['frontend_usage']} - {missing_fields}")
                else:
                    print(f"   ✅ Frontend critical API working: {api_test['frontend_usage']}")
                    passed_critical += 1
            else:
                self.critical_issues.append(f"Frontend critical API failed: {api_test['frontend_usage']}")
        
        print(f"\n📊 Frontend Critical APIs: {passed_critical}/{total_critical} passed")
        return passed_critical == total_critical

    def run_frontend_integration_tests(self):
        """Run all frontend integration tests"""
        print("🚀 STARTING FRONTEND INTEGRATION TESTING")
        print("=" * 80)
        print("Testing: Translation keys, Navigation improvements, Design consistency, Multilingual support")
        print("=" * 80)
        
        tests = [
            ("Translation Keys Backend Support", self.test_translation_keys_backend_support),
            ("Navigation Improvements Backend", self.test_navigation_improvements_backend),
            ("Design Consistency APIs", self.test_design_consistency_apis),
            ("Multilingual Support", self.test_multilingual_support),
            ("Frontend Critical APIs", self.test_frontend_critical_apis)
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
                self.critical_issues.append(f"{test_name} - ERROR: {str(e)}")
        
        print(f"\n📊 FRONTEND INTEGRATION TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        # Report critical issues
        if self.critical_issues:
            print(f"\n🚨 CRITICAL ISSUES FOUND ({len(self.critical_issues)}):")
            for issue in self.critical_issues:
                print(f"   ❌ {issue}")
        
        # Report failed tests
        if self.failed_tests:
            print(f"\n📋 FAILED TESTS ({len(self.failed_tests)}):")
            for failed in self.failed_tests:
                print(f"   ❌ {failed}")
        
        if passed_tests == total_tests and not self.critical_issues:
            print("\n🎉 ALL FRONTEND INTEGRATION TESTS PASSED!")
            print("✅ Translation keys backend support working")
            print("✅ Navigation improvements backend ready")
            print("✅ Design consistency APIs functional")
            print("✅ Multilingual support operational")
            print("✅ Frontend critical APIs working")
            return True
        else:
            print("\n❌ SOME FRONTEND INTEGRATION TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            if self.critical_issues:
                print(f"❌ {len(self.critical_issues)} critical issue(s) require immediate fix")
            return False

if __name__ == "__main__":
    print("🔍 FRONTEND INTEGRATION TESTING - Travel Trip and Tips Application")
    print("Testing: Translation keys, Navigation improvements, Design consistency, Multilingual support")
    print("=" * 100)
    
    tester = FrontendIntegrationTester()
    success = tester.run_frontend_integration_tests()
    
    if success:
        print("\n✅ Frontend integration testing completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Frontend integration testing found issues that need attention!")
        sys.exit(1)