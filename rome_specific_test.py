#!/usr/bin/env python3
"""
🔍 ROME SPECIFIC TEST - Multiple runs to check consistency
"""

import asyncio
import httpx
import json
import logging
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BACKEND_URL = "https://intelligent-images.preview.emergentagent.com/api"

async def test_rome_consistency():
    """Test Rome multiple times to check consistency"""
    
    payload = {
        "destination": "Rome, Italy",
        "search_type": "simple",
        "profile": {
            "user_session": "test-rome-456",  # Same session as validation test
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "shopping", "gastronomie"],
            "language": "fr",
            "transport_mode": "walking"
        }
    }
    
    results = []
    
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
        for i in range(3):
            try:
                logger.info(f"🔍 Rome Test Run {i+1}/3...")
                start_time = time.time()
                
                response = await client.post(f"{BACKEND_URL}/generate-activities", json=payload)
                response_time = time.time() - start_time
                
                if response.status_code == 200:
                    data = response.json()
                    activities = data.get("activities", [])
                    
                    result = {
                        "run": i+1,
                        "status_code": response.status_code,
                        "activities_count": len(activities),
                        "response_time": round(response_time, 2),
                        "fallback_used": data.get("fallback_used", False)
                    }
                    
                    results.append(result)
                    
                    print(f"Run {i+1}: {len(activities)} activities, {response_time:.2f}s, fallback: {data.get('fallback_used', False)}")
                    
                else:
                    print(f"Run {i+1}: ERROR {response.status_code}")
                    results.append({
                        "run": i+1,
                        "status_code": response.status_code,
                        "activities_count": 0,
                        "response_time": round(response_time, 2),
                        "error": response.text[:200]
                    })
                
                # Wait between requests
                await asyncio.sleep(2)
                
            except Exception as e:
                print(f"Run {i+1}: EXCEPTION {str(e)}")
                results.append({
                    "run": i+1,
                    "status_code": 0,
                    "activities_count": 0,
                    "response_time": 0,
                    "error": str(e)
                })
    
    # Summary
    print(f"\n📊 ROME CONSISTENCY TEST RESULTS:")
    print(f"Total runs: {len(results)}")
    
    activity_counts = [r.get('activities_count', 0) for r in results if r.get('activities_count', 0) > 0]
    if activity_counts:
        print(f"Activity counts: {activity_counts}")
        print(f"Min activities: {min(activity_counts)}")
        print(f"Max activities: {max(activity_counts)}")
        print(f"Average activities: {sum(activity_counts)/len(activity_counts):.1f}")
        
        # Check if all runs meet the 6+ requirement
        meets_requirement = all(count >= 6 for count in activity_counts)
        print(f"All runs ≥6 activities: {'✅ YES' if meets_requirement else '❌ NO'}")
    
    response_times = [r.get('response_time', 0) for r in results if r.get('response_time', 0) > 0]
    if response_times:
        print(f"Response times: {response_times}")
        print(f"Average response time: {sum(response_times)/len(response_times):.2f}s")
    
    return results

if __name__ == "__main__":
    asyncio.run(test_rome_consistency())