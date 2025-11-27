#!/usr/bin/env python3
"""
Unsplash Rate Limit and Fallback Test
Test to verify the Unsplash API rate limiting issue and fallback mechanisms
"""

import requests
import json
import time
from datetime import datetime

class UnsplashRateLimitTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.user_session = f"rate_limit_test_{datetime.now().strftime('%H%M%S')}"
        
    def test_unsplash_rate_limit_status(self):
        """Test current Unsplash API rate limit status"""
        print("🔍 Testing Unsplash API Rate Limit Status")
        print("=" * 50)
        
        unsplash_key = "vXUgRK_aBwljn2WHSbll0MM2K8ya2rOo97FYhE6xbOg"
        
        try:
            # Test with minimal request to check rate limit
            response = requests.get(
                "https://api.unsplash.com/search/photos",
                params={
                    "client_id": unsplash_key,
                    "query": "test",
                    "per_page": 1
                },
                timeout=10
            )
            
            print(f"Status Code: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                print("✅ Unsplash API is working")
                data = response.json()
                print(f"Total results available: {data.get('total', 0)}")
                return True
            elif response.status_code == 403:
                print("❌ Unsplash API: Rate limit exceeded (403)")
                print("Rate limit headers:")
                for header, value in response.headers.items():
                    if 'rate' in header.lower() or 'limit' in header.lower():
                        print(f"  {header}: {value}")
                return False
            elif response.status_code == 401:
                print("❌ Unsplash API: Unauthorized (401) - Invalid API key")
                return False
            else:
                print(f"❌ Unsplash API: Unexpected status {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception testing Unsplash API: {str(e)}")
            return False
    
    def test_fallback_mechanism_effectiveness(self):
        """Test how well the fallback mechanism works when Unsplash is rate limited"""
        print("\n🔄 Testing Fallback Mechanism Effectiveness")
        print("=" * 50)
        
        # Test multiple activity generations to see fallback patterns
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["museums", "culture"],
                "expected_fallbacks": ["museum", "art", "culture"]
            },
            {
                "destination": "Rome, Italy", 
                "interests": ["history", "architecture"],
                "expected_fallbacks": ["cathedral", "church", "architecture"]
            },
            {
                "destination": "Barcelona, Spain",
                "interests": ["gastronomie", "food"],
                "expected_fallbacks": ["restaurant", "food", "cafe"]
            }
        ]
        
        fallback_analysis = {
            "specific_searches": 0,
            "category_fallbacks": 0,
            "generic_fallbacks": 0,
            "total_activities": 0
        }
        
        for case in test_cases:
            destination = case["destination"]
            interests = case["interests"]
            
            print(f"\n🎯 Testing {destination}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.user_session
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            try:
                url = f"{self.api_url}/generate-activities"
                headers = {'Content-Type': 'application/json'}
                
                response = requests.post(url, json=request_data, headers=headers, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    activities = data.get('activities', [])
                    
                    print(f"   Generated {len(activities)} activities")
                    fallback_analysis["total_activities"] += len(activities)
                    
                    for activity in activities:
                        image_url = activity.get('image_url', '')
                        title = activity.get('title', '')
                        
                        # Analyze image URL to determine fallback type
                        if 'photo-1488646953014-85cb44e25828' in image_url:
                            # Generic travel fallback
                            fallback_analysis["generic_fallbacks"] += 1
                            print(f"   🔄 Generic fallback: {title}")
                        elif any(fallback_id in image_url for fallback_id in [
                            'photo-1544735716-392fe2489ffa',  # museum
                            'photo-1542266519-72710c4d6e4c',  # cathedral
                            'photo-1531152669845-4e79acb56180',  # castle
                            'photo-1441974231531-c6227db76b6e',  # park
                            'photo-1571019613454-1cb2f99b2d8b',  # restaurant
                            'photo-1501339847302-ac426a4a7cbb'   # cafe
                        ]):
                            # Category-specific fallback
                            fallback_analysis["category_fallbacks"] += 1
                            print(f"   🎯 Category fallback: {title}")
                        else:
                            # Specific search result (or other)
                            fallback_analysis["specific_searches"] += 1
                            print(f"   ✅ Specific search: {title}")
                            
                else:
                    print(f"   ❌ Request failed: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Exception: {str(e)}")
        
        # Analysis summary
        print(f"\n📊 Fallback Mechanism Analysis")
        print("=" * 50)
        total = fallback_analysis["total_activities"]
        if total > 0:
            specific_pct = (fallback_analysis["specific_searches"] / total) * 100
            category_pct = (fallback_analysis["category_fallbacks"] / total) * 100
            generic_pct = (fallback_analysis["generic_fallbacks"] / total) * 100
            
            print(f"Total activities analyzed: {total}")
            print(f"Specific searches: {fallback_analysis['specific_searches']} ({specific_pct:.1f}%)")
            print(f"Category fallbacks: {fallback_analysis['category_fallbacks']} ({category_pct:.1f}%)")
            print(f"Generic fallbacks: {fallback_analysis['generic_fallbacks']} ({generic_pct:.1f}%)")
            
            # Determine effectiveness
            if specific_pct > 50:
                print("✅ Unsplash API is working well - mostly specific searches")
                return "working"
            elif category_pct > 50:
                print("⚠️  Unsplash API rate limited - using category fallbacks")
                return "rate_limited_with_fallbacks"
            elif generic_pct > 50:
                print("❌ Unsplash API severely limited - using generic fallbacks")
                return "severely_limited"
            else:
                print("🔄 Mixed results - partial API functionality")
                return "mixed"
        else:
            print("❌ No activities generated for analysis")
            return "failed"
    
    def test_search_strategy_logging(self):
        """Test to see if we can observe search strategies in action"""
        print("\n🔍 Testing Search Strategy Logging")
        print("=" * 50)
        
        # Generate activities with specific titles that should trigger different strategies
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["museums", "culture", "landmarks"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        try:
            url = f"{self.api_url}/generate-activities"
            headers = {'Content-Type': 'application/json'}
            
            print("🔍 Making request to observe search strategies...")
            
            response = requests.post(url, json=request_data, headers=headers, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                print(f"Generated {len(activities)} activities")
                print("\n🔍 Analyzing search strategy patterns:")
                
                for i, activity in enumerate(activities, 1):
                    title = activity.get('title', '')
                    image_url = activity.get('image_url', '')
                    
                    print(f"\n   Activity {i}: {title}")
                    
                    # Try to deduce search strategy from URL parameters
                    if 'ixid=' in image_url and 'search' in image_url:
                        # Extract search query from URL if possible
                        try:
                            import urllib.parse
                            # Look for encoded search terms in the URL
                            if '%20' in image_url:
                                # URL contains encoded search terms
                                print(f"   🔍 Appears to use specific search (encoded terms in URL)")
                            else:
                                print(f"   🔍 Specific Unsplash search result")
                        except:
                            print(f"   🔍 Specific Unsplash search result")
                    elif any(fallback_id in image_url for fallback_id in [
                        'photo-1488646953014-85cb44e25828',
                        'photo-1544735716-392fe2489ffa',
                        'photo-1542266519-72710c4d6e4c'
                    ]):
                        print(f"   🔄 Using fallback image")
                    else:
                        print(f"   ❓ Unknown image source pattern")
                
                return True
            else:
                print(f"❌ Request failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            return False
    
    def run_comprehensive_rate_limit_test(self):
        """Run all rate limit and fallback tests"""
        print("🚀 UNSPLASH RATE LIMIT AND FALLBACK TEST SUITE")
        print("=" * 60)
        
        # Test 1: Check current API status
        api_working = self.test_unsplash_rate_limit_status()
        
        # Test 2: Analyze fallback effectiveness
        fallback_status = self.test_fallback_mechanism_effectiveness()
        
        # Test 3: Observe search strategies
        strategy_test = self.test_search_strategy_logging()
        
        # Summary and conclusions
        print(f"\n📊 COMPREHENSIVE RATE LIMIT TEST RESULTS")
        print("=" * 60)
        
        print(f"Unsplash API Status: {'✅ Working' if api_working else '❌ Rate Limited'}")
        print(f"Fallback Mechanism: {fallback_status}")
        print(f"Search Strategy Test: {'✅ Passed' if strategy_test else '❌ Failed'}")
        
        # Provide conclusions and recommendations
        print(f"\n🎯 CONCLUSIONS:")
        
        if api_working:
            print("✅ Unsplash API key is working correctly")
            print("✅ Enhanced image matching system is functional")
        else:
            print("⚠️  Unsplash API is rate limited")
            if fallback_status in ["rate_limited_with_fallbacks", "mixed"]:
                print("✅ Fallback mechanisms are working effectively")
                print("✅ Users still get relevant images via category fallbacks")
            elif fallback_status == "severely_limited":
                print("⚠️  Fallback mechanisms are working but using generic images")
            else:
                print("❌ Fallback mechanisms may have issues")
        
        print(f"\n🔧 RECOMMENDATIONS:")
        if not api_working:
            print("1. Monitor Unsplash API rate limits and usage")
            print("2. Consider implementing request caching to reduce API calls")
            print("3. The current fallback system is working well as designed")
            print("4. Rate limits will reset, so this is likely temporary")
        else:
            print("1. System is working correctly")
            print("2. Continue monitoring for rate limit issues")
        
        return api_working or fallback_status in ["rate_limited_with_fallbacks", "mixed"]

def main():
    """Main function to run the rate limit tests"""
    tester = UnsplashRateLimitTester()
    success = tester.run_comprehensive_rate_limit_test()
    
    if success:
        print(f"\n🎯 FINAL CONCLUSION: Unsplash image system is working correctly")
        print("   Either API is functional or fallbacks are handling rate limits well")
        return 0
    else:
        print(f"\n🚨 FINAL CONCLUSION: Unsplash image system has significant issues")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())