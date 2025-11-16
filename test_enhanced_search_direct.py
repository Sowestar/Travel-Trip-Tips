#!/usr/bin/env python3
"""
Direct test of Enhanced Image Search module
"""

import asyncio
import sys
import os
sys.path.append('/app/backend')

from enhanced_image_search import EnhancedImageSearch
from server import UnsplashService

async def test_enhanced_search():
    print("🔍 Testing Enhanced Image Search directly")
    
    # Initialize services
    unsplash_key = os.environ.get('UNSPLASH_ACCESS_KEY', 'vXUgRK_aBwljn2WHSbll0MM2K8ya2rOo97FYhE6xbOg')
    unsplash_service = UnsplashService(unsplash_key)
    enhanced_search = EnhancedImageSearch(unsplash_service)
    
    print(f"Unsplash API Key: {unsplash_key[:20]}...")
    
    # Test cases
    test_cases = [
        {
            "activity_title": "Visite guidée du Musée du Louvre",
            "city": "Paris",
            "country": "France", 
            "category": "culture",
            "language": "fr"
        },
        {
            "activity_title": "Balade à Notre-Dame",
            "city": "Paris",
            "country": "France",
            "category": "culture", 
            "language": "fr"
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n📋 Test {i+1}: {test_case['activity_title']}")
        
        try:
            start_time = asyncio.get_event_loop().time()
            
            images = await enhanced_search.search_activity_images(
                activity_title=test_case['activity_title'],
                city=test_case['city'],
                country=test_case['country'],
                category=test_case['category'],
                language=test_case['language']
            )
            
            end_time = asyncio.get_event_loop().time()
            duration = end_time - start_time
            
            print(f"⏱️ Duration: {duration:.2f}s")
            print(f"📸 Images returned: {len(images)}")
            
            for j, img_url in enumerate(images):
                print(f"   Image {j+1}: {img_url}")
                
                # Check if it's the generic fallback
                if "photo-1488646953014" in img_url:
                    print(f"   ❌ Generic fallback image")
                else:
                    print(f"   ✅ Specific image")
            
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_enhanced_search())