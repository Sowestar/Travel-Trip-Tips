import requests
import sys
import json
from datetime import datetime
import time

class PremiumPhase1Tester:
    def __init__(self, base_url="https://travel-geo-monetize.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.premium_user_session = f"test_premium_user_final"
        self.free_user_session = f"test_free_user"

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=60)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=60)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=60)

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
        """Test GET /api/premium/categories - Verify 10 categories with subcategories"""
        print(f"\n🏛️ Testing Premium Categories Endpoint")
        print("=" * 60)
        
        success, response = self.run_test(
            "Premium Categories - Get All Categories",
            "GET",
            "premium/categories",
            200
        )
        
        if success:
            categories = response.get('categories', {})
            success_flag = response.get('success', False)
            
            print(f"   Success flag: {success_flag}")
            print(f"   Categories count: {len(categories)}")
            
            # Verify we have exactly 10 categories
            if len(categories) == 10:
                print(f"   ✅ Correct number of categories (10)")
            else:
                print(f"   ❌ Wrong number of categories: {len(categories)} instead of 10")
                return False
            
            # Verify each category has required structure
            expected_categories = [
                "culture_heritage", "gastronomy_drinks", "nature_outdoors", 
                "sports_adventure", "relaxation_wellness", "nightlife_entertainment",
                "family_children", "shopping_lifestyle", "local_immersive", 
                "new_traveler_profiles"
            ]
            
            missing_categories = []
            for expected_cat in expected_categories:
                if expected_cat not in categories:
                    missing_categories.append(expected_cat)
            
            if not missing_categories:
                print(f"   ✅ All expected categories present")
            else:
                print(f"   ❌ Missing categories: {missing_categories}")
                return False
            
            # Verify category structure (icon, name, subcategories)
            for cat_key, cat_data in categories.items():
                required_fields = ['icon', 'name', 'subcategories']
                missing_fields = [field for field in required_fields if field not in cat_data]
                
                if missing_fields:
                    print(f"   ❌ Category {cat_key} missing fields: {missing_fields}")
                    return False
                
                # Verify subcategories exist
                subcategories = cat_data.get('subcategories', {})
                if len(subcategories) == 0:
                    print(f"   ❌ Category {cat_key} has no subcategories")
                    return False
                
                print(f"   ✅ Category {cat_key}: {len(subcategories)} subcategories")
            
            print(f"   ✅ All categories have proper structure with subcategories")
            return True
        
        return False

    def test_off_beaten_path_info_endpoint(self):
        """Test GET /api/premium/off-beaten-path-info - Verify authenticity algorithm info"""
        print(f"\n🗺️ Testing Off-Beaten-Path Info Endpoint")
        print("=" * 60)
        
        success, response = self.run_test(
            "Off-Beaten-Path Info - Algorithm Information",
            "GET",
            "premium/off-beaten-path-info",
            200
        )
        
        if success:
            algorithm_info = response.get('algorithm_info', {})
            success_flag = response.get('success', False)
            
            print(f"   Success flag: {success_flag}")
            print(f"   Algorithm info present: {bool(algorithm_info)}")
            
            # Verify algorithm info structure
            required_sections = ['description', 'scoring_criteria', 'score_interpretation']
            missing_sections = [section for section in required_sections if section not in algorithm_info]
            
            if missing_sections:
                print(f"   ❌ Missing algorithm info sections: {missing_sections}")
                return False
            
            print(f"   ✅ All required algorithm info sections present")
            
            # Verify scoring criteria
            scoring_criteria = algorithm_info.get('scoring_criteria', {})
            expected_criteria = ['popularity', 'location', 'activity_type', 'price', 'keywords']
            
            missing_criteria = [criteria for criteria in expected_criteria if criteria not in scoring_criteria]
            
            if missing_criteria:
                print(f"   ❌ Missing scoring criteria: {missing_criteria}")
                return False
            
            print(f"   ✅ All scoring criteria present: {list(scoring_criteria.keys())}")
            
            # Verify score interpretation
            score_interpretation = algorithm_info.get('score_interpretation', {})
            expected_ranges = ['0-59', '60-100']
            
            missing_ranges = [range_key for range_key in expected_ranges if range_key not in score_interpretation]
            
            if missing_ranges:
                print(f"   ❌ Missing score interpretation ranges: {missing_ranges}")
                return False
            
            print(f"   ✅ Score interpretation ranges present: {list(score_interpretation.keys())}")
            
            # Verify descriptions are meaningful
            description = algorithm_info.get('description', '')
            if len(description) < 50:
                print(f"   ❌ Algorithm description too short: {len(description)} characters")
                return False
            
            print(f"   ✅ Algorithm description is comprehensive ({len(description)} characters)")
            return True
        
        return False

    def test_activity_generation_with_premium_filters(self):
        """Test POST /api/generate-activities with Premium filters and authenticity scoring"""
        print(f"\n🎯 Testing Activity Generation with Premium Filters")
        print("=" * 60)
        
        # Test payload as specified in review request
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomy"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": "test_premium_user_789",
            "premium_categories": ["culture_heritage", "gastronomy_drinks"],
            "premium_subcategories": ["museums_exhibitions", "local_restaurants"],
            "show_only_off_beaten_path": True
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        print(f"   Testing with Premium filters:")
        print(f"   - Categories: {test_profile['premium_categories']}")
        print(f"   - Subcategories: {test_profile['premium_subcategories']}")
        print(f"   - Show only off-beaten-path: {test_profile['show_only_off_beaten_path']}")
        
        success, response = self.run_test(
            "Generate Activities with Premium Filters",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success:
            activities = response.get('activities', [])
            print(f"   Generated {len(activities)} activities")
            
            if len(activities) == 0:
                print(f"   ❌ No activities generated")
                return False
            
            print(f"   ✅ Activities generated successfully")
            
            # Analyze Premium features in generated activities
            authenticity_scores = []
            off_beaten_path_count = 0
            premium_category_count = 0
            premium_subcategory_count = 0
            unique_experience_count = 0
            local_guide_count = 0
            
            for i, activity in enumerate(activities):
                print(f"\n   📍 Activity {i+1}: {activity.get('title', 'No title')}")
                
                # Check authenticity score
                authenticity_score = activity.get('authenticity_score', 0)
                authenticity_scores.append(authenticity_score)
                print(f"      Authenticity Score: {authenticity_score}")
                
                # Check is_off_beaten_path
                is_off_beaten_path = activity.get('is_off_beaten_path', False)
                if is_off_beaten_path:
                    off_beaten_path_count += 1
                print(f"      Off Beaten Path: {is_off_beaten_path}")
                
                # Check premium category
                premium_category = activity.get('premium_category')
                if premium_category:
                    premium_category_count += 1
                print(f"      Premium Category: {premium_category}")
                
                # Check premium subcategory
                premium_subcategory = activity.get('premium_subcategory')
                if premium_subcategory:
                    premium_subcategory_count += 1
                print(f"      Premium Subcategory: {premium_subcategory}")
                
                # Check unique experience
                unique_experience = activity.get('unique_experience', False)
                if unique_experience:
                    unique_experience_count += 1
                print(f"      Unique Experience: {unique_experience}")
                
                # Check local guide available
                local_guide_available = activity.get('local_guide_available', False)
                if local_guide_available:
                    local_guide_count += 1
                print(f"      Local Guide Available: {local_guide_available}")
            
            # Analyze results
            print(f"\n   📊 Premium Features Analysis:")
            print(f"   - Activities with authenticity scores > 0: {sum(1 for score in authenticity_scores if score > 0)}/{len(activities)}")
            print(f"   - Activities marked as off-beaten-path: {off_beaten_path_count}/{len(activities)}")
            print(f"   - Activities with premium categories: {premium_category_count}/{len(activities)}")
            print(f"   - Activities with premium subcategories: {premium_subcategory_count}/{len(activities)}")
            print(f"   - Activities with unique experiences: {unique_experience_count}/{len(activities)}")
            print(f"   - Activities with local guides: {local_guide_count}/{len(activities)}")
            
            # Critical checks
            issues = []
            
            # Check if ALL activities have authenticity scores
            activities_with_scores = sum(1 for score in authenticity_scores if score > 0)
            if activities_with_scores == 0:
                issues.append("❌ CRITICAL: NO activities have authenticity scores (all are 0)")
            elif activities_with_scores < len(activities):
                issues.append(f"❌ CRITICAL: Only {activities_with_scores}/{len(activities)} activities have authenticity scores")
            else:
                print(f"   ✅ All activities have authenticity scores")
            
            # Check if authenticity scoring logic is working (score >= 60 = off_beaten_path)
            high_score_activities = [score for score in authenticity_scores if score >= 60]
            if len(high_score_activities) > 0 and off_beaten_path_count == 0:
                issues.append("❌ CRITICAL: Activities with score >= 60 not marked as off_beaten_path")
            elif len(high_score_activities) == off_beaten_path_count:
                print(f"   ✅ Authenticity scoring logic working correctly")
            
            # Check if Premium fields are populated
            if premium_category_count == 0:
                issues.append("❌ CRITICAL: No activities have premium_category assigned")
            else:
                print(f"   ✅ Premium categories assigned to activities")
            
            # Check if show_only_off_beaten_path filter is working
            if test_profile['show_only_off_beaten_path'] and off_beaten_path_count < len(activities):
                issues.append(f"❌ CRITICAL: show_only_off_beaten_path=true but {len(activities) - off_beaten_path_count} activities are not off-beaten-path")
            elif test_profile['show_only_off_beaten_path'] and off_beaten_path_count == len(activities):
                print(f"   ✅ show_only_off_beaten_path filter working correctly")
            
            if issues:
                print(f"\n   🚨 CRITICAL ISSUES FOUND:")
                for issue in issues:
                    print(f"   {issue}")
                return False
            else:
                print(f"\n   🎉 All Premium features working correctly!")
                return True
        
        return False

    def test_authenticity_scoring_algorithm(self):
        """Test the OffTheBeatenPathScorer algorithm specifically"""
        print(f"\n🧮 Testing Authenticity Scoring Algorithm")
        print("=" * 60)
        
        # Test with different destinations to verify scoring consistency
        test_destinations = [
            {"destination": "Paris, France", "interests": ["culture"]},
            {"destination": "Rome, Italy", "interests": ["gastronomy"]},
            {"destination": "Barcelona, Spain", "interests": ["nature"]}
        ]
        
        all_scores = []
        
        for test_case in test_destinations:
            destination = test_case["destination"]
            interests = test_case["interests"]
            
            print(f"\n   🏙️ Testing scoring for {destination}")
            
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": f"scoring_test_{int(time.time())}",
                "premium_categories": ["culture_heritage", "gastronomy_drinks", "nature_outdoors"],
                "show_only_off_beaten_path": False  # Get all activities to test scoring
            }
            
            request_data = {
                "destination": destination,
                "profile": test_profile
            }
            
            success, response = self.run_test(
                f"Scoring Test - {destination}",
                "POST",
                "generate-activities",
                200,
                data=request_data
            )
            
            if success:
                activities = response.get('activities', [])
                destination_scores = []
                
                for activity in activities:
                    score = activity.get('authenticity_score', 0)
                    destination_scores.append(score)
                    is_off_beaten = activity.get('is_off_beaten_path', False)
                    
                    # Verify score-to-flag consistency
                    if score >= 60 and not is_off_beaten:
                        print(f"      ❌ Score {score} >= 60 but is_off_beaten_path = False")
                        return False
                    elif score < 60 and is_off_beaten:
                        print(f"      ❌ Score {score} < 60 but is_off_beaten_path = True")
                        return False
                
                all_scores.extend(destination_scores)
                
                # Analyze scores for this destination
                avg_score = sum(destination_scores) / len(destination_scores) if destination_scores else 0
                high_scores = [s for s in destination_scores if s >= 60]
                
                print(f"      Activities: {len(activities)}")
                print(f"      Average score: {avg_score:.1f}")
                print(f"      High scores (>=60): {len(high_scores)}")
                print(f"      Score range: {min(destination_scores) if destination_scores else 0}-{max(destination_scores) if destination_scores else 0}")
            else:
                print(f"      ❌ Failed to generate activities for {destination}")
                return False
        
        # Overall scoring analysis
        if all_scores:
            print(f"\n   📈 Overall Scoring Analysis:")
            print(f"   - Total activities analyzed: {len(all_scores)}")
            print(f"   - Average authenticity score: {sum(all_scores) / len(all_scores):.1f}")
            print(f"   - Score range: {min(all_scores)}-{max(all_scores)}")
            print(f"   - Activities with score >= 60: {len([s for s in all_scores if s >= 60])}")
            print(f"   - Activities with score = 0: {len([s for s in all_scores if s == 0])}")
            
            # Critical check: Are scores being calculated?
            zero_scores = len([s for s in all_scores if s == 0])
            if zero_scores == len(all_scores):
                print(f"   ❌ CRITICAL: ALL activities have score = 0 (algorithm not working)")
                return False
            elif zero_scores > len(all_scores) * 0.8:
                print(f"   ❌ CRITICAL: {zero_scores}/{len(all_scores)} activities have score = 0 (algorithm mostly not working)")
                return False
            else:
                print(f"   ✅ Authenticity scoring algorithm is working")
                return True
        else:
            print(f"   ❌ No scores to analyze")
            return False

    def test_premium_filters_application(self):
        """Test that Premium filters are actually applied during generation"""
        print(f"\n🔧 Testing Premium Filters Application")
        print("=" * 60)
        
        # Test 1: Category filtering
        print(f"\n   1️⃣ Testing Premium Category Filtering")
        
        category_test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomy", "nature"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"category_filter_test_{int(time.time())}",
            "premium_categories": ["culture_heritage"],  # Only culture
            "show_only_off_beaten_path": False
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": category_test_profile
        }
        
        success, response = self.run_test(
            "Premium Category Filter Test",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success:
            activities = response.get('activities', [])
            culture_activities = 0
            
            for activity in activities:
                premium_category = activity.get('premium_category', '')
                if 'culture' in premium_category.lower():
                    culture_activities += 1
            
            print(f"      Culture-related activities: {culture_activities}/{len(activities)}")
            
            # Should have mostly culture activities if filtering works
            if culture_activities == 0:
                print(f"      ❌ No culture activities despite culture_heritage filter")
                return False
            else:
                print(f"      ✅ Category filtering appears to be working")
        else:
            return False
        
        # Test 2: Off-beaten-path only filtering
        print(f"\n   2️⃣ Testing Off-Beaten-Path Only Filtering")
        
        off_beaten_test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"off_beaten_test_{int(time.time())}",
            "show_only_off_beaten_path": True
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": off_beaten_test_profile
        }
        
        success, response = self.run_test(
            "Off-Beaten-Path Only Filter Test",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success:
            activities = response.get('activities', [])
            off_beaten_activities = 0
            
            for activity in activities:
                is_off_beaten = activity.get('is_off_beaten_path', False)
                if is_off_beaten:
                    off_beaten_activities += 1
            
            print(f"      Off-beaten-path activities: {off_beaten_activities}/{len(activities)}")
            
            # ALL activities should be off-beaten-path if filter works
            if off_beaten_activities < len(activities):
                print(f"      ❌ show_only_off_beaten_path=True but {len(activities) - off_beaten_activities} activities are not off-beaten-path")
                return False
            else:
                print(f"      ✅ Off-beaten-path only filtering working correctly")
        else:
            return False
        
        return True

    def test_non_premium_user_behavior(self):
        """Test behavior with non-Premium user (should still calculate scores but limit features)"""
        print(f"\n👤 Testing Non-Premium User Behavior")
        print("=" * 60)
        
        # Test with regular user (no Premium filters)
        regular_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture", "gastronomy"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"regular_user_{int(time.time())}"
            # No premium_categories, premium_subcategories, or show_only_off_beaten_path
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": regular_profile
        }
        
        success, response = self.run_test(
            "Regular User Activity Generation",
            "POST",
            "generate-activities",
            200,
            data=request_data
        )
        
        if success:
            activities = response.get('activities', [])
            print(f"   Generated {len(activities)} activities for regular user")
            
            # Check if authenticity scores are still calculated
            activities_with_scores = 0
            activities_with_premium_fields = 0
            
            for activity in activities:
                authenticity_score = activity.get('authenticity_score', 0)
                if authenticity_score > 0:
                    activities_with_scores += 1
                
                # Check if Premium fields are present
                premium_category = activity.get('premium_category')
                premium_subcategory = activity.get('premium_subcategory')
                if premium_category or premium_subcategory:
                    activities_with_premium_fields += 1
            
            print(f"   Activities with authenticity scores: {activities_with_scores}/{len(activities)}")
            print(f"   Activities with Premium fields: {activities_with_premium_fields}/{len(activities)}")
            
            # Authenticity scores should still be calculated for all users
            if activities_with_scores == 0:
                print(f"   ❌ Regular users should still get authenticity scores")
                return False
            else:
                print(f"   ✅ Authenticity scores calculated for regular users")
            
            # Premium fields should still be populated (just filtering is Premium)
            if activities_with_premium_fields == 0:
                print(f"   ❌ Premium fields should be populated for all users")
                return False
            else:
                print(f"   ✅ Premium fields populated for regular users")
            
            return True
        
        return False

    def run_all_premium_tests(self):
        """Run all Premium Phase 1 tests"""
        print("🚀 STARTING PREMIUM PHASE 1 FEATURES TESTING")
        print("=" * 80)
        
        tests = [
            ("Premium Categories Endpoint", self.test_premium_categories_endpoint),
            ("Off-Beaten-Path Info Endpoint", self.test_off_beaten_path_info_endpoint),
            ("Activity Generation with Premium Filters", self.test_activity_generation_with_premium_filters),
            ("Authenticity Scoring Algorithm", self.test_authenticity_scoring_algorithm),
            ("Premium Filters Application", self.test_premium_filters_application),
            ("Non-Premium User Behavior", self.test_non_premium_user_behavior)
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
        
        print(f"\n📊 PREMIUM PHASE 1 TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL PREMIUM PHASE 1 TESTS PASSED!")
            print("✅ Premium categories endpoint working correctly")
            print("✅ Off-beaten-path algorithm info endpoint working")
            print("✅ Activity generation with Premium filters working")
            print("✅ Authenticity scoring algorithm functioning")
            print("✅ Premium filters being applied correctly")
            print("✅ Non-Premium users still get authenticity scores")
            return True
        else:
            print("❌ SOME PREMIUM PHASE 1 TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            return False

if __name__ == "__main__":
    print("🌟 PREMIUM PHASE 1 FEATURES TESTING")
    print("Testing Premium categories, off-beaten-path algorithm, and activity filters")
    print("=" * 80)
    
    tester = PremiumPhase1Tester()
    success = tester.run_all_premium_tests()
    
    if success:
        print("\n🎉 ALL PREMIUM PHASE 1 FEATURES ARE WORKING CORRECTLY!")
        sys.exit(0)
    else:
        print("\n❌ PREMIUM PHASE 1 FEATURES HAVE ISSUES THAT NEED ATTENTION")
        sys.exit(1)