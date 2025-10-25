#!/usr/bin/env python3

import requests
import json

def test_premium_endpoints():
    """Simple test of Premium endpoints"""
    base_url = "https://travel-geo-monetize.preview.emergentagent.com/api"
    
    print("🌟 Testing Premium Features Endpoints")
    print("=" * 50)
    
    # Test 1: Premium Categories
    print("\n1️⃣ Testing Premium Categories Endpoint")
    try:
        response = requests.get(f"{base_url}/premium/categories", timeout=10)
        if response.status_code == 200:
            data = response.json()
            categories = data.get('categories', {})
            print(f"✅ SUCCESS - Found {len(categories)} categories")
            print(f"   Categories: {list(categories.keys())}")
            
            # Check specific categories
            expected = ['culture_heritage', 'gastronomy_drinks', 'nature_outdoors']
            for cat in expected:
                if cat in categories:
                    subcats = len(categories[cat].get('subcategories', {}))
                    print(f"   ✅ {cat}: {subcats} subcategories")
                else:
                    print(f"   ❌ Missing: {cat}")
        else:
            print(f"❌ FAILED - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test 2: Off-beaten-path Info
    print("\n2️⃣ Testing Off-the-Beaten-Path Info Endpoint")
    try:
        response = requests.get(f"{base_url}/premium/off-beaten-path-info", timeout=10)
        if response.status_code == 200:
            data = response.json()
            algorithm_info = data.get('algorithm_info', {})
            print(f"✅ SUCCESS - Algorithm info available")
            
            # Check scoring criteria
            criteria = algorithm_info.get('scoring_criteria', {})
            print(f"   Scoring criteria: {list(criteria.keys())}")
            
            # Check score interpretation
            interpretation = algorithm_info.get('score_interpretation', {})
            print(f"   Score ranges: {list(interpretation.keys())}")
            
            if '60-100' in interpretation:
                print(f"   60-100 range: {interpretation['60-100']}")
        else:
            print(f"❌ FAILED - Status: {response.status_code}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    # Test 3: Activity Generation with Premium Filters
    print("\n3️⃣ Testing Activity Generation with Premium Filters")
    try:
        payload = {
            "destination": "Paris, France",
            "profile": {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": "test_premium_user_123",
                "premium_categories": ["culture_heritage"]
            }
        }
        
        response = requests.post(f"{base_url}/generate-activities", 
                               json=payload, 
                               headers={'Content-Type': 'application/json'},
                               timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            print(f"✅ SUCCESS - Generated {len(activities)} activities")
            
            if activities:
                activity = activities[0]
                print(f"   Sample activity: {activity.get('title', 'Unknown')}")
                print(f"   Authenticity score: {activity.get('authenticity_score', 'N/A')}")
                print(f"   Is off-beaten-path: {activity.get('is_off_beaten_path', 'N/A')}")
                print(f"   Premium category: {activity.get('premium_category', 'N/A')}")
                print(f"   Premium subcategory: {activity.get('premium_subcategory', 'N/A')}")
                
                # Check if Premium features are working
                if activity.get('authenticity_score', 0) > 0:
                    print("   ✅ Authenticity scoring is working")
                else:
                    print("   ❌ Authenticity scoring not applied")
                    
                if activity.get('premium_category'):
                    print("   ✅ Premium category assignment working")
                else:
                    print("   ❌ Premium category not assigned")
        else:
            print(f"❌ FAILED - Status: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ ERROR - {e}")
    
    print("\n" + "=" * 50)
    print("Premium Features Test Complete")

if __name__ == "__main__":
    test_premium_endpoints()