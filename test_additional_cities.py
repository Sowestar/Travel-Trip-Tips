#!/usr/bin/env python3
import requests
import json

def test_additional_cities():
    """Test additional cities to verify fallback logic robustness"""
    base_url = "https://travel-companion-16.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    # Test additional cities that should use fallback logic
    test_cities = [
        {"city": "Napoli", "expected_country": "IT"},  # Italian name for Naples
        {"city": "Milano", "expected_country": "IT"},  # Italian name for Milan
        {"city": "Sevilla", "expected_country": "ES"}, # Spanish name for Seville
        {"city": "München", "expected_country": "DE"}, # German name for Munich
        {"city": "Rotterdam", "expected_country": "NL"}, # Dutch city
        {"city": "Firenze", "expected_country": "IT"}, # Italian name for Florence
    ]
    
    passed_tests = 0
    total_tests = len(test_cities) * 3  # 3 endpoints per city
    
    for city_info in test_cities:
        city = city_info["city"]
        expected_country = city_info["expected_country"]
        
        print(f"\n🏙️ Testing {city} (Expected: {expected_country})")
        print("-" * 50)
        
        # Test Weather
        try:
            response = requests.get(f"{api_url}/weather/{city}", timeout=30)
            if response.status_code == 200:
                data = response.json()
                timezone = data.get('local_time', {}).get('timezone', '')
                print(f"   Weather ✅ - Timezone: {timezone}")
                passed_tests += 1
            else:
                print(f"   Weather ❌ - Status: {response.status_code}")
        except Exception as e:
            print(f"   Weather ❌ - Error: {e}")
        
        # Test Cost of Living
        try:
            response = requests.get(f"{api_url}/cost-of-living/{city}", timeout=30)
            if response.status_code == 200:
                data = response.json()
                cost_index = data.get('cost_data', {}).get('cost_index', 0)
                print(f"   Cost of Living ✅ - Index: {cost_index}")
                passed_tests += 1
            else:
                print(f"   Cost of Living ❌ - Status: {response.status_code}")
        except Exception as e:
            print(f"   Cost of Living ❌ - Error: {e}")
        
        # Test Cultural Tips
        try:
            response = requests.get(f"{api_url}/cultural-tips/{city}", timeout=30)
            if response.status_code == 200:
                data = response.json()
                currency = data.get('cultural_info', {}).get('currency', '')
                language = data.get('cultural_info', {}).get('language', '')
                print(f"   Cultural Tips ✅ - Currency: {currency}, Language: {language}")
                passed_tests += 1
            else:
                print(f"   Cultural Tips ❌ - Status: {response.status_code}")
        except Exception as e:
            print(f"   Cultural Tips ❌ - Error: {e}")
    
    print(f"\n📊 Additional Cities Test Results")
    print("=" * 50)
    print(f"Passed: {passed_tests}/{total_tests}")
    
    if passed_tests == total_tests:
        print("🎉 All additional cities tested successfully!")
        return True
    else:
        print("❌ Some additional cities had issues")
        return False

if __name__ == "__main__":
    test_additional_cities()