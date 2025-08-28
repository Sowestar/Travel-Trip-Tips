import requests
import sys
import json
from datetime import datetime

class TripteaseAPITester:
    def __init__(self, base_url="https://adventure-map-7.preview.emergentagent.com"):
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
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All backend tests passed!")
        return 0
    else:
        print("❌ Some backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())