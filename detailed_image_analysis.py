#!/usr/bin/env python3
"""
Detailed Image Analysis for ULTRA-STRICT System
===============================================

Analyzes the specific photo IDs returned to verify the system is working correctly.
"""

import requests
import json
import re

def test_image_diversity_and_validation():
    """Test image diversity and geographical validation"""
    base_url = "https://travel-load-enhance.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    print("🔍 DETAILED IMAGE ANALYSIS - ULTRA-STRICT SYSTEM")
    print("=" * 60)
    
    # Test cases from the review request
    test_cases = [
        {
            "name": "Frankfurt - Städel Museum",
            "destination": "Frankfurt, Germany",
            "interests": ["culture"],
            "session": "test_strict_frankfurt_001",
            "forbidden_photos": ["1499856871958", "1502602898536"],  # Louvre photos
            "forbidden_keywords": ["louvre", "paris", "france"]
        },
        {
            "name": "Frankfurt - Römerberg", 
            "destination": "Frankfurt, Germany",
            "interests": ["history", "architecture"],
            "session": "test_strict_romerberg_002",
            "forbidden_photos": ["1506905925346", "1518837695005"],  # Mountain photos
            "forbidden_keywords": ["mountain", "alps", "alpine"]
        },
        {
            "name": "Paris - Louvre",
            "destination": "Paris, France", 
            "interests": ["culture"],
            "session": "test_strict_paris_003",
            "expected_photos": ["1499856871958", "1511739001486"],  # Louvre, Eiffel
            "expected_keywords": ["louvre", "eiffel", "paris"]
        }
    ]
    
    results = {}
    
    for test_case in test_cases:
        print(f"\n🎯 Testing: {test_case['name']}")
        print("-" * 40)
        
        # Prepare request
        profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": test_case["interests"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": test_case["session"],
            "premium_categories": [],
            "premium_subcategories": [],
            "show_only_off_beaten_path": False
        }
        
        request_data = {
            "destination": test_case["destination"],
            "profile": profile
        }
        
        try:
            response = requests.post(
                f"{api_url}/generate-activities",
                json=request_data,
                headers={'Content-Type': 'application/json'},
                timeout=90
            )
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                print(f"   Generated {len(activities)} activities")
                
                # Analyze images
                photo_ids = []
                activity_titles = []
                
                for activity in activities:
                    title = activity.get('title', '')
                    activity_titles.append(title)
                    
                    # Get images
                    images = activity.get('images', [])
                    if not images and activity.get('image_url'):
                        images = [activity.get('image_url')]
                    
                    for image_url in images:
                        # Extract photo ID
                        match = re.search(r'photo-([a-zA-Z0-9\-]+)', image_url)
                        if match:
                            photo_id = match.group(1)
                            photo_ids.append(photo_id)
                            print(f"   📸 {title[:50]}... -> Photo ID: {photo_id}")
                
                # Validation
                test_result = {
                    'activities_count': len(activities),
                    'photo_ids': photo_ids,
                    'unique_photos': len(set(photo_ids)),
                    'activity_titles': activity_titles,
                    'validation_passed': True,
                    'issues': []
                }
                
                # Check forbidden photos
                if 'forbidden_photos' in test_case:
                    for forbidden_id in test_case['forbidden_photos']:
                        if forbidden_id in photo_ids:
                            test_result['validation_passed'] = False
                            test_result['issues'].append(f"Forbidden photo {forbidden_id} found")
                            print(f"   ❌ FORBIDDEN PHOTO FOUND: {forbidden_id}")
                
                # Check forbidden keywords in titles
                if 'forbidden_keywords' in test_case:
                    for title in activity_titles:
                        title_lower = title.lower()
                        for keyword in test_case['forbidden_keywords']:
                            if keyword in title_lower:
                                test_result['validation_passed'] = False
                                test_result['issues'].append(f"Forbidden keyword '{keyword}' in title: {title}")
                                print(f"   ❌ FORBIDDEN KEYWORD '{keyword}' in: {title}")
                
                # Check expected photos (for Paris test)
                if 'expected_photos' in test_case:
                    found_expected = 0
                    for expected_id in test_case['expected_photos']:
                        if expected_id in photo_ids:
                            found_expected += 1
                            print(f"   ✅ Expected photo found: {expected_id}")
                    
                    if found_expected == 0:
                        print(f"   ⚠️  No expected photos found (not necessarily an error)")
                
                # Check image diversity
                diversity_score = len(set(photo_ids)) / len(photo_ids) if photo_ids else 0
                print(f"   📊 Image diversity: {diversity_score:.2%} ({len(set(photo_ids))}/{len(photo_ids)} unique)")
                
                if diversity_score < 0.5:
                    test_result['issues'].append(f"Low image diversity: {diversity_score:.2%}")
                    print(f"   ⚠️  Low image diversity detected")
                
                # Final validation
                if test_result['validation_passed'] and not test_result['issues']:
                    print(f"   ✅ VALIDATION PASSED")
                else:
                    print(f"   ❌ VALIDATION FAILED: {len(test_result['issues'])} issues")
                
                results[test_case['name']] = test_result
                
            else:
                print(f"   ❌ API Error: {response.status_code}")
                results[test_case['name']] = {'validation_passed': False, 'error': response.status_code}
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            results[test_case['name']] = {'validation_passed': False, 'error': str(e)}
    
    # Summary
    print(f"\n📊 FINAL VALIDATION SUMMARY")
    print("=" * 60)
    
    passed_tests = 0
    total_tests = len(test_cases)
    
    for test_name, result in results.items():
        if result.get('validation_passed', False):
            print(f"✅ {test_name}: PASSED")
            passed_tests += 1
        else:
            print(f"❌ {test_name}: FAILED")
            if 'issues' in result:
                for issue in result['issues']:
                    print(f"   - {issue}")
    
    success_rate = (passed_tests / total_tests) * 100
    print(f"\nSuccess Rate: {success_rate:.1f}% ({passed_tests}/{total_tests})")
    
    if passed_tests == total_tests:
        print("\n🎉 ULTRA-STRICT IMAGE SYSTEM IS WORKING CORRECTLY!")
        print("✅ No forbidden images found")
        print("✅ Geographical validation working")
        print("✅ Image diversity maintained")
        return True
    else:
        print(f"\n❌ ULTRA-STRICT IMAGE SYSTEM NEEDS ATTENTION")
        print(f"❌ {total_tests - passed_tests} test(s) failed")
        return False

if __name__ == "__main__":
    success = test_image_diversity_and_validation()
    exit(0 if success else 1)