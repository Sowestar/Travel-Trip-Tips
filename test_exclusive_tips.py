#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class ExclusiveTipsAPITester:
    def __init__(self, base_url="https://travel-companion-16.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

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

    def test_exclusive_tips_feature(self):
        """Test the new exclusive tips feature endpoints for ConseilsExclusifsPage"""
        print(f"\n🌟 Testing New Exclusive Tips Feature - ConseilsExclusifsPage")
        print("=" * 80)
        print("Testing endpoints for weather, cost of living, and cultural tips with chart data")
        
        # Test city for the exclusive tips feature
        test_city = "Paris, France"
        test_language = "fr"
        
        passed_tests = 0
        total_tests = 3
        
        # Test 1: Weather endpoint with language parameter
        print(f"\n1️⃣ Testing Weather Endpoint for Charts")
        print(f"   City: {test_city}")
        print(f"   Language: {test_language}")
        
        success, response = self.run_test(
            f"Weather Data for Charts - {test_city}",
            "GET",
            f"weather/{test_city}",
            200,
            params={"lang": test_language}
        )
        
        weather_chart_ready = False
        if success and 'weather' in response:
            weather = response['weather']
            
            # Validate structure for Recharts compatibility
            required_fields = ['current', 'forecast', 'climate_info']
            missing_fields = [field for field in required_fields if field not in weather]
            
            if not missing_fields:
                current = weather.get('current', {})
                forecast = weather.get('forecast', [])
                climate_info = weather.get('climate_info', {})
                
                print(f"   Current Temperature: {current.get('temperature', 'N/A')}°C")
                print(f"   Current Condition: {current.get('condition', 'N/A')}")
                print(f"   Forecast Days: {len(forecast)}")
                
                # Check if data is suitable for charts
                chart_data_valid = True
                
                # Validate current weather data for charts
                if not isinstance(current.get('temperature'), (int, float)):
                    print(f"   ⚠️  Temperature not numeric for charts")
                    chart_data_valid = False
                
                if not isinstance(current.get('humidity'), (int, float)):
                    print(f"   ⚠️  Humidity not numeric for charts")
                    chart_data_valid = False
                
                # Validate forecast data for charts
                for i, day in enumerate(forecast):
                    if not isinstance(day.get('high'), (int, float)) or not isinstance(day.get('low'), (int, float)):
                        print(f"   ⚠️  Forecast day {i+1} temperatures not numeric for charts")
                        chart_data_valid = False
                        break
                
                # Validate climate info for annual charts
                if 'best_months' in climate_info and isinstance(climate_info['best_months'], list):
                    print(f"   Best Months: {len(climate_info['best_months'])} months")
                else:
                    print(f"   ⚠️  Best months data not suitable for charts")
                    chart_data_valid = False
                
                if chart_data_valid:
                    print(f"   ✅ Weather data structure suitable for Recharts")
                    weather_chart_ready = True
                    passed_tests += 1
                else:
                    print(f"   ❌ Weather data not suitable for chart visualization")
            else:
                print(f"   ❌ Missing required fields for charts: {missing_fields}")
        else:
            print(f"   ❌ Weather endpoint failed")
        
        # Test 2: Cost of Living endpoint
        print(f"\n2️⃣ Testing Cost of Living Endpoint for Charts")
        print(f"   City: {test_city}")
        
        success, response = self.run_test(
            f"Cost of Living Data for Charts - {test_city}",
            "GET",
            f"cost-of-living/{test_city}",
            200
        )
        
        cost_chart_ready = False
        if success and 'cost_data' in response:
            cost_data = response['cost_data']
            
            # Validate structure for Recharts compatibility
            required_fields = ['cost_index', 'rent_index', 'restaurant_price_index', 'groceries_index', 'comparison_to_origin']
            missing_fields = [field for field in required_fields if field not in cost_data]
            
            if not missing_fields:
                cost_index = cost_data.get('cost_index')
                rent_index = cost_data.get('rent_index')
                restaurant_index = cost_data.get('restaurant_price_index')
                groceries_index = cost_data.get('groceries_index')
                comparison = cost_data.get('comparison_to_origin', {})
                
                print(f"   Cost Index: {cost_index}")
                print(f"   Rent Index: {rent_index}")
                print(f"   Restaurant Index: {restaurant_index}")
                print(f"   Groceries Index: {groceries_index}")
                
                # Check if data is suitable for charts (all numeric)
                chart_data_valid = True
                numeric_fields = [cost_index, rent_index, restaurant_index, groceries_index]
                
                for field_value in numeric_fields:
                    if not isinstance(field_value, (int, float)):
                        print(f"   ⚠️  Index value not numeric for charts: {field_value}")
                        chart_data_valid = False
                
                # Validate comparison data for percentage charts
                if isinstance(comparison, dict) and len(comparison) > 0:
                    print(f"   Comparison Categories: {len(comparison)}")
                    for category, percentage in comparison.items():
                        if isinstance(percentage, str) and ('%' in percentage or percentage == '0%'):
                            continue
                        else:
                            print(f"   ⚠️  Comparison data not in percentage format: {category}: {percentage}")
                            chart_data_valid = False
                else:
                    print(f"   ⚠️  Comparison data missing for charts")
                    chart_data_valid = False
                
                if chart_data_valid:
                    print(f"   ✅ Cost of living data structure suitable for Recharts")
                    cost_chart_ready = True
                    passed_tests += 1
                else:
                    print(f"   ❌ Cost of living data not suitable for chart visualization")
            else:
                print(f"   ❌ Missing required fields for charts: {missing_fields}")
        else:
            print(f"   ❌ Cost of living endpoint failed")
        
        # Test 3: Cultural Tips endpoint with language parameter
        print(f"\n3️⃣ Testing Cultural Tips Endpoint for Charts")
        print(f"   City: {test_city}")
        print(f"   Language: {test_language}")
        
        success, response = self.run_test(
            f"Cultural Tips Data for Charts - {test_city}",
            "GET",
            f"cultural-tips/{test_city}",
            200,
            params={"lang": test_language}
        )
        
        cultural_chart_ready = False
        if success and 'cultural_info' in response:
            cultural_info = response['cultural_info']
            
            # Validate structure for organized sections display
            required_fields = ['currency', 'language', 'tipping', 'cultural_norms', 'safety_tips']
            missing_fields = [field for field in required_fields if field not in cultural_info]
            
            if not missing_fields:
                currency = cultural_info.get('currency')
                language = cultural_info.get('language')
                tipping = cultural_info.get('tipping')
                cultural_norms = cultural_info.get('cultural_norms', [])
                safety_tips = cultural_info.get('safety_tips', [])
                
                print(f"   Currency: {currency}")
                print(f"   Language: {language}")
                print(f"   Tipping Info: {tipping}")
                print(f"   Cultural Norms: {len(cultural_norms)} items")
                print(f"   Safety Tips: {len(safety_tips)} items")
                
                # Check if data is suitable for organized sections
                sections_data_valid = True
                
                # Validate that arrays contain proper data for sections
                if not isinstance(cultural_norms, list) or len(cultural_norms) == 0:
                    print(f"   ⚠️  Cultural norms not suitable for sections display")
                    sections_data_valid = False
                
                if not isinstance(safety_tips, list) or len(safety_tips) == 0:
                    print(f"   ⚠️  Safety tips not suitable for sections display")
                    sections_data_valid = False
                
                # Validate string fields are not empty
                if not currency or not language or not tipping:
                    print(f"   ⚠️  Basic info fields empty for sections display")
                    sections_data_valid = False
                
                # Check if cultural norms and safety tips contain meaningful data
                if isinstance(cultural_norms, list):
                    for norm in cultural_norms:
                        if not isinstance(norm, str) or len(norm.strip()) < 10:
                            print(f"   ⚠️  Cultural norm too short or invalid: {norm}")
                            sections_data_valid = False
                            break
                
                if isinstance(safety_tips, list):
                    for tip in safety_tips:
                        if not isinstance(tip, str) or len(tip.strip()) < 10:
                            print(f"   ⚠️  Safety tip too short or invalid: {tip}")
                            sections_data_valid = False
                            break
                
                if sections_data_valid:
                    print(f"   ✅ Cultural tips data structure suitable for organized sections")
                    cultural_chart_ready = True
                    passed_tests += 1
                else:
                    print(f"   ❌ Cultural tips data not suitable for organized sections display")
            else:
                print(f"   ❌ Missing required fields for sections: {missing_fields}")
        else:
            print(f"   ❌ Cultural tips endpoint failed")
        
        # Summary of exclusive tips feature testing
        print(f"\n📊 Exclusive Tips Feature Test Results")
        print("=" * 80)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        # Detailed results for each component
        print(f"\n📈 Chart Compatibility Results:")
        print(f"   Weather Data for Charts: {'✅ Ready' if weather_chart_ready else '❌ Not Ready'}")
        print(f"   Cost of Living for Charts: {'✅ Ready' if cost_chart_ready else '❌ Not Ready'}")
        print(f"   Cultural Tips for Sections: {'✅ Ready' if cultural_chart_ready else '❌ Not Ready'}")
        
        if passed_tests == total_tests:
            print(f"\n🎉 All exclusive tips endpoints ready for ConseilsExclusifsPage!")
            print(f"✅ Weather forecast charts and annual climate data - Ready")
            print(f"✅ Cost of living comparison charts - Ready") 
            print(f"✅ Cultural tips in organized sections - Ready")
            print(f"✅ All data structures compatible with Recharts library")
            return True
        else:
            print(f"\n❌ Some exclusive tips endpoints need fixes for chart visualization")
            return False

def main():
    print("🌟 Testing Exclusive Tips Feature for ConseilsExclusifsPage")
    print("=" * 80)
    
    tester = ExclusiveTipsAPITester()
    
    # Test the exclusive tips feature
    success = tester.test_exclusive_tips_feature()
    
    print(f"\n📊 Final Results")
    print("=" * 50)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    if success:
        print("🎉 Exclusive tips feature endpoints are ready for chart visualization!")
        return 0
    else:
        print("❌ Some exclusive tips endpoints need fixes")
        return 1

if __name__ == "__main__":
    sys.exit(main())