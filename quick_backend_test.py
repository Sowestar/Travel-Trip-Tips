#!/usr/bin/env python3
import requests

def quick_backend_test():
    """Quick test of main backend endpoints"""
    base_url = "https://travel-geo-monetize.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    tests = [
        ("Root API", ""),
        ("Inspiring Destinations", "inspiring-destinations"),
        ("Auth Redirect URL", "auth/redirect-url"),
        ("Auth Me", "auth/me"),
        ("Places Autocomplete", "places/autocomplete?query=Paris"),
        ("Weather Naples", "weather/Naples, Italy"),
        ("Cost of Living Naples", "cost-of-living/Naples, Italy"),
        ("Cultural Tips Naples", "cultural-tips/Naples, Italy"),
    ]
    
    passed = 0
    total = len(tests)
    
    for name, endpoint in tests:
        try:
            response = requests.get(f"{api_url}/{endpoint}", timeout=15)
            if response.status_code == 200:
                print(f"✅ {name}")
                passed += 1
            else:
                print(f"❌ {name} - Status: {response.status_code}")
        except Exception as e:
            print(f"❌ {name} - Error: {str(e)}")
    
    print(f"\n📊 Quick Backend Test: {passed}/{total} passed")
    return passed == total

if __name__ == "__main__":
    quick_backend_test()