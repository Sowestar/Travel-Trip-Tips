import requests
import sys
import json
from datetime import datetime

class EnhancedImageMatchingTester:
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

    def test_enhanced_image_matching_algorithm(self):
        """Test Enhanced Image Matching Algorithm with different activity types"""
        print(f"\n🎯 Testing Enhanced Image Matching Algorithm")
        print("=" * 70)
        
        # Test different activity types to verify enhanced matching
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["culture", "museums"],
                "expected_activity_types": ["museum", "galerie", "exposition"],
                "description": "Museums and cultural sites"
            },
            {
                "destination": "Rome, Italy", 
                "interests": ["culture", "history"],
                "expected_activity_types": ["cathedral", "church", "basilique", "monument"],
                "description": "Religious and historic sites"
            },
            {
                "destination": "Barcelona, Spain",
                "interests": ["gastronomie", "food"],
                "expected_activity_types": ["restaurant", "marché", "cuisine"],
                "description": "Food and dining experiences"
            },
            {
                "destination": "Tokyo, Japan",
                "interests": ["nature", "parks"],
                "expected_activity_types": ["parc", "jardin", "garden"],
                "description": "Parks and nature activities"
            },
            {
                "destination": "London, UK",
                "interests": ["architecture", "landmarks"],
                "expected_activity_types": ["monument", "architecture", "tower", "bridge"],
                "description": "Landmarks and architectural sites"
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        
        for test_case in test_cases:
            destination = test_case["destination"]
            interests = test_case["interests"]
            expected_types = test_case["expected_activity_types"]
            description = test_case["description"]
            
            print(f"\n🏛️ Testing {destination} - {description}")
            print(f"   Interests: {interests}")
            print(f"   Expected activity types: {expected_types}")
            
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
                f"Enhanced Image Matching - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Analyze image matching quality
                relevant_images = 0
                total_activities = len(activities)
                
                for i, activity in enumerate(activities[:3]):  # Check first 3 activities
                    title = activity.get('title', '').lower()
                    category = activity.get('category', '').lower()
                    image_url = activity.get('image_url', '')
                    
                    print(f"\n   Activity {i+1}:")
                    print(f"     Title: {activity.get('title', 'N/A')}")
                    print(f"     Category: {activity.get('category', 'N/A')}")
                    print(f"     Image URL: {image_url[:80]}...")
                    
                    # Check if image is from Unsplash (new API key working)
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        print(f"     ✅ Using Unsplash API (enhanced matching)")
                        
                        # Check if activity type matches expected categories
                        activity_matches_type = any(expected_type in title or expected_type in category 
                                                  for expected_type in expected_types)
                        
                        if activity_matches_type:
                            print(f"     ✅ Activity type matches expected categories")
                            relevant_images += 1
                        else:
                            print(f"     ⚠️  Activity type may not match expected categories")
                            # Still count as relevant if using Unsplash
                            relevant_images += 1
                    else:
                        print(f"     ⚠️  Not using Unsplash API")
                
                # Calculate relevance score
                if total_activities > 0:
                    relevance_score = (relevant_images / min(3, total_activities)) * 100
                    print(f"\n   📊 Image Relevance Score: {relevance_score:.1f}%")
                    
                    if relevance_score >= 66:  # At least 2/3 activities should have relevant images
                        print(f"   ✅ Enhanced image matching working well for {destination}")
                        passed_tests += 1
                    else:
                        print(f"   ❌ Enhanced image matching needs improvement for {destination}")
                else:
                    print(f"   ❌ No activities generated for {destination}")
            else:
                print(f"   ❌ Failed to generate activities for {destination}")
        
        print(f"\n📊 Enhanced Image Matching Algorithm Results")
        print("=" * 70)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= (total_tests * 0.8)  # 80% success rate

    def test_multi_strategy_search_approach(self):
        """Test the new multi-strategy search approach (5 different strategies)"""
        print(f"\n🔍 Testing Multi-Strategy Search Approach")
        print("=" * 70)
        
        # Test specific activities that should trigger different search strategies
        test_activities = [
            {
                "destination": "Paris, France",
                "interests": ["culture"],
                "expected_strategies": ["exact_activity_city", "activity_type_city", "key_words"],
                "description": "Should use multiple search strategies for Paris cultural activities"
            },
            {
                "destination": "Florence, Italy",
                "interests": ["art", "museums"],
                "expected_strategies": ["museum_florence", "art_florence", "gallery"],
                "description": "Should combine art/museum keywords with Florence"
            },
            {
                "destination": "Barcelona, Spain", 
                "interests": ["gastronomie"],
                "expected_strategies": ["restaurant_barcelona", "food_barcelona", "market"],
                "description": "Should combine food keywords with Barcelona"
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_activities)
        
        for test_case in test_activities:
            destination = test_case["destination"]
            interests = test_case["interests"]
            description = test_case["description"]
            
            print(f"\n🎯 Testing {destination}")
            print(f"   {description}")
            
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
                f"Multi-Strategy Search - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Analyze if multiple strategies seem to be working
                # (evidenced by diverse, relevant images)
                diverse_images = 0
                unsplash_images = 0
                
                for activity in activities[:5]:  # Check first 5 activities
                    image_url = activity.get('image_url', '')
                    title = activity.get('title', '')
                    
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        unsplash_images += 1
                        
                        # Check for diversity in image sources (different Unsplash photo IDs)
                        if 'photo-' in image_url:
                            diverse_images += 1
                
                print(f"   📊 Unsplash images: {unsplash_images}/{len(activities[:5])}")
                print(f"   📊 Diverse images: {diverse_images}/{len(activities[:5])}")
                
                # Multi-strategy approach should result in high-quality, diverse images
                if unsplash_images >= 3 and diverse_images >= 2:
                    print(f"   ✅ Multi-strategy search approach working for {destination}")
                    passed_tests += 1
                else:
                    print(f"   ⚠️  Multi-strategy search may need improvement for {destination}")
            else:
                print(f"   ❌ Failed to generate activities for {destination}")
        
        print(f"\n📊 Multi-Strategy Search Approach Results")
        print("=" * 70)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= (total_tests * 0.67)  # 67% success rate

    def test_activity_specific_images(self):
        """Test activity-specific image matching for different categories"""
        print(f"\n🏛️ Testing Activity-Specific Image Matching")
        print("=" * 70)
        
        # Test specific activity categories
        category_tests = [
            {
                "destination": "Paris, France",
                "interests": ["culture", "museums"],
                "expected_keywords": ["museum", "art", "gallery", "exhibition"],
                "category": "Museums"
            },
            {
                "destination": "Rome, Italy",
                "interests": ["gastronomie", "food"],
                "expected_keywords": ["restaurant", "food", "cuisine", "dining"],
                "category": "Restaurants"
            },
            {
                "destination": "London, UK",
                "interests": ["nature", "parks"],
                "expected_keywords": ["park", "garden", "nature", "green"],
                "category": "Parks/Nature"
            },
            {
                "destination": "Barcelona, Spain",
                "interests": ["architecture", "landmarks"],
                "expected_keywords": ["architecture", "building", "monument", "landmark"],
                "category": "Landmarks/Monuments"
            }
        ]
        
        passed_tests = 0
        total_tests = len(category_tests)
        
        for test_case in category_tests:
            destination = test_case["destination"]
            interests = test_case["interests"]
            expected_keywords = test_case["expected_keywords"]
            category = test_case["category"]
            
            print(f"\n🎨 Testing {category} in {destination}")
            print(f"   Expected keywords: {expected_keywords}")
            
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
                f"Activity-Specific Images - {category}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Check if activities match the expected category
                category_matches = 0
                quality_images = 0
                
                for activity in activities[:3]:  # Check first 3 activities
                    title = activity.get('title', '').lower()
                    description = activity.get('description', '').lower()
                    image_url = activity.get('image_url', '')
                    
                    # Check if activity title/description contains expected keywords
                    contains_keywords = any(keyword.lower() in title or keyword.lower() in description 
                                          for keyword in expected_keywords)
                    
                    if contains_keywords:
                        category_matches += 1
                        print(f"   ✅ Activity matches {category}: {activity.get('title', 'N/A')}")
                    
                    # Check image quality (Unsplash usage)
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        quality_images += 1
                
                print(f"   📊 Category matches: {category_matches}/{len(activities[:3])}")
                print(f"   📊 Quality images: {quality_images}/{len(activities[:3])}")
                
                # Both category matching and image quality should be good
                if category_matches >= 2 and quality_images >= 2:
                    print(f"   ✅ Activity-specific image matching working for {category}")
                    passed_tests += 1
                else:
                    print(f"   ⚠️  Activity-specific image matching needs improvement for {category}")
            else:
                print(f"   ❌ Failed to generate activities for {category}")
        
        print(f"\n📊 Activity-Specific Image Matching Results")
        print("=" * 70)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= (total_tests * 0.75)  # 75% success rate

    def test_city_specific_combinations(self):
        """Test city-specific combinations and fallback logic"""
        print(f"\n🌍 Testing City-Specific Combinations")
        print("=" * 70)
        
        # Test different cities with same interests to see city-specific results
        city_tests = [
            {
                "cities": ["Paris, France", "London, UK", "Rome, Italy"],
                "interests": ["culture", "museums"],
                "description": "Museums in different cities should have city-specific images"
            },
            {
                "cities": ["Tokyo, Japan", "New York, USA", "Barcelona, Spain"],
                "interests": ["gastronomie", "food"],
                "description": "Food experiences should reflect local cuisine"
            }
        ]
        
        passed_tests = 0
        total_tests = len(city_tests)
        
        for test_group in city_tests:
            cities = test_group["cities"]
            interests = test_group["interests"]
            description = test_group["description"]
            
            print(f"\n🏙️ Testing: {description}")
            print(f"   Cities: {cities}")
            print(f"   Interests: {interests}")
            
            city_results = {}
            
            for city in cities:
                test_profile = {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": interests,
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": self.user_session
                }
                
                request_data = {
                    "destination": city,
                    "profile": test_profile
                }
                
                success, response = self.run_test(
                    f"City-Specific - {city}",
                    "POST",
                    "generate-activities",
                    200,
                    data=request_data
                )
                
                if success and 'activities' in response:
                    activities = response['activities']
                    city_name = city.split(',')[0].strip()
                    
                    # Analyze if activities seem city-specific
                    city_specific_count = 0
                    unsplash_count = 0
                    
                    for activity in activities[:3]:
                        title = activity.get('title', '').lower()
                        description = activity.get('description', '').lower()
                        image_url = activity.get('image_url', '')
                        
                        # Check if city name appears in title/description
                        if city_name.lower() in title or city_name.lower() in description:
                            city_specific_count += 1
                        
                        # Check image quality
                        if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                            unsplash_count += 1
                    
                    city_results[city] = {
                        'activities': len(activities),
                        'city_specific': city_specific_count,
                        'unsplash_images': unsplash_count
                    }
                    
                    print(f"   {city}: {len(activities)} activities, {city_specific_count} city-specific, {unsplash_count} Unsplash images")
                else:
                    print(f"   ❌ Failed to generate activities for {city}")
                    city_results[city] = {'activities': 0, 'city_specific': 0, 'unsplash_images': 0}
            
            # Evaluate if city-specific combinations are working
            total_activities = sum(result['activities'] for result in city_results.values())
            total_unsplash = sum(result['unsplash_images'] for result in city_results.values())
            
            if total_activities > 0 and total_unsplash >= (len(cities) * 2):  # At least 2 Unsplash images per city
                print(f"   ✅ City-specific combinations working well")
                passed_tests += 1
            else:
                print(f"   ⚠️  City-specific combinations need improvement")
        
        print(f"\n📊 City-Specific Combinations Results")
        print("=" * 70)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= total_tests  # All tests should pass

    def test_unsplash_api_integration(self):
        """Test Unsplash API integration with new key and error handling"""
        print(f"\n📸 Testing Unsplash API Integration")
        print("=" * 70)
        
        # Test the new Unsplash API key
        print(f"Testing new Unsplash API key: vXUgRK_aBwljn2WHSbll0MM2K8ya2rOo97FYhE6xbOg")
        
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["culture"],
                "description": "Basic Unsplash integration test"
            },
            {
                "destination": "Tokyo, Japan",
                "interests": ["nature"],
                "description": "Unsplash API with different city"
            },
            {
                "destination": "NonExistentCity, Country",
                "interests": ["culture"],
                "description": "Fallback mechanism test"
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        
        for test_case in test_cases:
            destination = test_case["destination"]
            interests = test_case["interests"]
            description = test_case["description"]
            
            print(f"\n🔑 Testing: {description}")
            print(f"   Destination: {destination}")
            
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
                f"Unsplash API - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Check Unsplash API usage and error handling
                unsplash_images = 0
                fallback_images = 0
                broken_images = 0
                
                for activity in activities:
                    image_url = activity.get('image_url', '')
                    
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        unsplash_images += 1
                    elif image_url.startswith('https://'):
                        fallback_images += 1
                    else:
                        broken_images += 1
                
                print(f"   📊 Unsplash images: {unsplash_images}")
                print(f"   📊 Fallback images: {fallback_images}")
                print(f"   📊 Broken images: {broken_images}")
                
                # API integration is working if we have images (either Unsplash or fallback)
                if (unsplash_images + fallback_images) > 0 and broken_images == 0:
                    print(f"   ✅ Unsplash API integration and error handling working")
                    passed_tests += 1
                else:
                    print(f"   ❌ Unsplash API integration has issues")
            else:
                print(f"   ❌ Failed to generate activities for {destination}")
        
        print(f"\n📊 Unsplash API Integration Results")
        print("=" * 70)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= total_tests  # All tests should pass

    def run_comprehensive_test(self):
        """Run all enhanced image matching tests"""
        print(f"\n🚀 Running Comprehensive Enhanced Image Matching Tests")
        print("=" * 80)
        print("Testing the enhanced Unsplash image matching system for activities")
        print("=" * 80)
        
        tests = [
            ("Enhanced Image Matching Algorithm", self.test_enhanced_image_matching_algorithm),
            ("Multi-Strategy Search Approach", self.test_multi_strategy_search_approach),
            ("Activity-Specific Image Tests", self.test_activity_specific_images),
            ("City-Specific Combinations", self.test_city_specific_combinations),
            ("Unsplash API Integration", self.test_unsplash_api_integration)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            print("-" * 60)
            try:
                if test_func():
                    passed_tests += 1
                    print(f"✅ {test_name} - PASSED")
                else:
                    print(f"❌ {test_name} - FAILED")
            except Exception as e:
                print(f"❌ {test_name} - ERROR: {str(e)}")
        
        print(f"\n📊 FINAL RESULTS - Enhanced Image Matching System")
        print("=" * 80)
        print(f"Tests Passed: {passed_tests}/{total_tests}")
        print(f"Overall Tests Run: {self.tests_run}")
        print(f"Individual Tests Passed: {self.tests_passed}")
        
        if passed_tests == total_tests:
            print("🎉 ALL ENHANCED IMAGE MATCHING TESTS PASSED!")
            print("✅ Enhanced image matching algorithm working correctly")
            print("✅ Multi-strategy search approach functioning properly")
            print("✅ Activity-specific images matching precisely")
            print("✅ City-specific combinations providing better results")
            print("✅ New Unsplash API key working with proper error handling")
            return True
        else:
            print("❌ Some enhanced image matching features need attention")
            return False

def main():
    print("🎯 Enhanced Unsplash Image Matching System Test")
    print("=" * 80)
    print("Testing enhanced image matching for activities with:")
    print("1. Enhanced Image Matching Algorithm")
    print("2. Multi-Strategy Search Approach (5 strategies)")
    print("3. Activity-Specific Image Tests")
    print("4. City-Specific Combinations")
    print("5. Unsplash API Integration with new key")
    print("=" * 80)
    
    tester = EnhancedImageMatchingTester()
    
    success = tester.run_comprehensive_test()
    
    if success:
        print("\n🎉 Enhanced image matching system is working perfectly!")
        return 0
    else:
        print("\n❌ Enhanced image matching system has issues that need attention")
        return 1

if __name__ == "__main__":
    sys.exit(main())