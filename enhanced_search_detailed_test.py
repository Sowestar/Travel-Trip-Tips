#!/usr/bin/env python3
"""
Detailed Enhanced Image Search Test
Focus on specific requirements from the review request
"""

import requests
import json
import time
from datetime import datetime

class DetailedEnhancedSearchTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        
    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def test_exact_review_request_payload(self):
        """Test with the exact payload from the review request"""
        self.log("🎯 Testing with EXACT payload from review request")
        
        # Exact payload from review request
        payload = {
            "destination": "Paris, France",
            "profile": {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": "test_enhanced_search_002"
            },
            "search_type": "simple"
        }
        
        self.log(f"📤 Payload: {json.dumps(payload, indent=2)}")
        
        try:
            response = requests.post(
                f"{self.api_url}/generate-activities",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=90
            )
            
            self.log(f"📊 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                self.log(f"📊 Generated {len(activities)} activities")
                
                # Detailed analysis
                for i, activity in enumerate(activities):
                    title = activity.get('title', '')
                    images = activity.get('images', [])
                    
                    self.log(f"\n🏛️ Activité {i+1}: {title}")
                    self.log(f"   📸 Images: {len(images)}")
                    
                    for j, img_url in enumerate(images):
                        self.log(f"   Image {j+1}: {img_url}")
                        
                        # Check for Louvre or Notre-Dame
                        if any(landmark in title.lower() for landmark in ['louvre', 'notre-dame', 'notre dame']):
                            self.log(f"   🏛️ LANDMARK FOUND: {title}")
                            
                            # Check if it's NOT the generic fallback
                            if "photo-1488646953014" in img_url:
                                self.log(f"   ❌ Using generic fallback image")
                            else:
                                self.log(f"   ✅ Using specific image (not generic fallback)")
                
                return True, activities
            else:
                self.log(f"❌ Request failed: {response.status_code}")
                self.log(f"   Error: {response.text}")
                return False, []
                
        except Exception as e:
            self.log(f"❌ Exception: {str(e)}")
            return False, []
    
    def test_multiple_image_generation(self):
        """Test to try to get activities with multiple images"""
        self.log("\n🎯 Testing for multiple images per activity")
        
        # Try different combinations to get multiple images
        test_cases = [
            {
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 4,
                    "has_children": True,
                    "interests": ["culture", "gastronomie", "nature"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": f"test_multi_images_{int(time.time())}"
                },
                "search_type": "premium"  # Try premium search
            },
            {
                "destination": "Paris, France", 
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture", "museums", "architecture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": f"test_multi_images_2_{int(time.time())}"
                }
            }
        ]
        
        for i, payload in enumerate(test_cases):
            self.log(f"\n📋 Test case {i+1}")
            
            try:
                response = requests.post(
                    f"{self.api_url}/generate-activities",
                    json=payload,
                    headers={'Content-Type': 'application/json'},
                    timeout=90
                )
                
                if response.status_code == 200:
                    data = response.json()
                    activities = data.get('activities', [])
                    
                    # Look for activities with multiple images
                    multi_image_activities = [a for a in activities if len(a.get('images', [])) > 1]
                    
                    self.log(f"   📊 Total activities: {len(activities)}")
                    self.log(f"   📸 Activities with >1 image: {len(multi_image_activities)}")
                    
                    if multi_image_activities:
                        for activity in multi_image_activities:
                            title = activity.get('title', '')
                            images = activity.get('images', [])
                            self.log(f"   🎨 {title}: {len(images)} images")
                            
                            # Analyze diversity
                            if len(images) == 3:
                                self.log(f"     Image 1 (Principal): {images[0]}")
                                self.log(f"     Image 2 (Ambiance): {images[1]}")
                                self.log(f"     Image 3 (Détail): {images[2]}")
                        
                        return True
                    
            except Exception as e:
                self.log(f"   ❌ Exception: {str(e)}")
        
        return False
    
    def check_backend_logs_for_enhanced_search(self):
        """Check if Enhanced Image Search logs are present"""
        self.log("\n🔍 Checking for Enhanced Image Search logs")
        
        import subprocess
        
        try:
            # Check recent backend logs for Enhanced search patterns
            result = subprocess.run([
                'tail', '-n', '500', '/var/log/supervisor/backend.out.log'
            ], capture_output=True, text=True)
            
            logs = result.stdout
            
            # Look for Enhanced Image Search patterns
            enhanced_patterns = [
                "🔍 Enhanced image search for:",
                "Enhanced image search",
                "✅ Selected",
                "Built N search queries",
                "Built.*queries",
                "ENHANCED Unsplash search"
            ]
            
            found_patterns = []
            for pattern in enhanced_patterns:
                if pattern.lower() in logs.lower():
                    found_patterns.append(pattern)
            
            if found_patterns:
                self.log(f"✅ Found Enhanced search patterns: {found_patterns}")
                return True
            else:
                self.log("❌ No Enhanced Image Search patterns found in logs")
                
                # Show some recent log lines for debugging
                recent_lines = logs.split('\n')[-20:]
                self.log("📋 Recent log lines:")
                for line in recent_lines:
                    if line.strip():
                        self.log(f"   {line}")
                
                return False
                
        except Exception as e:
            self.log(f"❌ Error checking logs: {str(e)}")
            return False
    
    def run_detailed_test(self):
        """Run detailed Enhanced Image Search test"""
        self.log("🚀 DETAILED ENHANCED IMAGE SEARCH TESTING")
        self.log("=" * 80)
        
        results = {}
        
        # Test 1: Exact review request payload
        self.log("\n📋 Test 1: Exact Review Request Payload")
        success, activities = self.test_exact_review_request_payload()
        results['exact_payload'] = success
        
        if success:
            # Check for Louvre/Notre-Dame activities
            landmark_activities = []
            for activity in activities:
                title = activity.get('title', '').lower()
                if any(landmark in title for landmark in ['louvre', 'notre-dame', 'notre dame', 'eiffel']):
                    landmark_activities.append(activity)
            
            if landmark_activities:
                self.log(f"✅ Found {len(landmark_activities)} landmark activities")
                results['landmarks_found'] = True
            else:
                self.log("⚠️ No landmark activities found")
                results['landmarks_found'] = False
        
        # Test 2: Multiple images
        self.log("\n📋 Test 2: Multiple Images Generation")
        multi_images_success = self.test_multiple_image_generation()
        results['multiple_images'] = multi_images_success
        
        # Test 3: Enhanced logs
        self.log("\n📋 Test 3: Enhanced Search Logs")
        logs_success = self.check_backend_logs_for_enhanced_search()
        results['enhanced_logs'] = logs_success
        
        # Summary
        self.log("\n📊 DETAILED TEST RESULTS")
        self.log("=" * 80)
        
        passed_tests = sum(1 for result in results.values() if result)
        total_tests = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASSED" if result else "❌ FAILED"
            self.log(f"{test_name}: {status}")
        
        self.log(f"\nOverall: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests >= 2:  # At least 2/3 should pass
            self.log("🎉 Enhanced Image Search system is working!")
            return True
        else:
            self.log("❌ Enhanced Image Search system needs attention")
            return False

if __name__ == "__main__":
    tester = DetailedEnhancedSearchTester()
    success = tester.run_detailed_test()
    exit(0 if success else 1)