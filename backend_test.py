import requests
import sys
import json
from datetime import datetime

class TripteaseAPITester:
    def __init__(self, base_url="https://trip-companion-5.preview.emergentagent.com"):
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
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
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

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )

    def test_generate_activities(self, destination="Paris, France"):
        """Test activity generation with AI"""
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
        
        print(f"   Testing with destination: {destination}")
        print(f"   Profile: {test_profile}")
        
        success, response = self.run_test(
            "Generate Activities (AI Integration)",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success and 'activities' in response:
            activities = response['activities']
            print(f"   Generated {len(activities)} activities")
            
            # Validate activity structure
            if len(activities) > 0:
                activity = activities[0]
                required_fields = ['id', 'title', 'description', 'category', 'coordinates', 'distance_from_center']
                missing_fields = [field for field in required_fields if field not in activity]
                
                if missing_fields:
                    print(f"   ⚠️  Missing fields in activity: {missing_fields}")
                    return False, {}
                else:
                    print(f"   ✅ Activity structure valid")
                    return True, activities[0]  # Return first activity for favorites testing
        
        return success, {}

    def test_add_favorite(self, activity_id):
        """Test adding activity to favorites"""
        return self.run_test(
            "Add to Favorites",
            "POST",
            f"favorites/{activity_id}",
            200,
            params={"user_session": self.user_session}
        )

    def test_get_favorites(self):
        """Test getting user favorites"""
        return self.run_test(
            "Get User Favorites",
            "GET",
            f"favorites/{self.user_session}",
            200
        )

    def test_remove_favorite(self, activity_id):
        """Test removing activity from favorites"""
        return self.run_test(
            "Remove from Favorites",
            "DELETE",
            f"favorites/{activity_id}",
            200,
            params={"user_session": self.user_session}
        )

    def test_generate_activities_different_destinations(self):
        """Test AI generation with different destinations"""
        destinations = ["Tokyo, Japan", "New York, USA", "Barcelona, Spain"]
        
        for destination in destinations:
            print(f"\n🌍 Testing destination: {destination}")
            success, _ = self.test_generate_activities(destination)
            if not success:
                print(f"❌ Failed for destination: {destination}")
                return False
        
        print("✅ All destinations tested successfully")
        return True

    def test_feedback_system(self, activity_id):
        """Test rating and feedback system"""
        print(f"\n⭐ Testing Feedback System with activity ID: {activity_id}")
        
        # Test adding feedback
        feedback_data = {
            "rating": 5,
            "comment": "Amazing experience! Highly recommended."
        }
        
        success, response = self.run_test(
            "Add Feedback",
            "POST",
            f"feedback/{activity_id}",
            200,
            data=feedback_data,
            params={"user_session": self.user_session}
        )
        
        if not success:
            return False
        
        # Test getting feedback
        success, feedback_response = self.run_test(
            "Get Activity Feedback",
            "GET",
            f"feedback/{activity_id}",
            200
        )
        
        if success and 'average_rating' in feedback_response:
            print(f"   Average rating: {feedback_response['average_rating']}")
            print(f"   Rating count: {feedback_response['rating_count']}")
            return True
        
        return False

    def test_activity_rating(self, activity_id):
        """Test activity rating endpoint"""
        return self.run_test(
            "Get Activity Rating",
            "GET",
            f"activity-rating/{activity_id}",
            200
        )

    def test_translation_endpoint(self):
        """Test translation functionality"""
        test_cases = [
            {"text": "Hello world", "target_language": "fr"},
            {"text": "Bonjour le monde", "target_language": "en"},
            {"text": "Hola mundo", "target_language": "de"}
        ]
        
        for case in test_cases:
            success, response = self.run_test(
                f"Translation ({case['target_language']})",
                "POST",
                "translate",
                200,
                params=case
            )
            
            if not success:
                return False
            
            if 'translated_text' in response:
                print(f"   Translated: '{case['text']}' -> '{response['translated_text']}'")
            
        return True

    def test_multilingual_activities(self):
        """Test activity generation in different languages"""
        languages = ["fr", "en", "es", "de"]
        destination = "Paris, France"
        
        for lang in languages:
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "gastronomie"],
                "language": lang,
                "transport_mode": "walking",
                "user_session": self.user_session
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Generate Activities ({lang.upper()})",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if not success:
                print(f"❌ Failed for language: {lang}")
                return False
            
            if 'activities' in response and len(response['activities']) > 0:
                activity = response['activities'][0]
                print(f"   Sample title ({lang}): {activity['title']}")
        
        print("✅ All languages tested successfully")
        return True

    # ========== NEW TTT ENHANCED FEATURES TESTS ==========
    
    def test_inspiring_destinations(self):
        """Test Dynamic Homepage API - inspiring destinations endpoint"""
        print(f"\n🏞️ Testing Dynamic Homepage - Inspiring Destinations")
        
        success, response = self.run_test(
            "Dynamic Homepage - Inspiring Destinations",
            "GET",
            "inspiring-destinations",
            200,
            params={"count": 8}
        )
        
        if success and 'inspiring_destinations' in response:
            destinations = response['inspiring_destinations']
            print(f"   Retrieved {len(destinations)} inspiring destinations")
            
            # Validate structure
            if len(destinations) > 0:
                dest = destinations[0]
                required_fields = ['destination_name', 'image_url', 'clickable']
                missing_fields = [field for field in required_fields if field not in dest]
                
                if missing_fields:
                    print(f"   ⚠️  Missing fields in destination: {missing_fields}")
                    return False
                else:
                    print(f"   ✅ Destination structure valid")
                    print(f"   Sample destination: {dest['destination_name']}")
                    return True
        
        return success

    def test_auth_redirect_url(self):
        """Test Authentication - Get redirect URL endpoint"""
        print(f"\n🔐 Testing Authentication - Redirect URL")
        
        success, response = self.run_test(
            "Authentication - Get Redirect URL",
            "GET",
            "auth/redirect-url",
            200
        )
        
        if success and 'auth_url' in response:
            auth_url = response['auth_url']
            print(f"   Auth URL: {auth_url}")
            
            # Validate URL structure
            if 'auth.emergentagent.com' in auth_url and 'redirect=' in auth_url:
                print(f"   ✅ Auth URL structure valid")
                return True
            else:
                print(f"   ❌ Invalid auth URL structure")
                return False
        
        return success

    def test_auth_me(self):
        """Test Authentication - Current user endpoint"""
        print(f"\n👤 Testing Authentication - Current User")
        
        success, response = self.run_test(
            "Authentication - Current User",
            "GET",
            "auth/me",
            200
        )
        
        if success and 'authenticated' in response:
            is_authenticated = response['authenticated']
            print(f"   Authenticated: {is_authenticated}")
            
            # For unauthenticated users, should return false
            if not is_authenticated and response.get('user') is None:
                print(f"   ✅ Unauthenticated user response valid")
                return True
            elif is_authenticated and 'user' in response:
                print(f"   ✅ Authenticated user response valid")
                return True
            else:
                print(f"   ❌ Invalid auth response structure")
                return False
        
        return success

    def test_places_autocomplete(self):
        """Test Google Places Test API - autocomplete endpoint"""
        print(f"\n🔍 Testing Google Places - Autocomplete")
        
        test_queries = ["Paris", "Tokyo", "New York", "London"]
        
        for query in test_queries:
            success, response = self.run_test(
                f"Places Autocomplete - {query}",
                "GET",
                "places/autocomplete",
                200,
                params={"query": query, "types": "cities"}
            )
            
            if not success:
                print(f"❌ Failed for query: {query}")
                return False
            
            if 'predictions' in response and 'status' in response:
                predictions = response['predictions']
                status = response['status']
                print(f"   Query '{query}': {len(predictions)} results, status: {status}")
                
                # Validate prediction structure
                if len(predictions) > 0:
                    prediction = predictions[0]
                    required_fields = ['place_id', 'description', 'structured_formatting']
                    missing_fields = [field for field in required_fields if field not in prediction]
                    
                    if missing_fields:
                        print(f"   ⚠️  Missing fields in prediction: {missing_fields}")
                        return False
                    else:
                        print(f"   Sample result: {prediction['description']}")
            else:
                print(f"   ❌ Invalid response structure for query: {query}")
                return False
        
        print("✅ All autocomplete queries tested successfully")
        return True

    def test_cost_of_living(self):
        """Test Enhanced APIs - Cost of Living endpoint"""
        print(f"\n💰 Testing Enhanced APIs - Cost of Living")
        
        test_cities = ["Paris", "Tokyo", "New York", "London"]
        
        for city in test_cities:
            success, response = self.run_test(
                f"Cost of Living - {city}",
                "GET",
                f"cost-of-living/{city}",
                200,
                params={"origin_country": "France"}
            )
            
            if not success:
                print(f"❌ Failed for city: {city}")
                return False
            
            if 'city' in response and 'cost_data' in response:
                cost_data = response['cost_data']
                print(f"   {city} cost index: {cost_data.get('cost_index', 'N/A')}")
                
                # Validate cost data structure
                required_fields = ['cost_index', 'rent_index', 'restaurant_price_index', 'comparison_to_origin']
                missing_fields = [field for field in required_fields if field not in cost_data]
                
                if missing_fields:
                    print(f"   ⚠️  Missing fields in cost data: {missing_fields}")
                    return False
                else:
                    comparison = cost_data['comparison_to_origin']
                    print(f"   Overall comparison: {comparison.get('overall', 'N/A')}")
            else:
                print(f"   ❌ Invalid response structure for city: {city}")
                return False
        
        print("✅ All cost of living queries tested successfully")
        return True

    def test_cultural_tips(self):
        """Test Enhanced APIs - Cultural Tips endpoint"""
        print(f"\n🌍 Testing Enhanced APIs - Cultural Tips")
        
        test_cities = ["Paris", "Tokyo", "New York", "London"]
        
        for city in test_cities:
            success, response = self.run_test(
                f"Cultural Tips - {city}",
                "GET",
                f"cultural-tips/{city}",
                200
            )
            
            if not success:
                print(f"❌ Failed for city: {city}")
                return False
            
            if 'city' in response and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                print(f"   {city} currency: {cultural_info.get('currency', 'N/A')}")
                
                # Validate cultural info structure
                required_fields = ['currency', 'language', 'tipping', 'cultural_norms', 'safety_tips']
                missing_fields = [field for field in required_fields if field not in cultural_info]
                
                if missing_fields:
                    print(f"   ⚠️  Missing fields in cultural info: {missing_fields}")
                    return False
                else:
                    norms_count = len(cultural_info.get('cultural_norms', []))
                    print(f"   Cultural norms provided: {norms_count}")
            else:
                print(f"   ❌ Invalid response structure for city: {city}")
                return False
        
        print("✅ All cultural tips queries tested successfully")
        return True

    def test_weather_info(self):
        """Test Enhanced APIs - Weather Information endpoint"""
        print(f"\n🌤️ Testing Enhanced APIs - Weather Information")
        
        test_cities = ["Paris", "Tokyo", "London"]
        
        for city in test_cities:
            success, response = self.run_test(
                f"Weather Info - {city}",
                "GET",
                f"weather/{city}",
                200
            )
            
            if not success:
                print(f"❌ Failed for city: {city}")
                return False
            
            if 'city' in response and 'weather' in response:
                weather = response['weather']
                current = weather.get('current', {})
                print(f"   {city} current temp: {current.get('temperature', 'N/A')}°C")
                
                # Validate weather structure
                required_fields = ['current', 'forecast', 'climate_info']
                missing_fields = [field for field in required_fields if field not in weather]
                
                if missing_fields:
                    print(f"   ⚠️  Missing fields in weather: {missing_fields}")
                    return False
                else:
                    forecast_days = len(weather.get('forecast', []))
                    print(f"   Forecast days: {forecast_days}")
            else:
                print(f"   ❌ Invalid response structure for city: {city}")
                return False
        
        print("✅ All weather info queries tested successfully")
        return True

    def test_ai_recommendations(self):
        """Test AI Recommendations with Emergent LLM endpoint"""
        print(f"\n🤖 Testing AI Recommendations - Emergent LLM Integration")
        
        test_destinations = ["Paris", "Tokyo", "London"]
        
        for destination in test_destinations:
            success, response = self.run_test(
                f"AI Recommendations - {destination}",
                "GET",
                f"ai-recommendations/{self.user_session}",
                200,
                params={"destination": destination}
            )
            
            if not success:
                print(f"❌ Failed for destination: {destination}")
                return False
            
            if 'destination' in response and 'ai_recommendations' in response:
                recommendations = response['ai_recommendations']
                personalization_level = response.get('personalization_level', 'unknown')
                print(f"   {destination}: {len(recommendations)} recommendations, level: {personalization_level}")
                
                # Validate recommendation structure
                if len(recommendations) > 0:
                    rec = recommendations[0]
                    required_fields = ['title', 'description', 'category']
                    missing_fields = [field for field in required_fields if field not in rec]
                    
                    if missing_fields:
                        print(f"   ⚠️  Missing fields in recommendation: {missing_fields}")
                        return False
                    else:
                        print(f"   Sample recommendation: {rec['title']}")
                else:
                    print(f"   ⚠️  No recommendations returned for {destination}")
                    return False
            else:
                print(f"   ❌ Invalid response structure for destination: {destination}")
                return False
        
        print("✅ All AI recommendations tested successfully")
        return True

    def test_global_destinations_fallback_logic(self):
        """Test enhanced fallback logic for global destinations data accuracy"""
        print(f"\n🌍 Testing Global Destinations Fallback Logic")
        print("=" * 60)
        
        # Test cities with enhanced fallback logic
        test_cities = [
            {"city": "Naples, Italy", "country_code": "IT", "timezone": "Europe/Rome"},
            {"city": "Valencia, Spain", "country_code": "ES", "timezone": "Europe/Madrid"},
            {"city": "Munich, Germany", "country_code": "DE", "timezone": "Europe/Berlin"},
            {"city": "Amsterdam, Netherlands", "country_code": "NL", "timezone": "Europe/Amsterdam"}
        ]
        
        passed_tests = 0
        total_tests = len(test_cities) * 3  # 3 endpoints per city
        
        for city_info in test_cities:
            city = city_info["city"]
            expected_country = city_info["country_code"]
            expected_timezone = city_info["timezone"]
            
            print(f"\n🏙️ Testing {city}")
            print("-" * 40)
            
            # Test 1: Weather endpoint with timezone verification
            print(f"1️⃣ Testing Weather for {city}")
            success, response = self.run_test(
                f"Weather - {city}",
                "GET",
                f"weather/{city}",
                200
            )
            
            if success and 'weather' in response:
                weather = response['weather']
                timezone_info = weather.get('timezone', {})
                local_time = weather.get('local_time', '')
                
                print(f"   Timezone: {timezone_info}")
                print(f"   Local time: {local_time}")
                
                # Check if timezone matches expected
                if expected_timezone in str(timezone_info) or expected_country in str(timezone_info):
                    print(f"   ✅ Correct timezone for {city}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Incorrect timezone for {city}")
            else:
                print(f"   ❌ Weather endpoint failed for {city}")
            
            # Test 2: Cost of Living endpoint with country-based fallback
            print(f"2️⃣ Testing Cost of Living for {city}")
            success, response = self.run_test(
                f"Cost of Living - {city}",
                "GET",
                f"cost-of-living/{city}",
                200
            )
            
            if success and 'cost_data' in response:
                cost_data = response['cost_data']
                cost_index = cost_data.get('cost_index', 0)
                
                print(f"   Cost index: {cost_index}")
                
                # Verify country-specific data ranges
                country_ranges = {
                    "IT": (80, 95),   # Italy range
                    "ES": (75, 90),   # Spain range  
                    "DE": (90, 105),  # Germany range
                    "NL": (110, 125)  # Netherlands range
                }
                
                expected_range = country_ranges.get(expected_country, (0, 200))
                if expected_range[0] <= cost_index <= expected_range[1]:
                    print(f"   ✅ Cost data within expected range for {expected_country}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Cost data outside expected range for {expected_country}")
                    print(f"   Expected: {expected_range}, Got: {cost_index}")
            else:
                print(f"   ❌ Cost of living endpoint failed for {city}")
            
            # Test 3: Cultural Tips endpoint with country-based fallback
            print(f"3️⃣ Testing Cultural Tips for {city}")
            success, response = self.run_test(
                f"Cultural Tips - {city}",
                "GET",
                f"cultural-tips/{city}",
                200
            )
            
            if success and 'cultural_info' in response:
                cultural_info = response['cultural_info']
                currency = cultural_info.get('currency', '')
                language = cultural_info.get('language', '')
                
                print(f"   Currency: {currency}")
                print(f"   Language: {language}")
                
                # Verify country-specific cultural data
                country_currencies = {
                    "IT": "Euro",
                    "ES": "Euro", 
                    "DE": "Euro",
                    "NL": "Euro"
                }
                
                country_languages = {
                    "IT": "Italien",
                    "ES": "Espagnol",
                    "DE": "Allemand", 
                    "NL": "Néerlandais"
                }
                
                expected_currency = country_currencies.get(expected_country, "")
                expected_language = country_languages.get(expected_country, "")
                
                if expected_currency in currency and expected_language in language:
                    print(f"   ✅ Cultural data correct for {expected_country}")
                    passed_tests += 1
                else:
                    print(f"   ❌ Cultural data incorrect for {expected_country}")
                    print(f"   Expected currency: {expected_currency}, Got: {currency}")
                    print(f"   Expected language: {expected_language}, Got: {language}")
            else:
                print(f"   ❌ Cultural tips endpoint failed for {city}")
        
        print(f"\n📊 Global Destinations Fallback Test Results")
        print("=" * 60)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        if passed_tests == total_tests:
            print("🎉 All global destinations fallback logic working correctly!")
            return True
        else:
            print("❌ Some global destinations fallback logic has issues")
            return False

    def test_ttt_enhanced_features_comprehensive(self):
        """Comprehensive test of all TTT enhanced features"""
        print(f"\n🚀 Running Comprehensive TTT Enhanced Features Test")
        print("=" * 60)
        
        tests = [
            ("Dynamic Homepage", self.test_inspiring_destinations),
            ("Auth Redirect URL", self.test_auth_redirect_url),
            ("Auth Current User", self.test_auth_me),
            ("Google Places Autocomplete", self.test_places_autocomplete),
            ("Cost of Living API", self.test_cost_of_living),
            ("Cultural Tips API", self.test_cultural_tips),
            ("Weather Information API", self.test_weather_info),
            ("AI Recommendations", self.test_ai_recommendations),
            ("Global Destinations Fallback Logic", self.test_global_destinations_fallback_logic)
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
        
        print(f"\n📊 TTT Enhanced Features Test Results")
        print("=" * 60)
        print(f"Passed: {passed_tests}/{total_tests}")
        
        if passed_tests == total_tests:
            print("🎉 All TTT enhanced features are working correctly!")
            return True
        else:
            print("❌ Some TTT enhanced features have issues")
            return False

def main():
    print("🚀 Starting TRIPTEASE API Tests")
    print("=" * 50)
    
    # Setup
    tester = TripteaseAPITester()
    
    # Test 1: Root endpoint
    success, _ = tester.test_root_endpoint()
    if not success:
        print("❌ Root endpoint failed, stopping tests")
        return 1

    # ========== TTT ENHANCED FEATURES TESTS (PRIORITY) ==========
    print(f"\n🌟 PRIORITY: Testing TTT Enhanced Features")
    print("=" * 60)
    
    # Run comprehensive TTT enhanced features test
    ttt_success = tester.test_ttt_enhanced_features_comprehensive()
    
    if not ttt_success:
        print("❌ TTT Enhanced Features have critical issues")
        # Continue with other tests but mark as failed
    
    # ========== ORIGINAL TRIPTEASE FEATURES TESTS ==========
    print(f"\n🔄 Testing Original TRIPTEASE Features")
    print("=" * 60)

    # Test 2: Generate activities (main AI feature)
    success, first_activity = tester.test_generate_activities()
    if not success:
        print("❌ Activity generation failed, stopping tests")
        return 1

    activity_id = first_activity.get('id') if first_activity else None
    if not activity_id:
        print("❌ No activity ID returned, cannot test favorites")
        return 1

    # Test 3: Favorites system
    print(f"\n🔄 Testing Favorites System with activity ID: {activity_id}")
    
    # Add to favorites
    success, _ = tester.test_add_favorite(activity_id)
    if not success:
        print("❌ Add favorite failed")
        return 1

    # Get favorites
    success, favorites_data = tester.test_get_favorites()
    if not success:
        print("❌ Get favorites failed")
        return 1
    
    # Verify activity was added
    if 'favorites' in favorites_data:
        favorite_ids = [fav.get('activity_id') for fav in favorites_data['favorites']]
        if activity_id in favorite_ids:
            print("✅ Activity correctly added to favorites")
        else:
            print("❌ Activity not found in favorites list")
            print(f"   Expected: {activity_id}")
            print(f"   Found IDs: {favorite_ids}")
            return 1
    else:
        print("❌ No favorites key in response")
        return 1

    # Remove from favorites
    success, _ = tester.test_remove_favorite(activity_id)
    if not success:
        print("❌ Remove favorite failed")
        return 1

    # Verify removal
    success, favorites_data = tester.test_get_favorites()
    if success and 'favorites' in favorites_data:
        favorite_ids = [fav.get('activity_id') for fav in favorites_data['favorites']]
        if activity_id not in favorite_ids:
            print("✅ Activity correctly removed from favorites")
        else:
            print("❌ Activity still in favorites after removal")
            return 1
    else:
        print("❌ Error getting favorites after removal")
        return 1

    # Test 4: Rating and Feedback System
    print(f"\n⭐ Testing Rating and Feedback System")
    if not tester.test_feedback_system(activity_id):
        print("❌ Feedback system test failed")
        return 1

    # Test 5: Activity Rating Endpoint
    success, _ = tester.test_activity_rating(activity_id)
    if not success:
        print("❌ Activity rating endpoint failed")
        return 1

    # Test 6: Translation Endpoint
    print(f"\n🌐 Testing Translation System")
    if not tester.test_translation_endpoint():
        print("❌ Translation system test failed")
        return 1

    # Test 7: Multilingual Activity Generation
    print(f"\n🗣️ Testing Multilingual Activity Generation")
    if not tester.test_multilingual_activities():
        print("❌ Multilingual activities test failed")
        return 1

    # Test 8: Multiple destinations (AI robustness)
    print(f"\n🌍 Testing Multiple Destinations")
    if not tester.test_generate_activities_different_destinations():
        print("❌ Multiple destinations test failed")
        return 1

    # Print final results
    print(f"\n📊 Final Results")
    print("=" * 50)
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    
    # Check if TTT enhanced features passed
    if ttt_success and tester.tests_passed == tester.tests_run:
        print("🎉 All backend tests passed including TTT Enhanced Features!")
        return 0
    elif not ttt_success:
        print("❌ TTT Enhanced Features have issues - needs attention")
        return 1
    else:
        print("❌ Some backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())