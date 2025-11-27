#!/usr/bin/env python3
"""
Backend Testing Script for TTT Travel App
Testing specific corrections: Images Unsplash diversity and Autocomplete multilingual translations
"""

import asyncio
import aiohttp
import json
import re
import sys
import time
from typing import Dict, List, Any, Optional
from urllib.parse import urlparse

# Backend URL from environment
BACKEND_URL = "https://travel-load-enhance.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.session = None
        self.test_results = []
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30))
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_test(self, test_name: str, status: str, details: str = ""):
        """Log test result"""
        result = {
            "test": test_name,
            "status": status,
            "details": details,
            "timestamp": time.strftime("%H:%M:%S")
        }
        self.test_results.append(result)
        
        status_emoji = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{status_emoji} {test_name}: {status}")
        if details:
            print(f"   {details}")
    
    def extract_photo_id(self, image_url: str) -> Optional[str]:
        """Extract Unsplash photo ID from URL"""
        if not image_url or "unsplash.com" not in image_url:
            return None
        
        # Extract photo ID from various Unsplash URL formats
        patterns = [
            r'photo-([a-zA-Z0-9_-]+)',  # Standard format
            r'/([a-zA-Z0-9_-]+)\?',     # ID before query params
            r'/([a-zA-Z0-9_-]+)$'       # ID at end of URL
        ]
        
        for pattern in patterns:
            match = re.search(pattern, image_url)
            if match:
                return match.group(1)
        
        return None
    
    async def test_generate_activities_image_diversity(self, destination: str, session_id: str) -> Dict[str, Any]:
        """Test 1: Generate activities and verify image diversity"""
        test_name = f"Generate Activities Image Diversity - {destination}"
        
        try:
            payload = {
                "destination": destination,
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture", "gastronomie"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": session_id,
                    "premium_categories": [],
                    "premium_subcategories": [],
                    "show_only_off_beaten_path": False
                }
            }
            
            async with self.session.post(f"{BACKEND_URL}/generate-activities", json=payload) as response:
                if response.status != 200:
                    error_text = await response.text()
                    self.log_test(test_name, "FAIL", f"HTTP {response.status}: {error_text}")
                    return {"success": False, "activities": []}
                
                data = await response.json()
                activities = data.get("activities", [])
                
                if len(activities) < 5:
                    self.log_test(test_name, "FAIL", f"Expected ≥5 activities, got {len(activities)}")
                    return {"success": False, "activities": activities}
                
                # Extract photo IDs from all activities
                photo_ids = []
                image_details = []
                
                for i, activity in enumerate(activities):
                    # Check both image_url (backward compatibility) and images array
                    images = []
                    if activity.get("image_url"):
                        images.append(activity["image_url"])
                    if activity.get("images"):
                        images.extend(activity["images"])
                    
                    for img_url in images:
                        photo_id = self.extract_photo_id(img_url)
                        if photo_id:
                            photo_ids.append(photo_id)
                            image_details.append({
                                "activity_index": i,
                                "activity_title": activity.get("title", "Unknown"),
                                "photo_id": photo_id,
                                "image_url": img_url
                            })
                
                # Check for duplicate photo IDs
                unique_photo_ids = set(photo_ids)
                duplicates = []
                
                for photo_id in unique_photo_ids:
                    count = photo_ids.count(photo_id)
                    if count > 1:
                        duplicate_activities = [detail for detail in image_details if detail["photo_id"] == photo_id]
                        duplicates.append({
                            "photo_id": photo_id,
                            "count": count,
                            "activities": duplicate_activities
                        })
                
                # Test results
                total_images = len(photo_ids)
                unique_images = len(unique_photo_ids)
                diversity_score = (unique_images / total_images * 100) if total_images > 0 else 0
                
                if len(duplicates) == 0:
                    self.log_test(test_name, "PASS", 
                        f"All {total_images} images are unique (100% diversity). Photo IDs: {list(unique_photo_ids)[:5]}...")
                else:
                    duplicate_details = []
                    for dup in duplicates:
                        titles = [act["activity_title"] for act in dup["activities"]]
                        duplicate_details.append(f"Photo ID '{dup['photo_id']}' used by: {', '.join(titles)}")
                    
                    self.log_test(test_name, "FAIL", 
                        f"Found {len(duplicates)} duplicate photo IDs ({diversity_score:.1f}% diversity). " +
                        "; ".join(duplicate_details))
                
                return {
                    "success": len(duplicates) == 0,
                    "activities": activities,
                    "total_images": total_images,
                    "unique_images": unique_images,
                    "diversity_score": diversity_score,
                    "duplicates": duplicates,
                    "photo_ids": list(unique_photo_ids)
                }
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
            return {"success": False, "activities": []}
    
    async def test_autocomplete_translations(self, query: str, language: str, expected_country: str) -> Dict[str, Any]:
        """Test 2: Autocomplete multilingual country translations"""
        test_name = f"Autocomplete Translation - {query} → {expected_country} ({language})"
        
        try:
            params = {
                "query": query,
                "language": language
            }
            
            async with self.session.get(f"{BACKEND_URL}/places/autocomplete", params=params) as response:
                if response.status != 200:
                    error_text = await response.text()
                    self.log_test(test_name, "FAIL", f"HTTP {response.status}: {error_text}")
                    return {"success": False, "predictions": []}
                
                data = await response.json()
                predictions = data.get("predictions", [])
                
                if not predictions:
                    self.log_test(test_name, "FAIL", "No predictions returned")
                    return {"success": False, "predictions": []}
                
                # Look for the expected country translation in any prediction
                found_translation = False
                matching_predictions = []
                
                for prediction in predictions:
                    description = prediction.get("description", "")
                    if expected_country.lower() in description.lower():
                        found_translation = True
                        matching_predictions.append(description)
                
                if found_translation:
                    self.log_test(test_name, "PASS", 
                        f"Found correct translation: {matching_predictions[0]}")
                else:
                    all_descriptions = [p.get("description", "") for p in predictions[:3]]
                    self.log_test(test_name, "FAIL", 
                        f"Expected '{expected_country}' not found. Got: {', '.join(all_descriptions)}")
                
                return {
                    "success": found_translation,
                    "predictions": predictions,
                    "matching_predictions": matching_predictions,
                    "expected_country": expected_country
                }
                
        except Exception as e:
            self.log_test(test_name, "FAIL", f"Exception: {str(e)}")
            return {"success": False, "predictions": []}
    
    async def run_comprehensive_tests(self):
        """Run all tests as specified in the review request"""
        print("🔍 TESTING BACKEND CORRECTIONS - Images Unsplash Diversity & Autocomplete Translations")
        print("=" * 80)
        
        # TEST 1: Generate activities for Paris and verify image diversity
        print("\n📍 TEST 1: Génération d'activités avec diversité d'images (Paris)")
        paris_result = await self.test_generate_activities_image_diversity(
            "Paris, France", 
            "test_diversity_001"
        )
        
        # TEST 2: Autocomplete multilingual translations
        print("\n🌍 TEST 2: Autocomplete multilingue - Pays enrichis")
        
        # 2A. Vienna → Autriche
        vienna_result = await self.test_autocomplete_translations("Vien", "fr", "Autriche")
        
        # 2B. Amsterdam → Pays-Bas  
        amsterdam_result = await self.test_autocomplete_translations("Amsterdam", "fr", "Pays-Bas")
        
        # 2C. Istanbul → Turquie
        istanbul_result = await self.test_autocomplete_translations("Istanbul", "fr", "Turquie")
        
        # TEST 3: Generate activities for Rome and verify image diversity
        print("\n📍 TEST 3: Diversité d'images - Autre destination (Rome)")
        rome_result = await self.test_generate_activities_image_diversity(
            "Rome, Italie", 
            "test_diversity_rome_001"
        )
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        passed_tests = sum(1 for result in self.test_results if result["status"] == "PASS")
        total_tests = len(self.test_results)
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        # Detailed results
        print("\n📋 DETAILED RESULTS:")
        for result in self.test_results:
            status_emoji = "✅" if result["status"] == "PASS" else "❌" if result["status"] == "FAIL" else "⚠️"
            print(f"{status_emoji} {result['test']}")
            if result["details"]:
                print(f"   └─ {result['details']}")
        
        # Critical findings
        print("\n🎯 CRITICAL FINDINGS:")
        
        # Image diversity analysis
        if paris_result.get("success") and rome_result.get("success"):
            print("✅ Image diversity system working correctly - no duplicate Photo IDs found")
        else:
            print("❌ Image diversity issues detected:")
            if not paris_result.get("success"):
                print(f"   - Paris: {len(paris_result.get('duplicates', []))} duplicate photo IDs")
            if not rome_result.get("success"):
                print(f"   - Rome: {len(rome_result.get('duplicates', []))} duplicate photo IDs")
        
        # Translation analysis
        translation_tests = [vienna_result, amsterdam_result, istanbul_result]
        successful_translations = sum(1 for t in translation_tests if t.get("success"))
        
        if successful_translations == 3:
            print("✅ Autocomplete translations working correctly for all tested countries")
        else:
            print(f"❌ Autocomplete translation issues: {3-successful_translations}/3 tests failed")
            if not vienna_result.get("success"):
                print("   - Vienna → Autriche translation missing")
            if not amsterdam_result.get("success"):
                print("   - Amsterdam → Pays-Bas translation missing")
            if not istanbul_result.get("success"):
                print("   - Istanbul → Turquie translation missing")
        
        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "success_rate": passed_tests/total_tests*100,
            "image_diversity_working": paris_result.get("success") and rome_result.get("success"),
            "translations_working": successful_translations == 3,
            "detailed_results": self.test_results
        }

async def main():
    """Main test execution"""
    async with BackendTester() as tester:
        results = await tester.run_comprehensive_tests()
        
        # Exit with appropriate code
        if results["success_rate"] == 100:
            print("\n🎉 ALL TESTS PASSED!")
            sys.exit(0)
        else:
            print(f"\n⚠️ {results['total_tests'] - results['passed_tests']} TESTS FAILED")
            sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())