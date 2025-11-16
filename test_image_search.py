#!/usr/bin/env python3
"""
Test the image search system to understand why all images are the same
"""

import asyncio
import os
import sys
sys.path.append('/app/backend')

from server import unsplash_service, enhanced_image_search
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

async def test_image_search():
    """Test both old and new image search systems"""
    
    print("🔍 Testing Image Search Systems")
    print("=" * 50)
    
    # Test activities from Rome
    test_activities = [
        {
            "title": "Visite guidée du Colisée",
            "city": "Rome",
            "country": "Italie",
            "category": "culture"
        },
        {
            "title": "Exploration du Vatican et Chapelle Sixtine", 
            "city": "Rome",
            "country": "Italie",
            "category": "culture"
        },
        {
            "title": "Balade dans le quartier de Trastevere",
            "city": "Rome", 
            "country": "Italie",
            "category": "culture"
        }
    ]
    
    print("\n🎯 Testing Enhanced Image Search")
    print("-" * 40)
    
    for i, activity in enumerate(test_activities):
        print(f"\n📍 Activity {i+1}: {activity['title']}")
        
        try:
            # Test enhanced image search
            images = await enhanced_image_search.search_activity_images(
                activity_title=activity['title'],
                city=activity['city'],
                country=activity['country'],
                category=activity['category'],
                language="fr"
            )
            
            print(f"   Enhanced search result: {len(images)} images")
            for j, img in enumerate(images):
                print(f"   Image {j+1}: {img[:80]}...")
                
        except Exception as e:
            print(f"   ❌ Enhanced search failed: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n🔧 Testing Old UnsplashService")
    print("-" * 40)
    
    for i, activity in enumerate(test_activities):
        print(f"\n📍 Activity {i+1}: {activity['title']}")
        
        try:
            # Test old unsplash service
            image_url = await unsplash_service.search_specific_image(
                activity['title'], 
                activity['city']
            )
            
            print(f"   Old search result: {image_url[:80]}...")
                
        except Exception as e:
            print(f"   ❌ Old search failed: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_image_search())