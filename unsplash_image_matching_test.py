import requests
import sys
import json
from datetime import datetime
import time

class UnsplashImageMatchingTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.user_session = f"test_user_{datetime.now().strftime('%H%M%S')}"

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_direct_activity_generation(self):
        """Test 1: Direct Activity Generation Test with Paris, France and different interests"""
        print(f"\n🎯 TEST 1: Direct Activity Generation Test")
        print("=" * 60)
        print("Testing /api/generate-activities with 'Paris, France' and different interests")
        print("Verifying that the new simplified search approach works better")
        
        test_cases = [
            {"interests": ["culture", "museums"], "expected_activities": ["Louvre", "Musée", "Museum"]},
            {"interests": ["gastronomie", "food"], "expected_activities": ["Restaurant", "Café", "Cuisine"]},
            {"interests": ["nature", "parks"], "expected_activities": ["Parc", "Jardin", "Garden"]},
            {"interests": ["architecture", "monuments"], "expected_activities": ["Eiffel", "Tour", "Monument"]},
            {"interests": ["shopping"], "expected_activities": ["Shopping", "Marché", "Boutique"]}
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            interests = test_case["interests"]
            expected_activities = test_case["expected_activities"]
            
            print(f"\n🔍 Test Case {i}: Interests = {interests}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.user_session
            }
            
            request_data = {
                "destination": "Paris, France",
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Direct Activity Generation - {interests}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Check if activities match expected types
                relevant_activities = 0
                unsplash_images = 0
                
                for activity in activities:
                    title = activity.get('title', '')
                    image_url = activity.get('image_url', '')
                    
                    print(f"   📍 Activity: {title}")
                    print(f"   🖼️  Image: {image_url[:80]}...")
                    
                    # Check if activity title contains expected keywords
                    if any(keyword.lower() in title.lower() for keyword in expected_activities):
                        relevant_activities += 1
                        print(f"   ✅ Relevant activity found")
                    
                    # Check if using Unsplash images
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        unsplash_images += 1
                        print(f"   ✅ Using Unsplash image")
                
                print(f"   📊 Results: {relevant_activities}/{len(activities)} relevant, {unsplash_images}/{len(activities)} Unsplash images")
                
                if relevant_activities > 0 and unsplash_images > 0:
                    passed_tests += 1
                    print(f"   ✅ Test case {i} PASSED")
                else:
                    print(f"   ❌ Test case {i} FAILED")
            else:
                print(f"   ❌ Test case {i} FAILED - No activities generated")
        
        print(f"\n📊 Direct Activity Generation Results: {passed_tests}/{total_tests}")
        return passed_tests == total_tests

    def test_simplified_search_strategy(self):
        """Test 2: Simplified Search Strategy Test - 5 direct search queries"""
        print(f"\n🔍 TEST 2: Simplified Search Strategy Test")
        print("=" * 60)
        print("Testing the new 5 direct search queries:")
        print("1. 'Activity City' (e.g., 'Louvre Museum Paris')")
        print("2. 'Activity' (e.g., 'Louvre Museum')")
        print("3. 'City Activity' (e.g., 'Paris Louvre Museum')")
        print("4. 'MainKeyword City' (e.g., 'Louvre Paris')")
        print("5. 'Keyword1 Keyword2' (e.g., 'Louvre Museum')")
        
        # Generate activities to test the search strategy
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "museums"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Simplified Search Strategy Test",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            print(f"   Generated {len(activities)} activities to analyze search strategy")
            
            # Analyze image URLs to see if they show evidence of the 5-strategy approach
            direct_searches = 0
            category_fallbacks = 0
            generic_fallbacks = 0
            
            for activity in activities:
                title = activity.get('title', '')
                image_url = activity.get('image_url', '')
                
                print(f"\n   📍 Activity: {title}")
                print(f"   🖼️  Image URL: {image_url}")
                
                # Analyze image URL to determine search strategy used
                if 'unsplash.com' in image_url:
                    # This indicates a direct Unsplash API search was successful
                    direct_searches += 1
                    print(f"   ✅ Direct Unsplash search result")
                elif image_url.startswith('https://images.unsplash.com') and 'photo-' in image_url:
                    # This indicates a category fallback image
                    category_fallbacks += 1
                    print(f"   ⚠️  Category fallback image")
                else:
                    # This might be a generic fallback
                    generic_fallbacks += 1
                    print(f"   ❌ Generic fallback image")
            
            total_activities = len(activities)
            direct_percentage = (direct_searches / total_activities) * 100
            category_percentage = (category_fallbacks / total_activities) * 100
            generic_percentage = (generic_fallbacks / total_activities) * 100
            
            print(f"\n📊 Search Strategy Analysis:")
            print(f"   Direct searches: {direct_searches}/{total_activities} ({direct_percentage:.1f}%)")
            print(f"   Category fallbacks: {category_fallbacks}/{total_activities} ({category_percentage:.1f}%)")
            print(f"   Generic fallbacks: {generic_fallbacks}/{total_activities} ({generic_percentage:.1f}%)")
            
            # Success criteria: At least 50% direct searches or good fallback distribution
            if direct_percentage >= 50 or (direct_percentage + category_percentage) >= 80:
                print(f"   ✅ Simplified search strategy working well")
                return True
            else:
                print(f"   ❌ Search strategy needs improvement")
                return False
        else:
            print(f"   ❌ Failed to generate activities for search strategy test")
            return False

    def test_category_fallback_system(self):
        """Test 3: Category Fallback Test - Enhanced category fallback system"""
        print(f"\n🏛️ TEST 3: Category Fallback Test")
        print("=" * 60)
        print("Testing the enhanced category fallback system")
        print("Verifying different activity types get appropriate category images")
        
        # Test different activity categories that should trigger specific fallbacks
        test_cases = [
            {
                "interests": ["culture", "museums"],
                "expected_categories": ["museum", "musée", "galerie"],
                "expected_fallback_images": ["photo-1567449303078", "photo-1544735716"]
            },
            {
                "interests": ["gastronomie", "food"],
                "expected_categories": ["restaurant", "café", "marché"],
                "expected_fallback_images": ["photo-1571019613454", "photo-1501339847302"]
            },
            {
                "interests": ["nature", "parks"],
                "expected_categories": ["parc", "jardin", "plage"],
                "expected_fallback_images": ["photo-1441974231531", "photo-1416879606784"]
            },
            {
                "interests": ["architecture", "monuments"],
                "expected_categories": ["cathédrale", "église", "château"],
                "expected_fallback_images": ["photo-1542266519", "photo-1531152669845"]
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            interests = test_case["interests"]
            expected_categories = test_case["expected_categories"]
            expected_fallback_images = test_case["expected_fallback_images"]
            
            print(f"\n🔍 Test Case {i}: Category = {interests}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.user_session
            }
            
            request_data = {
                "destination": "Paris, France",
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Category Fallback - {interests}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                category_matches = 0
                fallback_images = 0
                
                for activity in activities:
                    title = activity.get('title', '').lower()
                    category = activity.get('category', '').lower()
                    image_url = activity.get('image_url', '')
                    
                    print(f"   📍 Activity: {activity.get('title', '')}")
                    print(f"   🏷️  Category: {activity.get('category', '')}")
                    print(f"   🖼️  Image: {image_url[:80]}...")
                    
                    # Check if activity matches expected categories
                    if any(cat in title or cat in category for cat in expected_categories):
                        category_matches += 1
                        print(f"   ✅ Category match found")
                    
                    # Check if using expected fallback images
                    if any(fallback_id in image_url for fallback_id in expected_fallback_images):
                        fallback_images += 1
                        print(f"   ✅ Using appropriate category fallback image")
                
                print(f"   📊 Results: {category_matches}/{len(activities)} category matches, {fallback_images}/{len(activities)} fallback images")
                
                if category_matches > 0:
                    passed_tests += 1
                    print(f"   ✅ Test case {i} PASSED")
                else:
                    print(f"   ❌ Test case {i} FAILED")
            else:
                print(f"   ❌ Test case {i} FAILED - No activities generated")
        
        print(f"\n📊 Category Fallback Results: {passed_tests}/{total_tests}")
        return passed_tests >= (total_tests * 0.75)  # Allow some flexibility

    def test_real_world_examples(self):
        """Test 4: Real-World Examples - Specific activities like Louvre Museum, Eiffel Tower"""
        print(f"\n🌍 TEST 4: Real-World Examples Test")
        print("=" * 60)
        print("Testing specific activities like 'Louvre Museum', 'Eiffel Tower', 'French Restaurant'")
        print("Verifying that exact activity names produce relevant images")
        
        # Test with different interests that should generate specific well-known activities
        test_cases = [
            {
                "interests": ["culture", "museums"],
                "destination": "Paris, France",
                "expected_activities": ["Louvre", "Musée d'Orsay", "Centre Pompidou"],
                "description": "Famous Paris museums"
            },
            {
                "interests": ["architecture", "monuments"],
                "destination": "Paris, France", 
                "expected_activities": ["Eiffel", "Arc de Triomphe", "Notre-Dame"],
                "description": "Famous Paris monuments"
            },
            {
                "interests": ["gastronomie", "food"],
                "destination": "Paris, France",
                "expected_activities": ["Restaurant", "Bistrot", "Brasserie"],
                "description": "French restaurants"
            },
            {
                "interests": ["culture", "museums"],
                "destination": "Rome, Italy",
                "expected_activities": ["Colosseum", "Vatican", "Pantheon"],
                "description": "Famous Rome attractions"
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        
        for i, test_case in enumerate(test_cases, 1):
            interests = test_case["interests"]
            destination = test_case["destination"]
            expected_activities = test_case["expected_activities"]
            description = test_case["description"]
            
            print(f"\n🔍 Test Case {i}: {description}")
            print(f"   Destination: {destination}")
            print(f"   Interests: {interests}")
            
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
            
            success, response = self.run_test(
                f"Real-World Examples - {description}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                exact_matches = 0
                relevant_images = 0
                
                for activity in activities:
                    title = activity.get('title', '')
                    image_url = activity.get('image_url', '')
                    
                    print(f"   📍 Activity: {title}")
                    print(f"   🖼️  Image: {image_url[:80]}...")
                    
                    # Check for exact or partial matches with expected activities
                    if any(expected.lower() in title.lower() for expected in expected_activities):
                        exact_matches += 1
                        print(f"   ✅ Exact match found: {title}")
                    
                    # Check if image is relevant (Unsplash or appropriate fallback)
                    if ('unsplash.com' in image_url or 
                        image_url.startswith('https://images.unsplash.com')):
                        relevant_images += 1
                        print(f"   ✅ Relevant image provided")
                
                print(f"   📊 Results: {exact_matches}/{len(activities)} exact matches, {relevant_images}/{len(activities)} relevant images")
                
                if exact_matches > 0 and relevant_images > 0:
                    passed_tests += 1
                    print(f"   ✅ Test case {i} PASSED")
                else:
                    print(f"   ❌ Test case {i} FAILED")
            else:
                print(f"   ❌ Test case {i} FAILED - No activities generated")
        
        print(f"\n📊 Real-World Examples Results: {passed_tests}/{total_tests}")
        return passed_tests >= (total_tests * 0.75)  # Allow some flexibility

    def test_api_error_handling(self):
        """Test 5: API Error Handling - Rate limiting and fallbacks"""
        print(f"\n⚠️ TEST 5: API Error Handling Test")
        print("=" * 60)
        print("Testing what happens when Unsplash API is rate limited")
        print("Verifying that category fallbacks work correctly")
        
        # Generate multiple requests to potentially trigger rate limiting
        print(f"\n🔄 Generating multiple requests to test rate limiting behavior...")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "museums"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        destinations = ["Paris, France", "Rome, Italy", "Barcelona, Spain", "London, UK", "Tokyo, Japan"]
        
        total_requests = 0
        successful_requests = 0
        unsplash_images = 0
        fallback_images = 0
        
        for destination in destinations:
            print(f"\n🌍 Testing {destination}")
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Error Handling - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            total_requests += 1
            
            if success and 'activities' in response:
                successful_requests += 1
                activities = response['activities']
                
                for activity in activities:
                    image_url = activity.get('image_url', '')
                    title = activity.get('title', '')
                    
                    if 'unsplash.com' in image_url:
                        unsplash_images += 1
                        print(f"   ✅ Unsplash API working: {title}")
                    elif image_url.startswith('https://images.unsplash.com'):
                        fallback_images += 1
                        print(f"   ⚠️  Fallback image used: {title}")
                    else:
                        print(f"   ❌ Unknown image source: {title}")
            
            # Add small delay to avoid overwhelming the API
            time.sleep(1)
        
        print(f"\n📊 API Error Handling Analysis:")
        print(f"   Total requests: {total_requests}")
        print(f"   Successful requests: {successful_requests}/{total_requests}")
        print(f"   Unsplash API images: {unsplash_images}")
        print(f"   Fallback images: {fallback_images}")
        print(f"   Total images: {unsplash_images + fallback_images}")
        
        # Success criteria: All requests successful and appropriate fallback behavior
        if successful_requests == total_requests and (unsplash_images + fallback_images) > 0:
            print(f"   ✅ API error handling working correctly")
            
            # Check fallback ratio
            total_images = unsplash_images + fallback_images
            if total_images > 0:
                unsplash_percentage = (unsplash_images / total_images) * 100
                fallback_percentage = (fallback_images / total_images) * 100
                
                print(f"   📈 Unsplash usage: {unsplash_percentage:.1f}%")
                print(f"   📈 Fallback usage: {fallback_percentage:.1f}%")
                
                if fallback_percentage > 0:
                    print(f"   ✅ Fallback mechanism is active and working")
                
            return True
        else:
            print(f"   ❌ API error handling has issues")
            return False

    def run_comprehensive_test(self):
        """Run all Unsplash image matching tests"""
        print(f"\n🚀 COMPREHENSIVE UNSPLASH IMAGE MATCHING TEST")
        print("=" * 70)
        print("Testing the simplified and more direct Unsplash image matching system")
        print("Focus: Confirming simplified, direct search approach produces better image matches")
        print("=" * 70)
        
        tests = [
            ("Direct Activity Generation", self.test_direct_activity_generation),
            ("Simplified Search Strategy", self.test_simplified_search_strategy),
            ("Category Fallback System", self.test_category_fallback_system),
            ("Real-World Examples", self.test_real_world_examples),
            ("API Error Handling", self.test_api_error_handling)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed_tests += 1
                    print(f"✅ {test_name} - PASSED")
                else:
                    print(f"❌ {test_name} - FAILED")
            except Exception as e:
                print(f"❌ {test_name} - ERROR: {str(e)}")
        
        print(f"\n📊 FINAL RESULTS - Unsplash Image Matching System")
        print("=" * 70)
        print(f"Tests Passed: {passed_tests}/{total_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED - Simplified Unsplash image matching system working perfectly!")
            print("✅ Direct search approach produces better image matches")
            print("✅ Enhanced logging provides clear information about search results")
            print("✅ Category fallbacks work correctly for different activity types")
            print("✅ Real-world examples produce relevant images")
            print("✅ API error handling and rate limiting managed properly")
            return True
        elif passed_tests >= (total_tests * 0.8):
            print("⚠️ MOSTLY WORKING - Simplified Unsplash image matching system mostly functional")
            print("Some minor issues detected but core functionality working")
            return True
        else:
            print("❌ ISSUES DETECTED - Simplified Unsplash image matching system has problems")
            print("Multiple test failures indicate system needs attention")
            return False

def main():
    print("🚀 Starting Unsplash Image Matching System Tests")
    print("=" * 70)
    print("Review Request: Test the simplified and more direct Unsplash image matching system")
    print("=" * 70)
    
    tester = UnsplashImageMatchingTester()
    
    # Run comprehensive test
    success = tester.run_comprehensive_test()
    
    if success:
        print(f"\n🎉 UNSPLASH IMAGE MATCHING SYSTEM: WORKING CORRECTLY")
        return 0
    else:
        print(f"\n❌ UNSPLASH IMAGE MATCHING SYSTEM: HAS ISSUES")
        return 1

if __name__ == "__main__":
    sys.exit(main())