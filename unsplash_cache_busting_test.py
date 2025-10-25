#!/usr/bin/env python3
"""
Unsplash Image Matching System Test with Forced New Search and Cache-Busting
Testing the final implementation as requested in the review.
"""

import requests
import json
import time
import re
from datetime import datetime
from urllib.parse import urlparse, parse_qs

class UnsplashCacheBustingTester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.user_session = f"test_cache_busting_{datetime.now().strftime('%H%M%S')}"
        
    def log_test(self, test_name, success, details=""):
        """Log test results with emoji indicators"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {test_name}")
            if details:
                print(f"   {details}")
        else:
            print(f"❌ {test_name}")
            if details:
                print(f"   {details}")
        return success
    
    def make_request(self, endpoint, method="GET", data=None, params=None):
        """Make API request with error handling"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            
            if response.status_code == 200:
                return True, response.json()
            else:
                return False, {"error": f"Status {response.status_code}", "text": response.text}
                
        except Exception as e:
            return False, {"error": str(e)}
    
    def test_forced_new_image_search(self):
        """Test 1: Forced New Image Search Test"""
        print(f"\n🔍 TEST 1: Forced New Image Search Test")
        print("=" * 60)
        print("Testing /api/generate-activities with 'Paris, France' to verify forced new image searches")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie", "nature"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        print(f"📍 Testing destination: Paris, France")
        print(f"👥 Profile: {test_profile['travelers_count']} travelers, interests: {test_profile['interests']}")
        
        success, response = self.make_request("generate-activities", "POST", request_data)
        
        if not success:
            return self.log_test("Forced New Image Search", False, f"API request failed: {response}")
        
        if 'activities' not in response:
            return self.log_test("Forced New Image Search", False, "No activities in response")
        
        activities = response['activities']
        if len(activities) == 0:
            return self.log_test("Forced New Image Search", False, "No activities generated")
        
        print(f"\n📊 Generated {len(activities)} activities:")
        
        forced_search_indicators = 0
        unsplash_images = 0
        
        for i, activity in enumerate(activities, 1):
            title = activity.get('title', 'Unknown')
            image_url = activity.get('image_url', '')
            category = activity.get('category', 'Unknown')
            
            print(f"\n{i}. {title}")
            print(f"   Category: {category}")
            print(f"   Image URL: {image_url}")
            
            # Check if image is from Unsplash
            if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                unsplash_images += 1
                print(f"   ✅ Using Unsplash image")
                
                # Check for cache-busting parameter
                if '?v=' in image_url or '&v=' in image_url:
                    forced_search_indicators += 1
                    print(f"   ✅ Cache-busting parameter detected")
                else:
                    print(f"   ⚠️  No cache-busting parameter found")
            else:
                print(f"   ⚠️  Not using Unsplash image")
        
        # Test results
        success_criteria = [
            (len(activities) >= 3, f"Generated {len(activities)} activities (expected ≥3)"),
            (unsplash_images >= len(activities) * 0.8, f"{unsplash_images}/{len(activities)} activities use Unsplash images"),
            (forced_search_indicators >= len(activities) * 0.8, f"{forced_search_indicators}/{len(activities)} activities have cache-busting")
        ]
        
        all_passed = all(criteria[0] for criteria in success_criteria)
        details = " | ".join([criteria[1] for criteria in success_criteria])
        
        return self.log_test("Forced New Image Search", all_passed, details)
    
    def test_image_url_cache_busting_verification(self):
        """Test 2: Image URL Cache-Busting Verification"""
        print(f"\n🔄 TEST 2: Image URL Cache-Busting Verification")
        print("=" * 60)
        print("Verifying that all returned image URLs contain cache-busting parameters")
        
        # Make multiple requests to test timestamp uniqueness
        destinations = ["Paris, France", "Rome, Italy", "Barcelona, Spain"]
        all_timestamps = []
        cache_busting_count = 0
        total_images = 0
        
        for destination in destinations:
            print(f"\n📍 Testing {destination}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": f"{self.user_session}_{destination.replace(' ', '_')}"
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.make_request("generate-activities", "POST", request_data)
            
            if not success or 'activities' not in response:
                print(f"   ❌ Failed to get activities for {destination}")
                continue
            
            activities = response['activities']
            
            for activity in activities:
                image_url = activity.get('image_url', '')
                total_images += 1
                
                # Parse URL to check for cache-busting parameters
                parsed_url = urlparse(image_url)
                query_params = parse_qs(parsed_url.query)
                
                if 'v' in query_params:
                    timestamp = query_params['v'][0]
                    all_timestamps.append(timestamp)
                    cache_busting_count += 1
                    print(f"   ✅ Cache-busting timestamp: {timestamp}")
                else:
                    print(f"   ❌ No cache-busting parameter in: {image_url}")
        
        # Check timestamp uniqueness
        unique_timestamps = len(set(all_timestamps))
        timestamp_uniqueness = unique_timestamps == len(all_timestamps) if all_timestamps else False
        
        success_criteria = [
            (cache_busting_count >= total_images * 0.9, f"{cache_busting_count}/{total_images} images have cache-busting"),
            (timestamp_uniqueness, f"{unique_timestamps}/{len(all_timestamps)} timestamps are unique"),
            (len(all_timestamps) > 0, f"Found {len(all_timestamps)} cache-busting parameters")
        ]
        
        all_passed = all(criteria[0] for criteria in success_criteria)
        details = " | ".join([criteria[1] for criteria in success_criteria])
        
        return self.log_test("Image URL Cache-Busting Verification", all_passed, details)
    
    def test_ai_image_url_removal(self):
        """Test 3: AI Image URL Removal Test"""
        print(f"\n🤖 TEST 3: AI Image URL Removal Test")
        print("=" * 60)
        print("Testing that AI-provided image URLs are properly removed and Unsplash search is forced")
        
        # This test verifies the backend logic by checking that all images come from Unsplash
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.make_request("generate-activities", "POST", request_data)
        
        if not success:
            return self.log_test("AI Image URL Removal", False, f"API request failed: {response}")
        
        if 'activities' not in response:
            return self.log_test("AI Image URL Removal", False, "No activities in response")
        
        activities = response['activities']
        unsplash_only_count = 0
        non_ai_sources = 0
        
        print(f"\n📊 Analyzing {len(activities)} activities for image sources:")
        
        for i, activity in enumerate(activities, 1):
            title = activity.get('title', 'Unknown')
            image_url = activity.get('image_url', '')
            
            print(f"\n{i}. {title}")
            print(f"   Image URL: {image_url}")
            
            # Check if image is from Unsplash (not AI-generated)
            if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                unsplash_only_count += 1
                non_ai_sources += 1
                print(f"   ✅ Unsplash image (AI URL removed successfully)")
            elif image_url.startswith('https://') and 'openai' not in image_url and 'ai-generated' not in image_url:
                non_ai_sources += 1
                print(f"   ✅ Non-AI image source")
            else:
                print(f"   ❌ Potentially AI-generated or invalid image")
        
        success_criteria = [
            (non_ai_sources == len(activities), f"{non_ai_sources}/{len(activities)} activities use non-AI images"),
            (unsplash_only_count >= len(activities) * 0.8, f"{unsplash_only_count}/{len(activities)} activities use Unsplash"),
            (len(activities) > 0, f"Generated {len(activities)} activities")
        ]
        
        all_passed = all(criteria[0] for criteria in success_criteria)
        details = " | ".join([criteria[1] for criteria in success_criteria])
        
        return self.log_test("AI Image URL Removal", all_passed, details)
    
    def test_final_image_matching(self):
        """Test 4: Final Image Matching Test"""
        print(f"\n🎯 TEST 4: Final Image Matching Test")
        print("=" * 60)
        print("Testing diverse activities get relevant Unsplash images with unique timestamps")
        
        # Test different activity types
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["culture", "museums"],
                "expected_activities": ["Louvre", "Musée", "Museum"]
            },
            {
                "destination": "Paris, France", 
                "interests": ["gastronomie", "food"],
                "expected_activities": ["Restaurant", "Café", "Marché"]
            },
            {
                "destination": "Paris, France",
                "interests": ["nature", "parks"],
                "expected_activities": ["Parc", "Jardin", "Park"]
            }
        ]
        
        relevant_matches = 0
        total_activities = 0
        unique_images = set()
        
        for test_case in test_cases:
            destination = test_case["destination"]
            interests = test_case["interests"]
            expected_keywords = test_case["expected_activities"]
            
            print(f"\n📍 Testing {destination} with interests: {interests}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": f"{self.user_session}_{interests[0]}"
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.make_request("generate-activities", "POST", request_data)
            
            if not success or 'activities' not in response:
                print(f"   ❌ Failed to get activities")
                continue
            
            activities = response['activities']
            
            for activity in activities:
                title = activity.get('title', '')
                image_url = activity.get('image_url', '')
                total_activities += 1
                unique_images.add(image_url)
                
                # Check if activity title matches expected keywords
                title_matches = any(keyword.lower() in title.lower() for keyword in expected_keywords)
                
                if title_matches:
                    relevant_matches += 1
                    print(f"   ✅ Relevant: {title}")
                else:
                    print(f"   📝 Activity: {title}")
                
                # Check image URL has timestamp
                if '?v=' in image_url or '&v=' in image_url:
                    print(f"   ✅ Unique timestamp in image URL")
                else:
                    print(f"   ⚠️  No timestamp in image URL")
        
        # Calculate success metrics
        relevance_rate = (relevant_matches / total_activities) if total_activities > 0 else 0
        uniqueness_rate = (len(unique_images) / total_activities) if total_activities > 0 else 0
        
        success_criteria = [
            (total_activities >= 6, f"Generated {total_activities} total activities"),
            (relevance_rate >= 0.5, f"{relevant_matches}/{total_activities} activities are relevant ({relevance_rate:.1%})"),
            (uniqueness_rate >= 0.8, f"{len(unique_images)}/{total_activities} unique images ({uniqueness_rate:.1%})")
        ]
        
        all_passed = all(criteria[0] for criteria in success_criteria)
        details = " | ".join([criteria[1] for criteria in success_criteria])
        
        return self.log_test("Final Image Matching", all_passed, details)
    
    def test_complete_pipeline(self):
        """Test 5: Complete Pipeline Test"""
        print(f"\n🔄 TEST 5: Complete Pipeline Test")
        print("=" * 60)
        print("Testing full pipeline from activity generation to final image URLs with enhanced logging")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie", "nature"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        print(f"🚀 Starting complete pipeline test...")
        print(f"📍 Destination: Paris, France")
        print(f"👥 Profile: {test_profile}")
        
        # Measure response time
        start_time = time.time()
        success, response = self.make_request("generate-activities", "POST", request_data)
        end_time = time.time()
        response_time = end_time - start_time
        
        if not success:
            return self.log_test("Complete Pipeline", False, f"Pipeline failed: {response}")
        
        if 'activities' not in response:
            return self.log_test("Complete Pipeline", False, "No activities in pipeline response")
        
        activities = response['activities']
        
        # Analyze pipeline results
        pipeline_metrics = {
            "activities_generated": len(activities),
            "response_time": response_time,
            "unsplash_images": 0,
            "cache_busted_images": 0,
            "valid_coordinates": 0,
            "complete_activities": 0
        }
        
        print(f"\n📊 Pipeline Results Analysis:")
        print(f"   Response time: {response_time:.2f} seconds")
        print(f"   Activities generated: {len(activities)}")
        
        for i, activity in enumerate(activities, 1):
            title = activity.get('title', '')
            description = activity.get('description', '')
            image_url = activity.get('image_url', '')
            coordinates = activity.get('coordinates', [])
            category = activity.get('category', '')
            
            print(f"\n   Activity {i}: {title}")
            print(f"   Description: {description}")
            print(f"   Category: {category}")
            print(f"   Coordinates: {coordinates}")
            print(f"   Image: {image_url[:80]}...")
            
            # Check Unsplash usage
            if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                pipeline_metrics["unsplash_images"] += 1
                print(f"   ✅ Unsplash image")
            
            # Check cache-busting
            if '?v=' in image_url or '&v=' in image_url:
                pipeline_metrics["cache_busted_images"] += 1
                print(f"   ✅ Cache-busting parameter")
            
            # Check coordinates
            if isinstance(coordinates, list) and len(coordinates) == 2:
                pipeline_metrics["valid_coordinates"] += 1
                print(f"   ✅ Valid coordinates")
            
            # Check completeness
            if all([title, description, image_url, coordinates, category]):
                pipeline_metrics["complete_activities"] += 1
                print(f"   ✅ Complete activity data")
        
        # Evaluate pipeline success
        success_criteria = [
            (pipeline_metrics["activities_generated"] >= 3, f"Generated {pipeline_metrics['activities_generated']} activities"),
            (pipeline_metrics["response_time"] < 30, f"Response time {pipeline_metrics['response_time']:.1f}s < 30s"),
            (pipeline_metrics["unsplash_images"] >= pipeline_metrics["activities_generated"] * 0.8, f"{pipeline_metrics['unsplash_images']}/{pipeline_metrics['activities_generated']} Unsplash images"),
            (pipeline_metrics["cache_busted_images"] >= pipeline_metrics["activities_generated"] * 0.8, f"{pipeline_metrics['cache_busted_images']}/{pipeline_metrics['activities_generated']} cache-busted"),
            (pipeline_metrics["complete_activities"] == pipeline_metrics["activities_generated"], f"{pipeline_metrics['complete_activities']}/{pipeline_metrics['activities_generated']} complete activities")
        ]
        
        all_passed = all(criteria[0] for criteria in success_criteria)
        details = " | ".join([criteria[1] for criteria in success_criteria])
        
        return self.log_test("Complete Pipeline", all_passed, details)
    
    def run_all_tests(self):
        """Run all Unsplash cache-busting tests"""
        print("🚀 UNSPLASH IMAGE MATCHING SYSTEM - FORCED NEW SEARCH & CACHE-BUSTING TESTS")
        print("=" * 80)
        print("Testing the final implementation with forced new search and cache-busting")
        print("=" * 80)
        
        # Run all tests
        tests = [
            ("Forced New Image Search Test", self.test_forced_new_image_search),
            ("Image URL Cache-Busting Verification", self.test_image_url_cache_busting_verification),
            ("AI Image URL Removal Test", self.test_ai_image_url_removal),
            ("Final Image Matching Test", self.test_final_image_matching),
            ("Complete Pipeline Test", self.test_complete_pipeline)
        ]
        
        print(f"\n📋 Running {len(tests)} comprehensive tests...")
        
        for test_name, test_func in tests:
            try:
                test_func()
            except Exception as e:
                self.log_test(test_name, False, f"Test error: {str(e)}")
        
        # Final results
        print(f"\n📊 FINAL TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL TESTS PASSED - Unsplash image matching with forced new search and cache-busting is working correctly!")
            return True
        else:
            print(f"❌ {self.tests_run - self.tests_passed} tests failed - Some issues detected with the implementation")
            return False

def main():
    """Main test execution"""
    tester = UnsplashCacheBustingTester()
    return tester.run_all_tests()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)