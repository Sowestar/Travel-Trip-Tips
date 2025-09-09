#!/usr/bin/env python3
import requests
import json
from datetime import datetime

class GlobalDestinationsTester:
    def __init__(self, base_url="https://travel-companion-16.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)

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

    def test_global_destinations_fallback_logic(self):
        """Test enhanced fallback logic for global destinations data accuracy"""
        print(f"\n🌍 Testing Global Destinations Fallback Logic")
        print("=" * 60)
        
        # Test cities with enhanced fallback logic
        test_cities = [
            {"city": "Naples, Italy", "country_code": "IT", "timezone": "Europe/Rome"},
            {"city": "Valencia, Spain", "country_code": "ES", "timezone": "Europe/Madrid"},
            {"city": "Munich, Germany", "country_code": "DE", "timezone": "Europe/Berlin"},
            {"city": "Amsterdam, Netherlands", "country_code": "NL", "timezone": "Europe/Amsterdam"}
        ]
        
        passed_tests = 0
        total_tests = len(test_cities) * 3  # 3 endpoints per city
        
        for city_info in test_cities:
            city = city_info["city"]
            expected_country = city_info["country_code"]
            expected_timezone = city_info["timezone"]
            
            print(f"\n🏙️ Testing {city}")
            print("-" * 40)
            
            # Test 1: Weather endpoint with timezone verification
            print(f"1️⃣ Testing Weather for {city}")
            success, response = self.run_test(
                f"Weather - {city}",
                "GET",
                f"weather/{city}",
                200
            )
            
            if success and 'local_time' in response:
                local_time_info = response['local_time']
                timezone_name = local_time_info.get('timezone', '')
                local_time = local_time_info.get('local_time', '')
                local_date = local_time_info.get('local_date', '')
                
                print(f"   Timezone: {timezone_name}")
                print(f"   Local time: {local_time}")
                print(f"   Local date: {local_date}")
                
                # Check if timezone matches expected
                if expected_timezone in timezone_name:
                    print(f"   ✅ Correct timezone for {city}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Incorrect timezone for {city}")
                    print(f"   Expected: {expected_timezone}, Got: {timezone_name}")
            else:
                print(f"   ❌ Weather endpoint failed for {city}")
            
            # Test 2: Cost of Living endpoint with country-based fallback
            print(f"2️⃣ Testing Cost of Living for {city}")
            success, response = self.run_test(
                f"Cost of Living - {city}",
                "GET",
                f"cost-of-living/{city}",
                200
            )
            
            if success and 'cost_data' in response:
                cost_data = response['cost_data']
                cost_index = cost_data.get('cost_index', 0)
                
                print(f"   Cost index: {cost_index}")
                
                # Verify country-specific data ranges
                country_ranges = {
                    "IT": (80, 95),   # Italy range
                    "ES": (75, 90),   # Spain range  
                    "DE": (90, 105),  # Germany range
                    "NL": (110, 125)  # Netherlands range
                }
                
                expected_range = country_ranges.get(expected_country, (0, 200))
                if expected_range[0] <= cost_index <= expected_range[1]:
                    print(f"   ✅ Cost data within expected range for {expected_country}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Cost data outside expected range for {expected_country}")
                    print(f"   Expected: {expected_range}, Got: {cost_index}")
            else:
                print(f"   ❌ Cost of living endpoint failed for {city}")
            
            # Test 3: Cultural Tips endpoint with country-based fallback
            print(f"3️⃣ Testing Cultural Tips for {city}")
            success, response = self.run_test(
                f"Cultural Tips - {city}",
                "GET",
                f"cultural-tips/{city}",
                200
            )
            
            if success and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                currency = cultural_info.get('currency', '')
                language = cultural_info.get('language', '')
                
                print(f"   Currency: {currency}")
                print(f"   Language: {language}")
                
                # Verify country-specific cultural data
                country_currencies = {
                    "IT": "Euro",
                    "ES": "Euro", 
                    "DE": "Euro",
                    "NL": "Euro"
                }
                
                country_languages = {
                    "IT": "Italien",
                    "ES": "Espagnol",
                    "DE": "Allemand", 
                    "NL": "Néerlandais"
                }
                
                expected_currency = country_currencies.get(expected_country, "")
                expected_language = country_languages.get(expected_country, "")
                
                if expected_currency in currency and expected_language in language:
                    print(f"   ✅ Cultural data correct for {expected_country}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Cultural data incorrect for {expected_country}")
                    print(f"   Expected currency: {expected_currency}, Got: {currency}")
                    print(f"   Expected language: {expected_language}, Got: {language}")
            else:
                print(f"   ❌ Cultural tips endpoint failed for {city}")
        
        print(f"\n📊 Global Destinations Fallback Test Results")
        print("=" * 60)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        if passed_tests == total_tests:
            print("🎉 All global destinations fallback logic working correctly!")
            return True
        else:
            print("❌ Some global destinations fallback logic has issues")
            return False

def main():
    print("🚀 Starting Global Destinations Fallback Logic Test")
    print("=" * 60)
    
    tester = GlobalDestinationsTester()
    
    # Run the focused test
    success = tester.test_global_destinations_fallback_logic()
    
    print(f"\n📊 Final Results")
    print("=" * 50)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    if success:
        print("🎉 Global destinations fallback logic test passed!")
        return 0
    else:
        print("❌ Global destinations fallback logic test failed")
        return 1

if __name__ == "__main__":
    exit(main())