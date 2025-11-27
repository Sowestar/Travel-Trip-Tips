import requests
import sys
import json
from datetime import datetime
import time

class PremiumFeaturesTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_session = "test_premium_user_123"  # As specified in review request
        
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
                    print(f"   Response: {json.dumps(response_data, indent=2)[:500]}...")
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

    def test_premium_categories_endpoint(self):
        """Test /api/premium/categories - Get Premium categories and subcategories"""
        print(f"\n🏛️ Testing Premium Categories Endpoint")
        print("=" * 60)
        
        success, response = self.run_test(
            "Premium Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success:
            categories = response.get('categories', {})
            success_flag = response.get('success', False)
            
            print(f"   Success flag: {success_flag}")
            print(f"   Categories count: {len(categories)}")
            
            # Verify success flag
            if not success_flag:
                print(f"   ❌ Success flag is false")
                return False
            
            # Verify we have 10 categories as specified
            if len(categories) != 10:
                print(f"   ❌ Expected 10 categories, got {len(categories)}")
                return False
            
            print(f"   ✅ Correct number of categories (10)")
            
            # Verify structure of each category
            required_category_fields = ['icon', 'name', 'subcategories']
            categories_validated = 0
            
            for category_key, category_data in categories.items():
                print(f"\n   📂 Validating category: {category_key}")
                
                # Check required fields
                missing_fields = [field for field in required_category_fields if field not in category_data]
                if missing_fields:
                    print(f"     ❌ Missing fields: {missing_fields}")
                    return False
                
                # Verify icon exists
                icon = category_data.get('icon', '')
                if not icon:
                    print(f"     ❌ No icon provided")
                    return False
                
                # Verify name exists
                name = category_data.get('name', '')
                if not name:
                    print(f"     ❌ No name provided")
                    return False
                
                # Verify subcategories structure
                subcategories = category_data.get('subcategories', {})
                if not isinstance(subcategories, dict) or len(subcategories) == 0:
                    print(f"     ❌ Invalid subcategories structure")
                    return False
                
                print(f"     ✅ {category_key}: {name} ({icon}) - {len(subcategories)} subcategories")
                categories_validated += 1
            
            if categories_validated == 10:
                print(f"\n   ✅ All 10 categories validated successfully")
                
                # Test specific categories mentioned in review
                expected_categories = ['culture_heritage', 'gastronomy_drinks', 'nature_outdoors']
                for expected_cat in expected_categories:
                    if expected_cat in categories:
                        print(f"   ✅ Found expected category: {expected_cat}")
                    else:
                        print(f"   ❌ Missing expected category: {expected_cat}")
                        return False
                
                return True
            else:
                print(f"   ❌ Only {categories_validated} categories validated")
                return False
        
        return False

    def test_off_beaten_path_info_endpoint(self):
        """Test /api/premium/off-beaten-path-info - Get authenticity algorithm info"""
        print(f"\n🗺️ Testing Off-the-Beaten-Path Info Endpoint")
        print("=" * 60)
        
        success, response = self.run_test(
            "Off-the-Beaten-Path Algorithm Info",
            "GET",
            "premium/off-beaten-path-info",
            200
        )
        
        if success:
            algorithm_info = response.get('algorithm_info', {})
            success_flag = response.get('success', False)
            
            print(f"   Success flag: {success_flag}")
            
            # Verify success flag
            if not success_flag:
                print(f"   ❌ Success flag is false")
                return False
            
            # Verify algorithm_info structure
            if not algorithm_info:
                print(f"   ❌ No algorithm_info provided")
                return False
            
            # Check required sections
            required_sections = ['description', 'scoring_criteria', 'score_interpretation']
            missing_sections = [section for section in required_sections if section not in algorithm_info]
            if missing_sections:
                print(f"   ❌ Missing sections: {missing_sections}")
                return False
            
            print(f"   ✅ All required sections present")
            
            # Verify scoring criteria
            scoring_criteria = algorithm_info.get('scoring_criteria', {})
            expected_criteria = ['popularity', 'location', 'activity_type', 'price', 'keywords']
            
            print(f"\n   📊 Validating scoring criteria:")
            for criterion in expected_criteria:
                if criterion in scoring_criteria:
                    criterion_data = scoring_criteria[criterion]
                    weight = criterion_data.get('weight', '')
                    description = criterion_data.get('description', '')
                    print(f"     ✅ {criterion}: weight={weight}, description present={bool(description)}")
                else:
                    print(f"     ❌ Missing criterion: {criterion}")
                    return False
            
            # Verify score interpretation
            score_interpretation = algorithm_info.get('score_interpretation', {})
            expected_ranges = ['0-59', '60-100']
            
            print(f"\n   🎯 Validating score interpretation:")
            for score_range in expected_ranges:
                if score_range in score_interpretation:
                    interpretation = score_interpretation[score_range]
                    print(f"     ✅ {score_range}: {interpretation}")
                else:
                    print(f"     ❌ Missing score range: {score_range}")
                    return False
            
            # Verify specific score meanings as mentioned in review
            range_60_100 = score_interpretation.get('60-100', '')
            if 'Hors des sentiers battus' in range_60_100 or 'authentiques' in range_60_100:
                print(f"   ✅ Score 60-100 correctly indicates authentic experiences")
            else:
                print(f"   ❌ Score 60-100 interpretation incorrect")
                return False
            
            range_0_59 = score_interpretation.get('0-59', '')
            if 'Classiques' in range_0_59 or 'traditionnelles' in range_0_59:
                print(f"   ✅ Score 0-59 correctly indicates traditional activities")
            else:
                print(f"   ❌ Score 0-59 interpretation incorrect")
                return False
            
            return True
        
        return False

    def test_generate_activities_with_premium_filters(self):
        """Test /api/generate-activities with Premium filters"""
        print(f"\n🎯 Testing Activity Generation with Premium Filters")
        print("=" * 60)
        
        # Test destinations as specified in review request
        test_destinations = ["Paris, France", "Rome, Italy"]
        
        for destination in test_destinations:
            print(f"\n🏙️ Testing destination: {destination}")
            
            # Test 1: Premium categories filter
            print(f"\n1️⃣ Testing with premium_categories filter")
            
            test_profile_categories = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "gastronomie"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.test_user_session,
                "premium_categories": ["culture_heritage"]  # Premium filter
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile_categories
            }
            
            success, response = self.run_test(
                f"Generate Activities with Premium Categories - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success:
                activities = response.get('activities', [])
                print(f"     Generated {len(activities)} activities with premium_categories filter")
                
                if len(activities) > 0:
                    # Verify activities have premium features
                    activity = activities[0]
                    premium_fields = ['authenticity_score', 'is_off_beaten_path', 'premium_category']
                    
                    for field in premium_fields:
                        if field in activity:
                            print(f"     ✅ Activity has {field}: {activity[field]}")
                        else:
                            print(f"     ❌ Activity missing {field}")
                            return False
                    
                    # Verify premium_category matches filter
                    if activity.get('premium_category') == 'culture_heritage':
                        print(f"     ✅ Activity premium_category matches filter")
                    else:
                        print(f"     ⚠️  Activity premium_category: {activity.get('premium_category')}")
                else:
                    print(f"     ❌ No activities generated with premium_categories filter")
                    return False
            else:
                print(f"     ❌ Failed to generate activities with premium_categories filter")
                return False
            
            # Test 2: Premium subcategories filter
            print(f"\n2️⃣ Testing with premium_subcategories filter")
            
            test_profile_subcategories = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "museums"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.test_user_session,
                "premium_subcategories": ["museums_exhibitions"]  # Premium filter
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile_subcategories
            }
            
            success, response = self.run_test(
                f"Generate Activities with Premium Subcategories - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success:
                activities = response.get('activities', [])
                print(f"     Generated {len(activities)} activities with premium_subcategories filter")
                
                if len(activities) > 0:
                    activity = activities[0]
                    
                    # Verify premium_subcategory matches filter
                    if activity.get('premium_subcategory') == 'museums_exhibitions':
                        print(f"     ✅ Activity premium_subcategory matches filter")
                    else:
                        print(f"     ⚠️  Activity premium_subcategory: {activity.get('premium_subcategory')}")
                else:
                    print(f"     ❌ No activities generated with premium_subcategories filter")
                    return False
            else:
                print(f"     ❌ Failed to generate activities with premium_subcategories filter")
                return False
            
            # Test 3: Show only off-beaten-path filter
            print(f"\n3️⃣ Testing with show_only_off_beaten_path filter")
            
            test_profile_off_beaten = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "local"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.test_user_session,
                "show_only_off_beaten_path": True  # Premium filter
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile_off_beaten
            }
            
            success, response = self.run_test(
                f"Generate Activities with Off-Beaten-Path Filter - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success:
                activities = response.get('activities', [])
                print(f"     Generated {len(activities)} activities with show_only_off_beaten_path filter")
                
                if len(activities) > 0:
                    # Verify all activities are off-beaten-path
                    off_beaten_count = 0
                    for activity in activities:
                        if activity.get('is_off_beaten_path', False):
                            off_beaten_count += 1
                        
                        # Verify authenticity score >= 60 for off-beaten-path
                        authenticity_score = activity.get('authenticity_score', 0)
                        is_off_beaten = activity.get('is_off_beaten_path', False)
                        
                        if is_off_beaten and authenticity_score >= 60:
                            print(f"     ✅ Activity '{activity.get('title', 'Unknown')}': score={authenticity_score}, off_beaten={is_off_beaten}")
                        elif is_off_beaten and authenticity_score < 60:
                            print(f"     ❌ Off-beaten activity has score < 60: {authenticity_score}")
                            return False
                    
                    if off_beaten_count == len(activities):
                        print(f"     ✅ All {off_beaten_count} activities are off-beaten-path")
                    else:
                        print(f"     ❌ Only {off_beaten_count}/{len(activities)} activities are off-beaten-path")
                        return False
                else:
                    print(f"     ❌ No activities generated with show_only_off_beaten_path filter")
                    return False
            else:
                print(f"     ❌ Failed to generate activities with show_only_off_beaten_path filter")
                return False
        
        print(f"\n✅ All Premium filter tests passed for both destinations")
        return True

    def test_authenticity_scoring_system(self):
        """Test authenticity scoring system (0-100 scale)"""
        print(f"\n🎯 Testing Authenticity Scoring System")
        print("=" * 60)
        
        # Generate activities to test scoring
        test_destinations = ["Paris, France", "Rome, Italy"]
        
        for destination in test_destinations:
            print(f"\n🏙️ Testing authenticity scoring for: {destination}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "local", "authentic"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.test_user_session
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Generate Activities for Scoring Test - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success:
                activities = response.get('activities', [])
                print(f"   Generated {len(activities)} activities for scoring analysis")
                
                if len(activities) == 0:
                    print(f"   ❌ No activities generated for scoring test")
                    return False
                
                # Analyze scoring distribution
                score_ranges = {
                    "0-29": 0,
                    "30-59": 0,
                    "60-74": 0,
                    "75-100": 0
                }
                
                off_beaten_count = 0
                unique_experience_count = 0
                
                for activity in activities:
                    # Verify required premium fields exist
                    authenticity_score = activity.get('authenticity_score')
                    is_off_beaten_path = activity.get('is_off_beaten_path')
                    unique_experience = activity.get('unique_experience')
                    premium_category = activity.get('premium_category')
                    
                    if authenticity_score is None:
                        print(f"   ❌ Activity missing authenticity_score: {activity.get('title', 'Unknown')}")
                        return False
                    
                    if is_off_beaten_path is None:
                        print(f"   ❌ Activity missing is_off_beaten_path: {activity.get('title', 'Unknown')}")
                        return False
                    
                    # Verify score is in valid range (0-100)
                    if not (0 <= authenticity_score <= 100):
                        print(f"   ❌ Invalid authenticity_score: {authenticity_score} (must be 0-100)")
                        return False
                    
                    # Categorize score
                    if 0 <= authenticity_score <= 29:
                        score_ranges["0-29"] += 1
                    elif 30 <= authenticity_score <= 59:
                        score_ranges["30-59"] += 1
                    elif 60 <= authenticity_score <= 74:
                        score_ranges["60-74"] += 1
                    else:  # 75-100
                        score_ranges["75-100"] += 1
                    
                    # Verify is_off_beaten_path logic (score >= 60)
                    if authenticity_score >= 60 and not is_off_beaten_path:
                        print(f"   ❌ Score >= 60 but is_off_beaten_path is False: {authenticity_score}")
                        return False
                    elif authenticity_score < 60 and is_off_beaten_path:
                        print(f"   ❌ Score < 60 but is_off_beaten_path is True: {authenticity_score}")
                        return False
                    
                    if is_off_beaten_path:
                        off_beaten_count += 1
                    
                    # Verify unique_experience logic (score >= 75)
                    if authenticity_score >= 75 and not unique_experience:
                        print(f"   ❌ Score >= 75 but unique_experience is False: {authenticity_score}")
                        return False
                    elif authenticity_score < 75 and unique_experience:
                        print(f"   ❌ Score < 75 but unique_experience is True: {authenticity_score}")
                        return False
                    
                    if unique_experience:
                        unique_experience_count += 1
                    
                    print(f"   📊 '{activity.get('title', 'Unknown')[:30]}...': score={authenticity_score}, off_beaten={is_off_beaten_path}, unique={unique_experience}")
                
                # Print scoring distribution
                print(f"\n   📈 Scoring Distribution for {destination}:")
                for range_name, count in score_ranges.items():
                    percentage = (count / len(activities)) * 100
                    print(f"     {range_name}: {count} activities ({percentage:.1f}%)")
                
                print(f"\n   🎯 Premium Features Summary:")
                print(f"     Off-beaten-path activities: {off_beaten_count}/{len(activities)}")
                print(f"     Unique experiences: {unique_experience_count}/{len(activities)}")
                
                # Verify at least some activities have premium features
                if off_beaten_count > 0:
                    print(f"   ✅ Found off-beaten-path activities (score >= 60)")
                else:
                    print(f"   ⚠️  No off-beaten-path activities found")
                
                if unique_experience_count > 0:
                    print(f"   ✅ Found unique experiences (score >= 75)")
                else:
                    print(f"   ⚠️  No unique experiences found")
            
            else:
                print(f"   ❌ Failed to generate activities for scoring test")
                return False
        
        print(f"\n✅ Authenticity scoring system validation completed")
        return True

    def run_all_premium_tests(self):
        """Run all Premium features tests"""
        print("🌟 STARTING PREMIUM FEATURES PHASE 1 TESTING")
        print("=" * 80)
        print(f"Test user session: {self.test_user_session}")
        print(f"Test destinations: Paris, France and Rome, Italy")
        
        tests = [
            ("Premium Categories Endpoint", self.test_premium_categories_endpoint),
            ("Off-the-Beaten-Path Algorithm Info", self.test_off_beaten_path_info_endpoint),
            ("Activity Generation with Premium Filters", self.test_generate_activities_with_premium_filters),
            ("Authenticity Scoring System", self.test_authenticity_scoring_system)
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
        
        print(f"\n📊 PREMIUM FEATURES TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL PREMIUM FEATURES TESTS PASSED!")
            print("✅ Premium categories endpoint working (10 categories with subcategories)")
            print("✅ Off-the-beaten-path algorithm info endpoint working")
            print("✅ Premium filters working (categories, subcategories, off-beaten-path)")
            print("✅ Authenticity scoring system working (0-100 scale)")
            print("✅ is_off_beaten_path logic working (score >= 60)")
            print("✅ unique_experience logic working (score >= 75)")
            return True
        else:
            print("❌ SOME PREMIUM FEATURES TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            return False

if __name__ == "__main__":
    print("🚀 Premium Features Testing - Phase 1")
    print("=" * 50)
    
    tester = PremiumFeaturesTester()
    success = tester.run_all_premium_tests()
    
    if success:
        print("\n🎉 All Premium features are working correctly!")
        sys.exit(0)
    else:
        print("\n❌ Some Premium features need attention")
        sys.exit(1)