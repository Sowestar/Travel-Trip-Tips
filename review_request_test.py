import requests
import sys
import json
from datetime import datetime
import time
import os
import smtplib
from unittest.mock import patch, MagicMock
import re

class BlogSystemTester:
    def __init__(self, base_url="https://ttt-community-blog.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"review_test_user_{datetime.now().strftime('%H%M%S')}"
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

    def test_backend_api_status_core_endpoints(self):
        """Test core backend APIs are still functioning correctly"""
        print(f"\n🔧 Testing Backend API Status - Core Endpoints")
        print("=" * 60)
        
        core_endpoints = [
            {
                "name": "Root API Endpoint",
                "method": "GET",
                "endpoint": "",
                "expected_status": 200,
                "critical": True
            },
            {
                "name": "Inspiring Destinations",
                "method": "GET", 
                "endpoint": "inspiring-destinations",
                "expected_status": 200,
                "params": {"count": 8},
                "critical": True
            },
            {
                "name": "Auth Redirect URL",
                "method": "GET",
                "endpoint": "auth/redirect-url", 
                "expected_status": 200,
                "critical": True
            },
            {
                "name": "Auth Me (Unauthenticated)",
                "method": "GET",
                "endpoint": "auth/me",
                "expected_status": 200,
                "critical": True
            },
            {
                "name": "Places Autocomplete",
                "method": "GET",
                "endpoint": "places/autocomplete",
                "expected_status": 200,
                "params": {"query": "Paris", "types": "cities"},
                "critical": True
            }
        ]
        
        passed_core = 0
        total_core = len(core_endpoints)
        
        for endpoint_test in core_endpoints:
            success, response = self.run_test(
                endpoint_test["name"],
                endpoint_test["method"],
                endpoint_test["endpoint"],
                endpoint_test["expected_status"],
                data=endpoint_test.get("data"),
                params=endpoint_test.get("params")
            )
            
            if success:
                passed_core += 1
            elif endpoint_test.get("critical"):
                self.critical_issues.append(f"CRITICAL: {endpoint_test['name']} endpoint failed")
        
        print(f"\n📊 Core Backend API Status: {passed_core}/{total_core} passed")
        return passed_core == total_core

    def test_credits_balance_api(self):
        """Test TTT Credits Balance API"""
        print(f"\n💰 Testing TTT Credits Balance API")
        print("=" * 50)
        
        success, response = self.run_test(
            "TTT Credits Balance",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if success:
            # Verify TTT system fields
            required_fields = ['ttt_balance', 'currency', 'can_search', 'monthly_free_ttt']
            missing_fields = [field for field in required_fields if field not in response]
            
            if missing_fields:
                print(f"   ❌ Missing TTT fields: {missing_fields}")
                self.critical_issues.append(f"TTT Credits API missing fields: {missing_fields}")
                return False
            
            ttt_balance = response.get('ttt_balance', 0)
            currency = response.get('currency', '')
            can_search = response.get('can_search', False)
            
            print(f"   TTT Balance: {ttt_balance}")
            print(f"   Currency: {currency}")
            print(f"   Can Search: {can_search}")
            
            # Verify TTT system integrity
            if currency != "TTT":
                print(f"   ❌ Currency should be TTT, got: {currency}")
                self.critical_issues.append(f"TTT Currency incorrect: {currency}")
                return False
            
            if ttt_balance <= 0:
                print(f"   ❌ New user should have TTT balance > 0")
                self.critical_issues.append(f"TTT Balance issue: {ttt_balance}")
                return False
            
            print(f"   ✅ TTT Credits Balance API working correctly")
            return True
        
        self.critical_issues.append("TTT Credits Balance API failed")
        return False

    def test_premium_status_api(self):
        """Test Premium Status API"""
        print(f"\n👑 Testing Premium Status API")
        print("=" * 40)
        
        success, response = self.run_test(
            "Premium Status Check",
            "GET",
            f"premium/status/{self.test_user_session}",
            200
        )
        
        if success:
            # Verify premium status fields
            required_fields = ['is_premium', 'user_session']
            missing_fields = [field for field in required_fields if field not in response]
            
            if missing_fields:
                print(f"   ❌ Missing premium fields: {missing_fields}")
                self.critical_issues.append(f"Premium Status API missing fields: {missing_fields}")
                return False
            
            is_premium = response.get('is_premium', False)
            user_session = response.get('user_session', '')
            
            print(f"   Is Premium: {is_premium}")
            print(f"   User Session: {user_session}")
            
            # For new user, should not be premium
            if is_premium:
                print(f"   ⚠️  New user appears to be premium (unexpected)")
            else:
                print(f"   ✅ New user correctly not premium")
            
            print(f"   ✅ Premium Status API working correctly")
            return True
        
        self.critical_issues.append("Premium Status API failed")
        return False

    def test_translation_system_backend(self):
        """Test translation system backend endpoints"""
        print(f"\n🌐 Testing Translation System Backend")
        print("=" * 50)
        
        # Test translation-sensitive endpoints with language parameters
        translation_endpoints = [
            {
                "name": "Weather with Language Parameter",
                "endpoint": "weather/Paris, France",
                "params": {"lang": "en"},
                "expected_fields": ["weather", "city"]
            },
            {
                "name": "Cultural Tips with Language Parameter", 
                "endpoint": "cultural-tips/Paris, France",
                "params": {"lang": "es"},
                "expected_fields": ["cultural_info", "city"]
            },
            {
                "name": "Cost of Living with Language Parameter",
                "endpoint": "cost-of-living/Paris, France", 
                "params": {"lang": "de"},
                "expected_fields": ["cost_data", "city"]
            },
            {
                "name": "Premium Categories",
                "endpoint": "premium/categories",
                "params": {},
                "expected_fields": ["categories", "success"]
            }
        ]
        
        passed_translation = 0
        total_translation = len(translation_endpoints)
        
        for endpoint_test in translation_endpoints:
            success, response = self.run_test(
                endpoint_test["name"],
                "GET",
                endpoint_test["endpoint"],
                200,
                params=endpoint_test["params"]
            )
            
            if success:
                # Check for expected fields
                missing_fields = [field for field in endpoint_test["expected_fields"] if field not in response]
                if missing_fields:
                    print(f"   ❌ Missing fields: {missing_fields}")
                    self.critical_issues.append(f"{endpoint_test['name']} missing fields: {missing_fields}")
                else:
                    print(f"   ✅ All expected fields present")
                    passed_translation += 1
            else:
                self.critical_issues.append(f"{endpoint_test['name']} failed")
        
        print(f"\n📊 Translation Backend Status: {passed_translation}/{total_translation} passed")
        return passed_translation == total_translation

    def test_missing_translation_keys_backend(self):
        """Test for specific missing translation keys mentioned in review request"""
        print(f"\n🔍 Testing for Missing Translation Keys Backend Support")
        print("=" * 60)
        
        # Test endpoints that should support the missing translation keys
        missing_keys_tests = [
            {
                "name": "Premium Categories (for buy_credits)",
                "endpoint": "premium/categories",
                "check_for": "categories"
            },
            {
                "name": "TTT Credits Balance (for personalize_experience)",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "check_for": "ttt_balance"
            },
            {
                "name": "Activity Generation (for discover_activities)",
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
                "check_for": "activities"
            }
        ]
        
        passed_keys = 0
        total_keys = len(missing_keys_tests)
        
        for key_test in missing_keys_tests:
            method = key_test.get("method", "GET")
            success, response = self.run_test(
                key_test["name"],
                method,
                key_test["endpoint"],
                200,
                data=key_test.get("data")
            )
            
            if success:
                if key_test["check_for"] in response:
                    print(f"   ✅ Backend supports {key_test['name']}")
                    passed_keys += 1
                else:
                    print(f"   ❌ Backend missing support for {key_test['name']}")
                    self.critical_issues.append(f"Backend missing support for {key_test['name']}")
            else:
                self.critical_issues.append(f"Backend endpoint failed: {key_test['name']}")
        
        print(f"\n📊 Translation Keys Backend Support: {passed_keys}/{total_keys} passed")
        return passed_keys == total_keys

    def test_navigation_backend_support(self):
        """Test backend endpoints that support navigation features"""
        print(f"\n🧭 Testing Navigation Backend Support")
        print("=" * 50)
        
        # Test endpoints that would be used by navigation components
        navigation_endpoints = [
            {
                "name": "User Session Validation",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "expected_fields": ["ttt_balance", "can_search"]
            },
            {
                "name": "Premium Status for Navigation",
                "endpoint": f"premium/status/{self.test_user_session}",
                "expected_fields": ["is_premium"]
            },
            {
                "name": "Auth Status for Navigation",
                "endpoint": "auth/me",
                "expected_fields": ["authenticated"]
            }
        ]
        
        passed_nav = 0
        total_nav = len(navigation_endpoints)
        
        for nav_test in navigation_endpoints:
            success, response = self.run_test(
                nav_test["name"],
                "GET",
                nav_test["endpoint"],
                200
            )
            
            if success:
                missing_fields = [field for field in nav_test["expected_fields"] if field not in response]
                if missing_fields:
                    print(f"   ❌ Missing navigation fields: {missing_fields}")
                    self.critical_issues.append(f"{nav_test['name']} missing fields: {missing_fields}")
                else:
                    print(f"   ✅ Navigation backend support working")
                    passed_nav += 1
            else:
                self.critical_issues.append(f"Navigation backend failed: {nav_test['name']}")
        
        print(f"\n📊 Navigation Backend Support: {passed_nav}/{total_nav} passed")
        return passed_nav == total_nav

    def test_design_consistency_backend(self):
        """Test backend consistency for design elements"""
        print(f"\n🎨 Testing Design Consistency Backend")
        print("=" * 50)
        
        # Test that backend provides consistent data structure for UI components
        consistency_tests = [
            {
                "name": "TTT Balance Consistency",
                "endpoint": f"credits/balance/{self.test_user_session}",
                "check_consistency": ["currency", "ttt_balance", "can_search"]
            },
            {
                "name": "Premium Categories Consistency",
                "endpoint": "premium/categories",
                "check_consistency": ["categories", "success"]
            },
            {
                "name": "Auth Response Consistency",
                "endpoint": "auth/me",
                "check_consistency": ["authenticated"]
            }
        ]
        
        passed_consistency = 0
        total_consistency = len(consistency_tests)
        
        for consistency_test in consistency_tests:
            success, response = self.run_test(
                consistency_test["name"],
                "GET",
                consistency_test["endpoint"],
                200
            )
            
            if success:
                # Check for consistent field types and structure
                consistent = True
                for field in consistency_test["check_consistency"]:
                    if field not in response:
                        print(f"   ❌ Missing consistency field: {field}")
                        consistent = False
                        self.critical_issues.append(f"{consistency_test['name']} missing field: {field}")
                
                if consistent:
                    print(f"   ✅ Backend consistency maintained")
                    passed_consistency += 1
            else:
                self.critical_issues.append(f"Backend consistency test failed: {consistency_test['name']}")
        
        print(f"\n📊 Design Consistency Backend: {passed_consistency}/{total_consistency} passed")
        return passed_consistency == total_consistency

    def test_comprehensive_backend_health(self):
        """Comprehensive backend health check"""
        print(f"\n🏥 Comprehensive Backend Health Check")
        print("=" * 50)
        
        health_endpoints = [
            "inspiring-destinations",
            "auth/redirect-url", 
            "auth/me",
            "places/autocomplete?query=Paris",
            f"credits/balance/{self.test_user_session}",
            f"premium/status/{self.test_user_session}",
            "premium/categories",
            "weather/Paris, France",
            "cultural-tips/Paris, France",
            "cost-of-living/Paris, France"
        ]
        
        healthy_endpoints = 0
        total_endpoints = len(health_endpoints)
        
        for endpoint in health_endpoints:
            try:
                url = f"{self.api_url}/{endpoint}"
                response = requests.get(url, timeout=10)
                
                if response.status_code == 200:
                    print(f"   ✅ {endpoint}")
                    healthy_endpoints += 1
                else:
                    print(f"   ❌ {endpoint} - Status: {response.status_code}")
                    self.critical_issues.append(f"Health check failed: {endpoint}")
            except Exception as e:
                print(f"   ❌ {endpoint} - Error: {str(e)}")
                self.critical_issues.append(f"Health check error: {endpoint} - {str(e)}")
        
        health_percentage = (healthy_endpoints / total_endpoints) * 100
        print(f"\n📊 Backend Health: {healthy_endpoints}/{total_endpoints} ({health_percentage:.1f}%)")
        
        return health_percentage >= 90  # 90% health threshold

    def run_review_request_tests(self):
        """Run all review request tests"""
        print("🚀 STARTING REVIEW REQUEST TESTING")
        print("=" * 80)
        print("Testing: Navigation improvements, Translation fixes, Backend API status, Design consistency")
        print("=" * 80)
        
        tests = [
            ("Backend API Status - Core Endpoints", self.test_backend_api_status_core_endpoints),
            ("TTT Credits Balance API", self.test_credits_balance_api),
            ("Premium Status API", self.test_premium_status_api),
            ("Translation System Backend", self.test_translation_system_backend),
            ("Missing Translation Keys Backend Support", self.test_missing_translation_keys_backend),
            ("Navigation Backend Support", self.test_navigation_backend_support),
            ("Design Consistency Backend", self.test_design_consistency_backend),
            ("Comprehensive Backend Health Check", self.test_comprehensive_backend_health)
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
        
        print(f"\n📊 REVIEW REQUEST TEST RESULTS")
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
            print("\n🎉 ALL REVIEW REQUEST TESTS PASSED!")
            print("✅ Backend APIs are functioning correctly")
            print("✅ Translation system backend support working")
            print("✅ Navigation backend endpoints operational")
            print("✅ Design consistency maintained in backend")
            print("✅ TTT Credits and Premium systems working")
            return True
        else:
            print("\n❌ SOME REVIEW REQUEST TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            if self.critical_issues:
                print(f"❌ {len(self.critical_issues)} critical issue(s) require immediate fix")
            return False

if __name__ == "__main__":
    print("🔍 REVIEW REQUEST TESTING - Travel Trip and Tips Application")
    print("Testing: Navigation improvements, Translation fixes, Backend API status, Design consistency")
    print("=" * 100)
    
    tester = ReviewRequestTester()
    success = tester.run_review_request_tests()
    
    if success:
        print("\n✅ Review request testing completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Review request testing found issues that need attention!")
        sys.exit(1)