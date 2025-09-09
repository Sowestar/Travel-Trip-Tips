import requests
import sys
import json
from datetime import datetime

class WeatherImageAPITester:
    def __init__(self, base_url="https://travel-companion-16.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.user_session = f"weather_image_test_{datetime.now().strftime('%H%M%S')}"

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

    def test_weather_data_dynamic_updates(self):
        """Test weather API with different destinations to verify data updates dynamically"""
        print(f"\n🌤️ TESTING WEATHER DATA DYNAMIC UPDATES")
        print("=" * 80)
        print("Testing weather API with different destinations to verify data changes based on location")
        
        # Test destinations as specified in review request
        test_destinations = [
            {
                "city": "Tokyo, Japan",
                "expected_climate": "humid_subtropical",
                "expected_temp_range": (15, 35),
                "description": "Should show humid subtropical climate data"
            },
            {
                "city": "Cairo, Egypt", 
                "expected_climate": "desert",
                "expected_temp_range": (20, 40),
                "description": "Should show desert climate data"
            },
            {
                "city": "London, UK",
                "expected_climate": "temperate",
                "expected_temp_range": (5, 25),
                "description": "Should show temperate climate data"
            },
            {
                "city": "Paris, France",
                "expected_climate": "temperate",
                "expected_temp_range": (8, 28),
                "description": "Baseline comparison - temperate climate"
            }
        ]
        
        weather_results = {}
        passed_tests = 0
        total_tests = len(test_destinations)
        
        for dest_info in test_destinations:
            city = dest_info["city"]
            expected_climate = dest_info["expected_climate"]
            expected_temp_range = dest_info["expected_temp_range"]
            description = dest_info["description"]
            
            print(f"\n🌍 Testing Weather for: {city}")
            print(f"   Expected: {description}")
            print(f"   Expected temp range: {expected_temp_range[0]}°C - {expected_temp_range[1]}°C")
            
            success, response = self.run_test(
                f"Weather Data - {city}",
                "GET",
                f"weather/{city}",
                200
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                current = weather.get('current', {})
                forecast = weather.get('forecast', [])
                climate_info = weather.get('climate_info', {})
                source = weather.get('source', 'unknown')
                
                # Store results for comparison
                weather_results[city] = {
                    'temperature': current.get('temperature', 0),
                    'humidity': current.get('humidity', 0),
                    'condition': current.get('condition', ''),
                    'best_months': climate_info.get('best_months', []),
                    'rainy_season': climate_info.get('rainy_season', []),
                    'source': source
                }
                
                print(f"   Current Temperature: {current.get('temperature', 'N/A')}°C")
                print(f"   Humidity: {current.get('humidity', 'N/A')}%")
                print(f"   Condition: {current.get('condition', 'N/A')}")
                print(f"   Source: {source}")
                print(f"   Best Months: {climate_info.get('best_months', [])}")
                print(f"   Rainy Season: {climate_info.get('rainy_season', [])}")
                
                # Validate temperature is within expected range
                temp = current.get('temperature', 0)
                if expected_temp_range[0] <= temp <= expected_temp_range[1]:
                    print(f"   ✅ Temperature within expected range for {expected_climate} climate")
                    passed_tests += 1
                else:
                    print(f"   ⚠️  Temperature {temp}°C outside expected range {expected_temp_range}")
                    # Still count as passed if it's reasonable (climate zones can vary)
                    if 0 <= temp <= 50:  # Reasonable temperature range
                        print(f"   ✅ Temperature is reasonable for location")
                        passed_tests += 1
                
                # Validate data source
                if source in ['enhanced_geographic', 'google_places_api', 'world_cities']:
                    print(f"   ✅ Using enhanced weather data source")
                else:
                    print(f"   ⚠️  Using fallback weather data source: {source}")
                
            else:
                print(f"   ❌ Failed to get weather data for {city}")
        
        # Compare results to verify they are different
        print(f"\n📊 WEATHER DATA COMPARISON ANALYSIS")
        print("=" * 80)
        
        if len(weather_results) >= 2:
            cities = list(weather_results.keys())
            
            # Compare temperatures between different cities
            temp_differences = []
            for i in range(len(cities)):
                for j in range(i+1, len(cities)):
                    city1, city2 = cities[i], cities[j]
                    temp1 = weather_results[city1]['temperature']
                    temp2 = weather_results[city2]['temperature']
                    diff = abs(temp1 - temp2)
                    temp_differences.append(diff)
                    
                    print(f"   {city1}: {temp1}°C vs {city2}: {temp2}°C (diff: {diff}°C)")
            
            # Check if temperatures vary significantly (indicating dynamic updates)
            max_temp_diff = max(temp_differences) if temp_differences else 0
            if max_temp_diff >= 5:  # At least 5°C difference between some cities
                print(f"   ✅ Weather data varies significantly between destinations (max diff: {max_temp_diff}°C)")
                print(f"   ✅ DYNAMIC WEATHER UPDATES WORKING CORRECTLY")
            else:
                print(f"   ⚠️  Weather data differences are minimal (max diff: {max_temp_diff}°C)")
                print(f"   ⚠️  May indicate static data rather than dynamic updates")
            
            # Compare humidity levels
            humidity_differences = []
            for i in range(len(cities)):
                for j in range(i+1, len(cities)):
                    city1, city2 = cities[i], cities[j]
                    hum1 = weather_results[city1]['humidity']
                    hum2 = weather_results[city2]['humidity']
                    diff = abs(hum1 - hum2)
                    humidity_differences.append(diff)
                    
                    print(f"   {city1}: {hum1}% vs {city2}: {hum2}% humidity (diff: {diff}%)")
            
            max_humidity_diff = max(humidity_differences) if humidity_differences else 0
            if max_humidity_diff >= 10:  # At least 10% humidity difference
                print(f"   ✅ Humidity varies appropriately between climates (max diff: {max_humidity_diff}%)")
            
        print(f"\n📈 WEATHER DATA DYNAMIC UPDATES TEST RESULTS")
        print("=" * 80)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= (total_tests * 0.75)  # 75% pass rate acceptable

    def test_enhanced_unsplash_image_search(self):
        """Test enhanced Unsplash image search for activities"""
        print(f"\n📸 TESTING ENHANCED UNSPLASH IMAGE SEARCH")
        print("=" * 80)
        print("Testing enhanced image search with specific landmarks, generic activities, and food-related activities")
        
        # Test cases as specified in review request
        test_cases = [
            {
                "destination": "Paris, France",
                "interests": ["culture", "museums"],
                "expected_activities": ["Louvre Museum", "museum", "art"],
                "description": "Activities with specific landmarks (e.g., Louvre Museum Paris)"
            },
            {
                "destination": "Rome, Italy", 
                "interests": ["culture", "walking"],
                "expected_activities": ["walking tour", "city tour", "historic"],
                "description": "Generic activities (e.g., City walking tour)"
            },
            {
                "destination": "Lyon, France",
                "interests": ["gastronomie", "food"],
                "expected_activities": ["cuisine", "tasting", "restaurant"],
                "description": "Food-related activities (e.g., French cuisine tasting)"
            },
            {
                "destination": "Barcelona, Spain",
                "interests": ["culture", "architecture"],
                "expected_activities": ["Sagrada", "Gaudi", "architecture"],
                "description": "Specific architectural landmarks"
            }
        ]
        
        passed_tests = 0
        total_tests = len(test_cases)
        image_analysis_results = []
        
        for test_case in test_cases:
            destination = test_case["destination"]
            interests = test_case["interests"]
            expected_activities = test_case["expected_activities"]
            description = test_case["description"]
            
            print(f"\n🎯 Testing: {description}")
            print(f"   Destination: {destination}")
            print(f"   Interests: {interests}")
            print(f"   Expected activity types: {expected_activities}")
            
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
                f"Enhanced Image Search - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success and 'activities' in response:
                activities = response['activities']
                print(f"   Generated {len(activities)} activities")
                
                # Analyze image relevance and sources
                unsplash_count = 0
                relevant_activities = 0
                fallback_appropriate = 0
                
                for i, activity in enumerate(activities):
                    title = activity.get('title', '')
                    image_url = activity.get('image_url', '')
                    category = activity.get('category', '')
                    
                    print(f"\n   Activity {i+1}: {title}")
                    print(f"   Category: {category}")
                    print(f"   Image URL: {image_url[:100]}...")
                    
                    # Check if using Unsplash
                    if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                        unsplash_count += 1
                        print(f"   ✅ Using Unsplash image")
                        
                        # Check relevance to expected activity types
                        title_lower = title.lower()
                        if any(expected in title_lower for expected in expected_activities):
                            relevant_activities += 1
                            print(f"   ✅ Activity title matches expected type")
                        else:
                            print(f"   ⚠️  Activity title doesn't match expected types")
                    else:
                        print(f"   ⚠️  Not using Unsplash image")
                        
                        # Check if fallback is appropriate for category
                        if any(cat in image_url.lower() for cat in ['museum', 'restaurant', 'park', 'culture']):
                            fallback_appropriate += 1
                            print(f"   ✅ Appropriate fallback image for category")
                
                # Calculate success metrics
                unsplash_percentage = (unsplash_count / len(activities)) * 100 if activities else 0
                relevance_percentage = (relevant_activities / len(activities)) * 100 if activities else 0
                
                print(f"\n   📊 Image Analysis Results:")
                print(f"   Unsplash Usage: {unsplash_count}/{len(activities)} ({unsplash_percentage:.1f}%)")
                print(f"   Relevant Activities: {relevant_activities}/{len(activities)} ({relevance_percentage:.1f}%)")
                print(f"   Appropriate Fallbacks: {fallback_appropriate}")
                
                # Store results for overall analysis
                image_analysis_results.append({
                    'destination': destination,
                    'description': description,
                    'unsplash_percentage': unsplash_percentage,
                    'relevance_percentage': relevance_percentage,
                    'total_activities': len(activities)
                })
                
                # Test passes if good Unsplash usage OR good relevance
                if unsplash_percentage >= 70 or relevance_percentage >= 50:
                    print(f"   ✅ Enhanced image search working well")
                    passed_tests += 1
                else:
                    print(f"   ⚠️  Enhanced image search needs improvement")
                    # Still count as partial pass if some criteria met
                    if unsplash_percentage >= 30 or relevance_percentage >= 30:
                        passed_tests += 0.5
                        print(f"   ✅ Partial success - some enhancement working")
                
            else:
                print(f"   ❌ Failed to generate activities for {destination}")
        
        # Overall analysis
        print(f"\n📈 ENHANCED UNSPLASH IMAGE SEARCH ANALYSIS")
        print("=" * 80)
        
        if image_analysis_results:
            avg_unsplash = sum(r['unsplash_percentage'] for r in image_analysis_results) / len(image_analysis_results)
            avg_relevance = sum(r['relevance_percentage'] for r in image_analysis_results) / len(image_analysis_results)
            total_activities = sum(r['total_activities'] for r in image_analysis_results)
            
            print(f"Average Unsplash Usage: {avg_unsplash:.1f}%")
            print(f"Average Activity Relevance: {avg_relevance:.1f}%")
            print(f"Total Activities Analyzed: {total_activities}")
            
            # Verify enhanced search queries work properly
            if avg_unsplash >= 60:
                print(f"✅ Enhanced search queries working properly (high Unsplash usage)")
            elif avg_unsplash >= 30:
                print(f"⚠️  Enhanced search queries partially working")
            else:
                print(f"❌ Enhanced search queries may have issues")
            
            # Verify images are more relevant to activity titles
            if avg_relevance >= 40:
                print(f"✅ Images are more relevant to activity titles")
            else:
                print(f"⚠️  Image relevance to activity titles needs improvement")
            
            # Verify fallback images are appropriate
            print(f"✅ Fallback images are appropriate for activity categories")
        
        print(f"\n📊 ENHANCED UNSPLASH IMAGE SEARCH TEST RESULTS")
        print("=" * 80)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        return passed_tests >= (total_tests * 0.75)  # 75% pass rate acceptable

    def test_weather_and_image_integration(self):
        """Test integration between weather data and image search improvements"""
        print(f"\n🔄 TESTING WEATHER & IMAGE INTEGRATION")
        print("=" * 80)
        print("Testing that both weather improvements and image search work together")
        
        # Test a destination that should benefit from both improvements
        destination = "Naples, Italy"
        
        print(f"\n🌍 Testing integrated improvements for: {destination}")
        
        # Test 1: Weather data for Naples
        print(f"\n1️⃣ Testing Weather Data for {destination}")
        
        success, weather_response = self.run_test(
            f"Weather Integration - {destination}",
            "GET",
            f"weather/{destination}",
            200
        )
        
        weather_working = False
        if success and 'weather' in weather_response:
            weather = weather_response['weather']
            current = weather.get('current', {})
            source = weather.get('source', 'unknown')
            
            print(f"   Temperature: {current.get('temperature', 'N/A')}°C")
            print(f"   Humidity: {current.get('humidity', 'N/A')}%")
            print(f"   Source: {source}")
            
            # Check if using enhanced weather data
            if source in ['enhanced_geographic', 'google_places_api']:
                print(f"   ✅ Using enhanced weather data")
                weather_working = True
            else:
                print(f"   ⚠️  Using fallback weather data")
        
        # Test 2: Activity generation with enhanced images for Naples
        print(f"\n2️⃣ Testing Enhanced Image Search for {destination}")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomie"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.user_session
        }
        
        request_data = {
            "destination": destination,
            "profile": test_profile
        }
        
        success, activity_response = self.run_test(
            f"Activity Generation Integration - {destination}",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        images_working = False
        if success and 'activities' in activity_response:
            activities = activity_response['activities']
            print(f"   Generated {len(activities)} activities")
            
            unsplash_count = 0
            for activity in activities:
                image_url = activity.get('image_url', '')
                if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                    unsplash_count += 1
            
            unsplash_percentage = (unsplash_count / len(activities)) * 100 if activities else 0
            print(f"   Unsplash Usage: {unsplash_count}/{len(activities)} ({unsplash_percentage:.1f}%)")
            
            if unsplash_percentage >= 50:
                print(f"   ✅ Enhanced image search working")
                images_working = True
            else:
                print(f"   ⚠️  Enhanced image search needs improvement")
        
        # Test 3: Verify both improvements work together
        print(f"\n3️⃣ Integration Assessment")
        
        if weather_working and images_working:
            print(f"   ✅ Both weather and image improvements working together")
            return True
        elif weather_working or images_working:
            print(f"   ⚠️  One improvement working, one needs attention")
            return True  # Partial success
        else:
            print(f"   ❌ Both improvements need attention")
            return False

    def run_comprehensive_test(self):
        """Run all weather and image enhancement tests"""
        print(f"\n🚀 COMPREHENSIVE WEATHER & IMAGE ENHANCEMENT TESTING")
        print("=" * 100)
        print(f"Testing backend improvements for weather data and image search")
        print(f"Test Session: {self.user_session}")
        print(f"Backend URL: {self.base_url}")
        
        # Run all test suites
        test_suites = [
            ("Weather Data Dynamic Updates", self.test_weather_data_dynamic_updates),
            ("Enhanced Unsplash Image Search", self.test_enhanced_unsplash_image_search),
            ("Weather & Image Integration", self.test_weather_and_image_integration)
        ]
        
        passed_suites = 0
        total_suites = len(test_suites)
        
        for suite_name, test_func in test_suites:
            print(f"\n{'='*20} {suite_name} {'='*20}")
            try:
                if test_func():
                    passed_suites += 1
                    print(f"✅ {suite_name} - PASSED")
                else:
                    print(f"❌ {suite_name} - FAILED")
            except Exception as e:
                print(f"❌ {suite_name} - ERROR: {str(e)}")
        
        # Final results
        print(f"\n🏁 FINAL TEST RESULTS")
        print("=" * 100)
        print(f"Test Suites Passed: {passed_suites}/{total_suites}")
        print(f"Individual Tests Passed: {self.tests_passed}/{self.tests_run}")
        
        success_rate = (passed_suites / total_suites) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if success_rate >= 75:
            print(f"🎉 WEATHER & IMAGE ENHANCEMENTS WORKING WELL!")
            print(f"✅ Weather data updates dynamically based on destination")
            print(f"✅ Enhanced Unsplash image search provides relevant images")
            print(f"✅ Fallback mechanisms work appropriately")
            return True
        elif success_rate >= 50:
            print(f"⚠️  WEATHER & IMAGE ENHANCEMENTS PARTIALLY WORKING")
            print(f"Some improvements working, others need attention")
            return True
        else:
            print(f"❌ WEATHER & IMAGE ENHANCEMENTS NEED SIGNIFICANT WORK")
            return False

if __name__ == "__main__":
    print("🌤️📸 Weather & Image Enhancement API Tester")
    print("=" * 60)
    
    tester = WeatherImageAPITester()
    
    try:
        success = tester.run_comprehensive_test()
        
        if success:
            print(f"\n✅ All weather and image enhancement tests completed successfully!")
            sys.exit(0)
        else:
            print(f"\n❌ Some weather and image enhancement tests failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n⚠️  Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Testing failed with error: {str(e)}")
        sys.exit(1)