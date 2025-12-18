#!/usr/bin/env python3
"""
🔍 DEBUG TEST - Rome Activities Issue
Test spécifique pour diagnostiquer pourquoi Rome ne retourne que 3 activités
"""

import asyncio
import httpx
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BACKEND_URL = "https://intelligent-travel.preview.emergentagent.com/api"

async def debug_rome_test():
    """Test de debug pour Rome"""
    
    payload = {
        "destination": "Rome, Italy",
        "search_type": "simple",
        "profile": {
            "user_session": "debug-rome-test",
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "shopping", "gastronomie"],
            "language": "fr",
            "transport_mode": "walking"
        }
    }
    
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
        try:
            logger.info("🔍 Testing Rome with multiple interests...")
            response = await client.post(f"{BACKEND_URL}/generate-activities", json=payload)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get("activities", [])
                
                print(f"\n📊 ROME RESULTS:")
                print(f"Activities Count: {len(activities)}")
                print(f"Fallback Used: {data.get('fallback_used', 'Not specified')}")
                
                print(f"\n📋 ACTIVITIES DETAILS:")
                for i, activity in enumerate(activities, 1):
                    print(f"{i}. {activity.get('title', 'No title')}")
                    print(f"   Category: {activity.get('category', 'No category')}")
                    print(f"   Description: {activity.get('description', 'No description')[:100]}...")
                    print()
                
                # Check if all required fields are present
                print(f"\n🔍 FIELD VALIDATION:")
                for i, activity in enumerate(activities, 1):
                    missing_fields = []
                    if not activity.get('title'): missing_fields.append('title')
                    if not activity.get('description'): missing_fields.append('description')
                    if not activity.get('image_url'): missing_fields.append('image_url')
                    if not activity.get('category'): missing_fields.append('category')
                    if not activity.get('coordinates') or len(activity.get('coordinates', [])) != 2: missing_fields.append('coordinates')
                    
                    if missing_fields:
                        print(f"❌ Activity {i} missing: {', '.join(missing_fields)}")
                    else:
                        print(f"✅ Activity {i} has all required fields")
                
                # Print full response for debugging
                print(f"\n📄 FULL RESPONSE:")
                print(json.dumps(data, indent=2, ensure_ascii=False))
                
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"💥 Exception: {str(e)}")

if __name__ == "__main__":
    asyncio.run(debug_rome_test())