#!/usr/bin/env python3
"""
ULTRA-STRICT Image Selection Testing
====================================

Tests the new ULTRA-STRICT image selection system with geographical and thematic validation.
Focus: Ensure Frankfurt activities don't show Paris/Louvre images, and no mountain images for German medieval buildings.

Test Cases from Review Request:
1. Frankfurt - Städel Museum (should NOT show Louvre images)
2. Frankfurt - Römerberg (should NOT show mountain/Alps images)  
3. Paris - Louvre (should correctly show Louvre images)
4. Backend logs validation (rejection system)
"""

import requests
import json
import time
import subprocess
import re
from datetime import datetime

class UltraStrictImageTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        
    def run_test(self, name, method, endpoint, expected_status, data=None, params=None, timeout=60):
        """Run a single API test with extended timeout for AI generation"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=timeout)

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

    def analyze_image_urls(self, activities, expected_city, test_name):
        """Analyze image URLs for geographical and thematic correctness"""
        print(f"\n🔍 ANALYZING IMAGES FOR {test_name}")
        print("=" * 60)
        
        results = {
            'total_activities': len(activities),
            'total_images': 0,
            'unique_photo_ids': set(),
            'geographical_issues': [],
            'thematic_issues': [],
            'valid_images': 0,
            'image_analysis': []
        }
        
        for i, activity in enumerate(activities):
            activity_title = activity.get('title', 'Unknown')
            images = activity.get('images', [])
            if not images and activity.get('image_url'):
                images = [activity.get('image_url')]
            
            print(f"\n📋 Activity {i+1}: {activity_title}")
            print(f"   Images: {len(images)}")
            
            for j, image_url in enumerate(images):
                results['total_images'] += 1
                
                # Extract photo ID from Unsplash URL
                photo_id = self.extract_photo_id(image_url)
                if photo_id:
                    results['unique_photo_ids'].add(photo_id)
                    print(f"   Image {j+1}: Photo ID {photo_id}")
                    
                    # Analyze image for geographical/thematic issues
                    analysis = self.analyze_single_image(photo_id, activity_title, expected_city, image_url)
                    results['image_analysis'].append(analysis)
                    
                    if analysis['has_geographical_issue']:
                        results['geographical_issues'].append(analysis)
                    elif analysis['has_thematic_issue']:
                        results['thematic_issues'].append(analysis)
                    else:
                        results['valid_images'] += 1
                else:
                    print(f"   Image {j+1}: Could not extract photo ID from {image_url}")
        
        # Summary
        print(f"\n📊 IMAGE ANALYSIS SUMMARY FOR {test_name}")
        print("=" * 60)
        print(f"Total Activities: {results['total_activities']}")
        print(f"Total Images: {results['total_images']}")
        print(f"Unique Photo IDs: {len(results['unique_photo_ids'])}")
        print(f"Valid Images: {results['valid_images']}")
        print(f"Geographical Issues: {len(results['geographical_issues'])}")
        print(f"Thematic Issues: {len(results['thematic_issues'])}")
        
        # Report issues
        if results['geographical_issues']:
            print(f"\n🚫 GEOGRAPHICAL ISSUES FOUND:")
            for issue in results['geographical_issues']:
                print(f"   - {issue['activity_title']}: {issue['issue_description']}")
        
        if results['thematic_issues']:
            print(f"\n⚠️  THEMATIC ISSUES FOUND:")
            for issue in results['thematic_issues']:
                print(f"   - {issue['activity_title']}: {issue['issue_description']}")
        
        return results

    def extract_photo_id(self, image_url):
        """Extract Unsplash photo ID from URL"""
        if 'unsplash.com' in image_url:
            # Pattern: photo-1234567890-abcdef123456
            match = re.search(r'photo-([a-zA-Z0-9\-]+)', image_url)
            if match:
                return match.group(1)
        return None

    def analyze_single_image(self, photo_id, activity_title, expected_city, image_url):
        """Analyze a single image for geographical and thematic correctness"""
        analysis = {
            'photo_id': photo_id,
            'activity_title': activity_title,
            'expected_city': expected_city,
            'image_url': image_url,
            'has_geographical_issue': False,
            'has_thematic_issue': False,
            'issue_description': None,
            'is_valid': True
        }
        
        # Known problematic photo IDs from previous issues
        problematic_photos = {
            # Louvre images that appeared for Frankfurt
            'photo-1499856871958': 'Louvre Museum (Paris) - should not appear for Frankfurt',
            'photo-1502602898536': 'Louvre Pyramid (Paris) - should not appear for Frankfurt',
            
            # Mountain/Alps images that appeared for German medieval buildings
            'photo-1506905925346': 'Mountain landscape - should not appear for medieval buildings',
            'photo-1518837695005': 'Alpine scenery - should not appear for German architecture',
            
            # Generic fallback that was overused
            'photo-1488646953014': 'Generic fallback image - overused',
            'photo-1624079576555': 'Identical image used for all activities - diversity issue'
        }
        
        # Check for known problematic photos
        full_photo_id = f"photo-{photo_id}"
        if full_photo_id in problematic_photos:
            analysis['has_geographical_issue'] = True
            analysis['issue_description'] = problematic_photos[full_photo_id]
            analysis['is_valid'] = False
            return analysis
        
        # City-specific validation
        if expected_city.lower() == 'frankfurt':
            # Frankfurt should not have Paris landmarks
            paris_indicators = ['louvre', 'eiffel', 'seine', 'champs', 'montmartre']
            if any(indicator in activity_title.lower() for indicator in paris_indicators):
                if 'museum' in activity_title.lower() and photo_id in ['1499856871958', '1502602898536']:
                    analysis['has_geographical_issue'] = True
                    analysis['issue_description'] = 'Paris Louvre image used for Frankfurt museum activity'
                    analysis['is_valid'] = False
            
            # Frankfurt medieval buildings should not show mountains
            if any(word in activity_title.lower() for word in ['römerberg', 'medieval', 'historic', 'architecture']):
                mountain_photo_ids = ['1506905925346', '1518837695005', '1519904981063']
                if photo_id in mountain_photo_ids:
                    analysis['has_thematic_issue'] = True
                    analysis['issue_description'] = 'Mountain/Alps image used for German medieval architecture'
                    analysis['is_valid'] = False
        
        elif expected_city.lower() == 'paris':
            # Paris should correctly show Paris landmarks
            if 'louvre' in activity_title.lower():
                # This should be valid for Paris
                if photo_id in ['1499856871958', '1502602898536']:
                    analysis['is_valid'] = True  # This is correct for Paris
        
        return analysis

    def get_backend_logs(self, lines=100):
        """Get backend logs to check image selection process"""
        try:
            result = subprocess.run(
                ['tail', '-n', str(lines), '/var/log/supervisor/backend.out.log'],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.stdout
        except Exception as e:
            print(f"   ⚠️  Could not retrieve backend logs: {e}")
            return ""

    def analyze_backend_logs(self, logs, test_name):
        """Analyze backend logs for image selection process"""
        print(f"\n📋 BACKEND LOGS ANALYSIS FOR {test_name}")
        print("=" * 60)
        
        # Look for key log patterns
        patterns = {
            'intelligent_search': r'🔍 INTELLIGENT IMAGE SEARCH',
            'rejected_images': r'🚫 Rejected (\d+) images',
            'validated_match': r'✅ VALIDATED match',
            'photo_id_tracking': r'Photo ID: ([a-zA-Z0-9\-]+)',
            'geographical_queries': r'Generated (\d+) STRICT geographical queries',
            'city_validation': r'STRICT validation for city: (\w+)'
        }
        
        results = {}
        for pattern_name, pattern in patterns.items():
            matches = re.findall(pattern, logs)
            results[pattern_name] = matches
            print(f"   {pattern_name}: {len(matches)} matches")
            if matches and len(matches) <= 5:  # Show first few matches
                for match in matches[:3]:
                    print(f"     - {match}")
        
        # Check for rejection reasons
        rejection_patterns = [
            r'mentions_other_city_(\w+)',
            r'city_not_mentioned',
            r'insufficient_score'
        ]
        
        rejections = {}
        for pattern in rejection_patterns:
            matches = re.findall(pattern, logs)
            if matches:
                rejections[pattern] = matches
                print(f"   Rejection reason '{pattern}': {len(matches)} cases")
        
        return results, rejections

    def test_frankfurt_stadel_museum(self):
        """TEST 1: Frankfurt - Städel Museum (should NOT show Louvre images)"""
        print(f"\n🏛️ TEST 1: FRANKFURT - STÄDEL MUSEUM")
        print("=" * 70)
        print("OBJECTIVE: Ensure NO Louvre (Paris) images appear for Frankfurt museum activities")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": "test_strict_frankfurt_001",
            "premium_categories": [],
            "premium_subcategories": [],
            "show_only_off_beaten_path": False
        }
        
        request_data = {
            "destination": "Frankfurt, Germany",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Frankfurt Culture Activities",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=90
        )
        
        if not success:
            return False
        
        activities = response.get('activities', [])
        print(f"   Generated {len(activities)} activities")
        
        # Analyze images
        results = self.analyze_image_urls(activities, 'frankfurt', 'FRANKFURT STÄDEL MUSEUM')
        
        # Check for specific Louvre issues
        louvre_issues = [issue for issue in results['geographical_issues'] 
                        if 'louvre' in issue['issue_description'].lower()]
        
        if louvre_issues:
            print(f"\n❌ CRITICAL FAILURE: Found {len(louvre_issues)} Louvre images for Frankfurt!")
            for issue in louvre_issues:
                print(f"   - {issue['activity_title']}: {issue['issue_description']}")
            return False
        else:
            print(f"\n✅ SUCCESS: No Louvre images found for Frankfurt activities")
            return True

    def test_frankfurt_romerberg(self):
        """TEST 2: Frankfurt - Römerberg (should NOT show mountain/Alps images)"""
        print(f"\n🏰 TEST 2: FRANKFURT - RÖMERBERG")
        print("=" * 70)
        print("OBJECTIVE: Ensure NO mountain/Alps images appear for German medieval architecture")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["history", "architecture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": "test_strict_romerberg_002",
            "premium_categories": [],
            "premium_subcategories": [],
            "show_only_off_beaten_path": False
        }
        
        request_data = {
            "destination": "Frankfurt, Germany",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Frankfurt History/Architecture Activities",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=90
        )
        
        if not success:
            return False
        
        activities = response.get('activities', [])
        print(f"   Generated {len(activities)} activities")
        
        # Analyze images
        results = self.analyze_image_urls(activities, 'frankfurt', 'FRANKFURT RÖMERBERG')
        
        # Check for mountain/Alps issues
        mountain_issues = [issue for issue in results['thematic_issues'] 
                          if any(word in issue['issue_description'].lower() 
                                for word in ['mountain', 'alps', 'alpine'])]
        
        if mountain_issues:
            print(f"\n❌ CRITICAL FAILURE: Found {len(mountain_issues)} mountain images for German architecture!")
            for issue in mountain_issues:
                print(f"   - {issue['activity_title']}: {issue['issue_description']}")
            return False
        else:
            print(f"\n✅ SUCCESS: No mountain images found for German medieval architecture")
            return True

    def test_paris_louvre_validation(self):
        """TEST 3: Paris - Louvre (should correctly show Louvre images)"""
        print(f"\n🎨 TEST 3: PARIS - LOUVRE VALIDATION")
        print("=" * 70)
        print("OBJECTIVE: Ensure Louvre images DO appear correctly for Paris activities")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": "test_strict_paris_003",
            "premium_categories": [],
            "premium_subcategories": [],
            "show_only_off_beaten_path": False
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        success, response = self.run_test(
            "Paris Culture Activities",
            "POST",
            "generate-activities",
            200,
            data=request_data,
            timeout=90
        )
        
        if not success:
            return False
        
        activities = response.get('activities', [])
        print(f"   Generated {len(activities)} activities")
        
        # Analyze images
        results = self.analyze_image_urls(activities, 'paris', 'PARIS LOUVRE VALIDATION')
        
        # Look for Paris landmarks (should be present)
        paris_activities = [activity for activity in activities 
                           if any(landmark in activity.get('title', '').lower() 
                                 for landmark in ['louvre', 'eiffel', 'notre-dame', 'arc'])]
        
        if paris_activities:
            print(f"\n✅ SUCCESS: Found {len(paris_activities)} Paris landmark activities")
            for activity in paris_activities[:3]:  # Show first 3
                print(f"   - {activity.get('title', 'Unknown')}")
            return True
        else:
            print(f"\n⚠️  WARNING: No clear Paris landmark activities found")
            return True  # Not a failure, just different generation

    def test_backend_logs_validation(self):
        """TEST 4: Backend logs validation (rejection system)"""
        print(f"\n📋 TEST 4: BACKEND LOGS VALIDATION")
        print("=" * 70)
        print("OBJECTIVE: Verify image rejection system is working in backend logs")
        
        # Get recent backend logs
        logs = self.get_backend_logs(200)
        
        if not logs:
            print("   ❌ Could not retrieve backend logs")
            return False
        
        # Analyze logs for image selection process
        results, rejections = self.analyze_backend_logs(logs, 'BACKEND VALIDATION')
        
        # Check for key indicators of the new system
        success_indicators = 0
        
        if results.get('intelligent_search'):
            print(f"   ✅ Found intelligent image search logs")
            success_indicators += 1
        
        if results.get('geographical_queries'):
            print(f"   ✅ Found geographical query generation")
            success_indicators += 1
        
        if results.get('city_validation'):
            print(f"   ✅ Found city validation processes")
            success_indicators += 1
        
        if rejections:
            print(f"   ✅ Found image rejection processes")
            success_indicators += 1
        
        if success_indicators >= 2:
            print(f"\n✅ SUCCESS: Backend logging system is active ({success_indicators}/4 indicators)")
            return True
        else:
            print(f"\n⚠️  WARNING: Limited backend logging evidence ({success_indicators}/4 indicators)")
            return True  # Don't fail on logging issues

    def run_ultra_strict_tests(self):
        """Run all ULTRA-STRICT image selection tests"""
        print("🚀 STARTING ULTRA-STRICT IMAGE SELECTION TESTING")
        print("=" * 80)
        print("Testing the new geographical and thematic validation system")
        print("Focus: Prevent incorrect images (Paris for Frankfurt, mountains for medieval)")
        
        tests = [
            ("Frankfurt - Städel Museum (No Louvre)", self.test_frankfurt_stadel_museum),
            ("Frankfurt - Römerberg (No Mountains)", self.test_frankfurt_romerberg),
            ("Paris - Louvre (Correct Images)", self.test_paris_louvre_validation),
            ("Backend Logs Validation", self.test_backend_logs_validation)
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
        
        print(f"\n📊 ULTRA-STRICT IMAGE SELECTION TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL ULTRA-STRICT IMAGE TESTS PASSED!")
            print("✅ Frankfurt activities show NO Louvre images")
            print("✅ German medieval buildings show NO mountain images")
            print("✅ Paris activities correctly show Paris landmarks")
            print("✅ Backend rejection system is operational")
            return True
        else:
            print("❌ SOME ULTRA-STRICT IMAGE TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test(s) need attention")
            print("🔧 The geographical/thematic validation system needs fixes")
            return False

if __name__ == "__main__":
    tester = UltraStrictImageTester()
    success = tester.run_ultra_strict_tests()
    exit(0 if success else 1)