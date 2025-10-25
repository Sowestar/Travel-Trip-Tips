#!/usr/bin/env python3

import requests
import json
import time
from datetime import datetime

def test_single_activity_generation():
    """Test a single activity generation request"""
    
    base_url = "https://travel-geo-monetize.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    profile = {
        "travelers_count": 2,
        "has_children": False,
        "interests": ["culture"],
        "language": "fr",
        "transport_mode": "walking",
        "user_session": f"simple_perf_test_{datetime.now().strftime('%H%M%S')}"
    }
    
    request_data = {
        "destination": "Paris, France",
        "profile": profile
    }
    
    print(f"🚀 Testing Single Activity Generation")
    print(f"Destination: {request_data['destination']}")
    print(f"Interests: {profile['interests']}")
    print(f"Starting request...")
    
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{api_url}/generate-activities",
            json=request_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print(f"📊 Response Time: {total_time:.2f} seconds")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            print(f"Generated Activities: {len(activities)}")
            
            # Check images and cache-busting
            unsplash_count = 0
            cache_bust_count = 0
            
            for i, activity in enumerate(activities):
                image_url = activity.get('image_url', '')
                title = activity.get('title', '')
                
                print(f"  {i+1}. {title}")
                print(f"     Image: {image_url[:80]}...")
                
                if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                    unsplash_count += 1
                if 'v=' in image_url or 'cb=' in image_url:
                    cache_bust_count += 1
            
            print(f"\n📈 Results:")
            print(f"   Unsplash Images: {unsplash_count}/{len(activities)}")
            print(f"   Cache-busting: {cache_bust_count}/{len(activities)}")
            print(f"   Performance: {'✅ Good' if total_time < 10 else '⚠️ Slow'} ({total_time:.2f}s)")
            
            return True
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    test_single_activity_generation()