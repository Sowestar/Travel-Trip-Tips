#!/usr/bin/env python3
"""
Quick Backend Verification Test
Focus: Stability verification after i18n.js translation fix
"""

import requests
import json
import sys
from datetime import datetime
import time

class QuickBackendVerifier:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = f"quick_test_{datetime.now().strftime('%H%M%S')}"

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
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_core_api_health(self):
        """Test Core API Health Check - Main endpoints stability"""
        print(f"\n🏥 CORE API HEALTH CHECK")
        print("=" * 50)
        
        # Test root endpoint
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        
        if not success:
            print("❌ Root endpoint failed - Backend may be down")
            return False
        
        print("✅ Root endpoint working - Backend is stable")
        return True

    def test_ttt_system_quick(self):
        """Quick test of TTT system - Balance endpoint"""
        print(f"\n💰 TTT SYSTEM QUICK VERIFICATION")
        print("=" * 50)
        
        # Test TTT balance endpoint
        success, response = self.run_test(
            "TTT Balance Check",
            "GET",
            f"credits/balance/{self.test_user_session}",
            200
        )
        
        if not success:
            print("❌ TTT balance endpoint failed")
            return False
        
        # Verify TTT system structure
        ttt_balance = response.get('ttt_balance', 0)
        currency = response.get('currency', '')
        can_search = response.get('can_search', False)
        
        print(f"   TTT Balance: {ttt_balance}")
        print(f"   Currency: {currency}")
        print(f"   Can Search: {can_search}")
        
        # Verify new user gets 10 TTT
        if ttt_balance == 10 and currency == "TTT" and can_search:
            print("✅ TTT system working correctly")
            return True
        else:
            print("❌ TTT system has issues")
            return False

    def test_translation_endpoints(self):
        """Test translation endpoints with language parameters"""
        print(f"\n🌍 TRANSLATION ENDPOINTS VERIFICATION")
        print("=" * 50)
        
        test_cases = [
            {
                "endpoint": "weather/Paris, France",
                "params": {"lang": "fr"},
                "name": "Weather (French)"
            },
            {
                "endpoint": "weather/Paris, France", 
                "params": {"lang": "en"},
                "name": "Weather (English)"
            },
            {
                "endpoint": "cultural-tips/Paris, France",
                "params": {"lang": "fr"},
                "name": "Cultural Tips (French)"
            },
            {
                "endpoint": "cultural-tips/Paris, France",
                "params": {"lang": "en"},
                "name": "Cultural Tips (English)"
            }
        ]
        
        passed = 0
        total = len(test_cases)
        
        for test_case in test_cases:
            success, response = self.run_test(
                test_case["name"],
                "GET",
                test_case["endpoint"],
                200,
                params=test_case["params"]
            )
            
            if success:
                passed += 1
                # Check if response contains expected data structure
                if "weather" in response or "cultural_info" in response:
                    print(f"   ✅ {test_case['name']} - Data structure valid")
                else:
                    print(f"   ⚠️  {test_case['name']} - Response structure may be incomplete")
            else:
                print(f"   ❌ {test_case['name']} - Failed")
        
        if passed == total:
            print("✅ All translation endpoints working correctly")
            return True
        else:
            print(f"❌ {total - passed} translation endpoints failed")
            return False

    def test_premium_system_quick(self):
        """Quick test of Premium system - Categories endpoint"""
        print(f"\n👑 PREMIUM SYSTEM QUICK VERIFICATION")
        print("=" * 50)
        
        # Test premium categories endpoint
        success, response = self.run_test(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if not success:
            print("❌ Premium categories endpoint failed")
            return False
        
        # Verify categories structure
        categories = response.get('categories', {})
        success_flag = response.get('success', False)
        
        print(f"   Categories count: {len(categories)}")
        print(f"   Success flag: {success_flag}")
        
        # Check for expected categories
        expected_categories = ['culture_heritage', 'gastronomy_drinks', 'nature_outdoors']
        found_categories = [cat for cat in expected_categories if cat in categories]
        
        print(f"   Found expected categories: {len(found_categories)}/{len(expected_categories)}")
        
        if len(found_categories) >= 2 and success_flag:
            print("✅ Premium system working correctly")
            return True
        else:
            print("❌ Premium system has issues")
            return False

    def run_quick_verification(self):
        """Run all quick verification tests"""
        print("🚀 QUICK BACKEND VERIFICATION AFTER i18n.js TRANSLATION FIX")
        print("=" * 80)
        print("Focus: Stability verification rather than comprehensive testing")
        print("=" * 80)
        
        tests = [
            ("Core API Health Check", self.test_core_api_health),
            ("TTT System Quick Check", self.test_ttt_system_quick),
            ("Translation Endpoints", self.test_translation_endpoints),
            ("Premium System Quick Check", self.test_premium_system_quick)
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
        
        print(f"\n📊 QUICK VERIFICATION RESULTS")
        print("=" * 80)
        print(f"Individual API Calls: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL QUICK VERIFICATION TESTS PASSED!")
            print("✅ Backend is stable after i18n.js translation fix")
            print("✅ Core API endpoints responding correctly")
            print("✅ TTT system functioning properly")
            print("✅ Translation endpoints working with language parameters")
            print("✅ Premium system operational")
            print("\n🟢 READY FOR FRONTEND TESTING")
            return True
        else:
            print("❌ SOME VERIFICATION TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            print("\n🔴 BACKEND ISSUES DETECTED - INVESTIGATE BEFORE FRONTEND TESTING")
            return False

if __name__ == "__main__":
    verifier = QuickBackendVerifier()
    success = verifier.run_quick_verification()
    sys.exit(0 if success else 1)