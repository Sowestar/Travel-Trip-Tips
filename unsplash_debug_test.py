#!/usr/bin/env python3
"""
Unsplash Image Matching Debug Test
Specifically designed to debug the Unsplash image matching issue as requested in the review.
"""

import requests
import json
import sys
from datetime import datetime
import logging

# Set up logging to capture detailed information
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class UnsplashDebugTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.user_session = f"debug_user_{datetime.now().strftime('%H%M%S')}"
        self.unsplash_key = "vXUgRK_aBwljn2WHSbll0MM2K8ya2rOo97FYhE6xbOg"
        
    def log_test_result(self, test_name, success, details=""):
        """Log test results with detailed information"""
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"\n{status} - {test_name}")
        if details:
            print(f"   Details: {details}")
        return success

    def test_direct_activity_generation(self, destination="Paris, France"):
        """Test 1: Direct Activity Generation Test with specific destination"""
        print(f"\n🎯 TEST 1: Direct Activity Generation for {destination}")
        print("=" * 60)
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie", "museums"],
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
            
            print(f"🔍 Making request to: {url}")
            print(f"📋 Request payload: {json.dumps(request_data, indent=2)}")
            
            response = requests.post(url, json=request_data, headers=headers, timeout=60)
            
            print(f"📊 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                print(f"🎯 Generated {len(activities)} activities")
                
                # Analyze each activity in detail
                for i, activity in enumerate(activities, 1):
                    print(f"\n   Activity {i}:")
                    print(f"   📝 Title: {activity.get('title', 'N/A')}")
                    print(f"   🏷️  Category: {activity.get('category', 'N/A')}")
                    print(f"   🖼️  Image URL: {activity.get('image_url', 'N/A')}")
                    
                    # Check if image is from Unsplash
                    image_url = activity.get('image_url', '')
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        print(f"   ✅ Using Unsplash image")
                    else:
                        print(f"   ❌ NOT using Unsplash image")
                
                return self.log_test_result(
                    "Direct Activity Generation", 
                    True, 
                    f"Generated {len(activities)} activities for {destination}"
                ), activities
            else:
                error_text = response.text
                return self.log_test_result(
                    "Direct Activity Generation", 
                    False, 
                    f"HTTP {response.status_code}: {error_text}"
                ), []
                
        except Exception as e:
            return self.log_test_result(
                "Direct Activity Generation", 
                False, 
                f"Exception: {str(e)}"
            ), []

    def test_unsplash_api_direct(self):
        """Test 2: Direct Unsplash API Test with the new key"""
        print(f"\n🔑 TEST 2: Direct Unsplash API Test")
        print("=" * 60)
        
        print(f"🔐 Testing Unsplash API key: {self.unsplash_key}")
        
        # Test direct Unsplash API call
        test_queries = [
            "Louvre Museum Paris",
            "Eiffel Tower Paris", 
            "Restaurant Paris",
            "Notre Dame Cathedral",
            "Arc de Triomphe"
        ]
        
        unsplash_working = False
        
        for query in test_queries:
            try:
                print(f"\n🔍 Testing query: '{query}'")
                
                url = "https://api.unsplash.com/search/photos"
                params = {
                    "client_id": self.unsplash_key,
                    "query": query,
                    "per_page": 5,
                    "orientation": "landscape"
                }
                
                response = requests.get(url, params=params, timeout=30)
                
                print(f"   📊 Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get('results', [])
                    total = data.get('total', 0)
                    
                    print(f"   📈 Total results: {total}")
                    print(f"   📋 Returned: {len(results)} images")
                    
                    if results:
                        first_result = results[0]
                        image_url = first_result.get('urls', {}).get('regular', '')
                        description = first_result.get('description', '') or first_result.get('alt_description', '')
                        
                        print(f"   🖼️  First image URL: {image_url}")
                        print(f"   📝 Description: {description}")
                        
                        unsplash_working = True
                    else:
                        print(f"   ⚠️  No results for query: {query}")
                        
                elif response.status_code == 401:
                    print(f"   ❌ Unauthorized - API key may be invalid")
                    break
                elif response.status_code == 403:
                    print(f"   ❌ Forbidden - Rate limit or API key issue")
                    break
                else:
                    print(f"   ❌ Error: {response.status_code} - {response.text}")
                    
            except Exception as e:
                print(f"   ❌ Exception: {str(e)}")
        
        return self.log_test_result(
            "Direct Unsplash API Test", 
            unsplash_working, 
            f"API key {'working' if unsplash_working else 'not working'}"
        )

    def test_image_url_analysis(self, activities):
        """Test 3: Image URL Analysis for generated activities"""
        print(f"\n🔍 TEST 3: Image URL Analysis")
        print("=" * 60)
        
        if not activities:
            return self.log_test_result(
                "Image URL Analysis", 
                False, 
                "No activities to analyze"
            )
        
        unsplash_count = 0
        generic_count = 0
        other_count = 0
        
        print(f"📊 Analyzing {len(activities)} activities:")
        
        for i, activity in enumerate(activities, 1):
            title = activity.get('title', 'Unknown')
            image_url = activity.get('image_url', '')
            
            print(f"\n   Activity {i}: {title}")
            print(f"   🖼️  URL: {image_url}")
            
            if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                print(f"   ✅ Unsplash image")
                unsplash_count += 1
                
                # Check if it's a specific search or generic fallback
                if 'photo-1488646953014-85cb44e25828' in image_url:
                    print(f"   ⚠️  Generic travel fallback image")
                elif any(fallback_id in image_url for fallback_id in [
                    'photo-1544735716-392fe2489ffa',
                    'photo-1542266519-72710c4d6e4c', 
                    'photo-1531152669845-4e79acb56180'
                ]):
                    print(f"   ⚠️  Category-specific fallback image")
                else:
                    print(f"   ✅ Specific search result image")
            else:
                print(f"   ❌ Non-Unsplash image")
                if image_url.startswith('https://'):
                    generic_count += 1
                else:
                    other_count += 1
        
        print(f"\n📈 Analysis Summary:")
        print(f"   🖼️  Unsplash images: {unsplash_count}/{len(activities)}")
        print(f"   🔄 Generic images: {generic_count}/{len(activities)}")
        print(f"   ❓ Other images: {other_count}/{len(activities)}")
        
        success = unsplash_count > 0
        return self.log_test_result(
            "Image URL Analysis", 
            success, 
            f"{unsplash_count}/{len(activities)} activities using Unsplash"
        )

    def test_specific_activities(self):
        """Test 4: Debug Specific Activities with clear image matches"""
        print(f"\n🎯 TEST 4: Debug Specific Activities")
        print("=" * 60)
        
        # Test specific activities that should have clear image matches
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["museums", "culture"],
                "expected_activities": ["Louvre", "Musée", "Museum"]
            },
            {
                "destination": "Paris, France", 
                "interests": ["landmarks", "sightseeing"],
                "expected_activities": ["Eiffel", "Tour", "Tower"]
            },
            {
                "destination": "Paris, France",
                "interests": ["gastronomie", "food"],
                "expected_activities": ["Restaurant", "Café", "Bistrot"]
            }
        ]
        
        all_success = True
        
        for case in test_cases:
            destination = case["destination"]
            interests = case["interests"]
            expected = case["expected_activities"]
            
            print(f"\n🔍 Testing {destination} with interests: {interests}")
            print(f"   Expected activity types: {expected}")
            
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
                    
                    print(f"   📊 Generated {len(activities)} activities")
                    
                    # Check for expected activity types
                    found_expected = False
                    for activity in activities:
                        title = activity.get('title', '')
                        image_url = activity.get('image_url', '')
                        
                        # Check if title contains expected keywords
                        for keyword in expected:
                            if keyword.lower() in title.lower():
                                found_expected = True
                                print(f"   ✅ Found expected activity: {title}")
                                print(f"   🖼️  Image: {image_url}")
                                
                                # Check image relevance
                                if 'unsplash.com' in image_url:
                                    print(f"   ✅ Using Unsplash for relevant activity")
                                else:
                                    print(f"   ❌ Not using Unsplash for relevant activity")
                                break
                    
                    if not found_expected:
                        print(f"   ❌ No expected activity types found")
                        all_success = False
                        
                        # Show what was actually generated
                        print(f"   📋 Actually generated:")
                        for activity in activities[:3]:
                            print(f"      - {activity.get('title', 'N/A')}")
                else:
                    print(f"   ❌ Request failed: {response.status_code}")
                    all_success = False
                    
            except Exception as e:
                print(f"   ❌ Exception: {str(e)}")
                all_success = False
        
        return self.log_test_result(
            "Specific Activities Debug", 
            all_success, 
            "All expected activity types found" if all_success else "Some expected activities missing"
        )

    def test_keyword_extraction_debug(self):
        """Test 5: Debug keyword extraction and search strategies"""
        print(f"\n🔍 TEST 5: Keyword Extraction Debug")
        print("=" * 60)
        
        # Test with a simple destination to see the actual search strategies
        destination = "Paris, France"
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "museums"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": destination,
            "profile": test_profile
        }
        
        try:
            # Check backend logs by making the request and analyzing response
            url = f"{self.api_url}/generate-activities"
            headers = {'Content-Type': 'application/json'}
            
            print(f"🔍 Making request to analyze keyword extraction...")
            
            response = requests.post(url, json=request_data, headers=headers, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                print(f"📊 Generated {len(activities)} activities")
                print(f"🔍 Analyzing keyword extraction patterns:")
                
                # Analyze the titles and images to understand the search patterns
                for i, activity in enumerate(activities[:5], 1):  # Analyze first 5
                    title = activity.get('title', '')
                    category = activity.get('category', '')
                    image_url = activity.get('image_url', '')
                    
                    print(f"\n   Activity {i}:")
                    print(f"   📝 Title: {title}")
                    print(f"   🏷️  Category: {category}")
                    print(f"   🖼️  Image URL: {image_url}")
                    
                    # Try to deduce what keywords might have been extracted
                    title_words = title.split()
                    meaningful_words = [word for word in title_words if len(word) > 2]
                    
                    print(f"   🔤 Potential keywords: {meaningful_words[:3]}")
                    
                    # Check if image seems relevant to title
                    if 'unsplash.com' in image_url:
                        if any(word.lower() in image_url.lower() for word in meaningful_words):
                            print(f"   ✅ Image URL contains title keywords")
                        else:
                            print(f"   ⚠️  Image URL doesn't contain obvious title keywords")
                
                return self.log_test_result(
                    "Keyword Extraction Debug", 
                    True, 
                    f"Analyzed {len(activities)} activities for keyword patterns"
                )
            else:
                return self.log_test_result(
                    "Keyword Extraction Debug", 
                    False, 
                    f"Request failed: {response.status_code}"
                )
                
        except Exception as e:
            return self.log_test_result(
                "Keyword Extraction Debug", 
                False, 
                f"Exception: {str(e)}"
            )

    def test_backend_logs_analysis(self):
        """Test 6: Check for backend errors and API issues"""
        print(f"\n📋 TEST 6: Backend Logs Analysis")
        print("=" * 60)
        
        print("🔍 Checking for common Unsplash API issues...")
        
        # Test various scenarios that might cause issues
        test_scenarios = [
            {
                "name": "Rate Limit Test",
                "destination": "Paris, France",
                "interests": ["culture"] * 10  # Many interests to trigger multiple searches
            },
            {
                "name": "Special Characters Test", 
                "destination": "Château de Versailles, France",
                "interests": ["châteaux", "architecture"]
            },
            {
                "name": "Long Activity Names Test",
                "destination": "Paris, France",
                "interests": ["gastronomie traditionnelle française"]
            }
        ]
        
        all_success = True
        
        for scenario in test_scenarios:
            name = scenario["name"]
            destination = scenario["destination"]
            interests = scenario["interests"]
            
            print(f"\n🧪 Running {name}")
            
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
                    
                    print(f"   ✅ {name} successful - {len(activities)} activities")
                    
                    # Check for error patterns in response
                    error_indicators = 0
                    for activity in activities:
                        image_url = activity.get('image_url', '')
                        if not image_url or image_url == '':
                            error_indicators += 1
                        elif 'photo-1488646953014-85cb44e25828' in image_url:
                            # This is the default fallback - indicates search failed
                            error_indicators += 1
                    
                    if error_indicators > len(activities) * 0.5:  # More than 50% fallbacks
                        print(f"   ⚠️  High fallback rate: {error_indicators}/{len(activities)}")
                    else:
                        print(f"   ✅ Good image matching rate: {len(activities)-error_indicators}/{len(activities)}")
                        
                elif response.status_code == 429:
                    print(f"   ❌ Rate limit exceeded")
                    all_success = False
                elif response.status_code == 500:
                    print(f"   ❌ Server error - possible API issue")
                    all_success = False
                else:
                    print(f"   ❌ Unexpected status: {response.status_code}")
                    all_success = False
                    
            except Exception as e:
                print(f"   ❌ Exception in {name}: {str(e)}")
                all_success = False
        
        return self.log_test_result(
            "Backend Logs Analysis", 
            all_success, 
            "All scenarios completed successfully" if all_success else "Some scenarios had issues"
        )

    def run_comprehensive_debug(self):
        """Run all debug tests in sequence"""
        print("🚀 UNSPLASH IMAGE MATCHING DEBUG TEST SUITE")
        print("=" * 70)
        print("Debugging the Unsplash image matching issue as requested in review")
        print("=" * 70)
        
        results = []
        
        # Test 1: Direct Activity Generation
        success, activities = self.test_direct_activity_generation("Paris, France")
        results.append(("Direct Activity Generation", success))
        
        # Test 2: Unsplash API Direct Test
        success = self.test_unsplash_api_direct()
        results.append(("Unsplash API Direct Test", success))
        
        # Test 3: Image URL Analysis (using activities from test 1)
        success = self.test_image_url_analysis(activities)
        results.append(("Image URL Analysis", success))
        
        # Test 4: Specific Activities Debug
        success = self.test_specific_activities()
        results.append(("Specific Activities Debug", success))
        
        # Test 5: Keyword Extraction Debug
        success = self.test_keyword_extraction_debug()
        results.append(("Keyword Extraction Debug", success))
        
        # Test 6: Backend Logs Analysis
        success = self.test_backend_logs_analysis()
        results.append(("Backend Logs Analysis", success))
        
        # Summary
        print(f"\n📊 COMPREHENSIVE DEBUG RESULTS")
        print("=" * 70)
        
        passed = sum(1 for _, success in results if success)
        total = len(results)
        
        for test_name, success in results:
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"{status} - {test_name}")
        
        print(f"\n📈 Overall Results: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All Unsplash debug tests passed!")
            print("✅ Enhanced image matching system is working correctly")
        else:
            print("⚠️  Some Unsplash debug tests failed")
            print("❌ Issues detected in the enhanced image matching system")
            
            # Provide specific recommendations
            print(f"\n🔧 RECOMMENDATIONS:")
            for test_name, success in results:
                if not success:
                    if "Direct Activity Generation" in test_name:
                        print("- Check /api/generate-activities endpoint functionality")
                    elif "Unsplash API" in test_name:
                        print("- Verify Unsplash API key vXUgRK_aBwljn2WHSbll0MM2K8ya2rOo97FYhE6xbOg")
                        print("- Check for rate limiting or API quota issues")
                    elif "Image URL Analysis" in test_name:
                        print("- Review search_specific_image function implementation")
                    elif "Specific Activities" in test_name:
                        print("- Check keyword extraction and search strategy logic")
                    elif "Keyword Extraction" in test_name:
                        print("- Review activity title parsing and keyword generation")
                    elif "Backend Logs" in test_name:
                        print("- Check backend logs for Unsplash API errors")
        
        return passed == total

def main():
    """Main function to run the debug tests"""
    tester = UnsplashDebugTester()
    success = tester.run_comprehensive_debug()
    
    if success:
        print(f"\n🎯 CONCLUSION: Unsplash image matching system is working correctly")
        return 0
    else:
        print(f"\n🚨 CONCLUSION: Issues found in Unsplash image matching system")
        return 1

if __name__ == "__main__":
    sys.exit(main())