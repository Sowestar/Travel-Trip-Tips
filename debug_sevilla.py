#!/usr/bin/env python3
import requests
import json

def debug_sevilla():
    """Debug Sevilla mapping"""
    base_url = "https://travel-companion-16.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    # Test both Seville and Sevilla
    cities = ["Seville", "Sevilla", "Seville, Spain", "Sevilla, Spain"]
    
    for city in cities:
        print(f"\n🔍 Testing {city}")
        print("-" * 30)
        
        # Test Cultural Tips to see country detection
        try:
            response = requests.get(f"{api_url}/cultural-tips/{city}", timeout=30)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Status: 200")
                print(f"Response: {json.dumps(data, indent=2)}")
            else:
                print(f"❌ Status: {response.status_code}")
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_sevilla()