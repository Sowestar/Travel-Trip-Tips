#!/usr/bin/env python3
import requests
import json

def test_weather_debug():
    """Debug weather endpoint response structure"""
    base_url = "https://travel-companion-16.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    test_cities = ["Naples, Italy", "Valencia, Spain"]
    
    for city in test_cities:
        print(f"\n🔍 Testing Weather for {city}")
        print("-" * 50)
        
        url = f"{api_url}/weather/{city}"
        
        try:
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: {response.status_code}")
                print(f"📄 Full Response Structure:")
                print(json.dumps(data, indent=2))
            else:
                print(f"❌ Status: {response.status_code}")
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_weather_debug()