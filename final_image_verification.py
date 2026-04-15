#!/usr/bin/env python3
"""
Verification finale que le système d'images fonctionne correctement
après les corrections apportées au système ultime de Jerusalem.

Test sur plusieurs destinations pour confirmer la stabilité.
"""

import asyncio
import aiohttp
import json
import time
import logging
import os

# Configuration
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://seo-migration-prod.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FinalImageVerification:
    def __init__(self):
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120))
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def test_destination(self, destination: str, interests: list, session_id: str):
        """Test une destination spécifique"""
        logger.info(f"🌍 Testing {destination}...")
        
        payload = {
            "destination": destination,
            "profile": {
                "travelers_count": 2,
                "has_children": False,
                "interests": interests,
                "language": "fr",
                "transport_mode": "walking",
                "user_session": session_id
            }
        }
        
        start_time = time.time()
        
        try:
            async with self.session.post(
                f"{API_BASE}/generate-activities",
                json=payload,
                headers={'Content-Type': 'application/json'}
            ) as response:
                
                response_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    activities = data.get('activities', [])
                    
                    # Analyze images
                    analysis = self.analyze_images(activities)
                    
                    return {
                        'status': 'success',
                        'destination': destination,
                        'activities_count': len(activities),
                        'response_time': round(response_time, 2),
                        'analysis': analysis
                    }
                else:
                    error_text = await response.text()
                    return {
                        'status': 'error',
                        'destination': destination,
                        'error': f"HTTP {response.status}: {error_text[:200]}"
                    }
                    
        except Exception as e:
            return {
                'status': 'exception',
                'destination': destination,
                'error': str(e)
            }

    def analyze_images(self, activities):
        """Analyser la qualité des images"""
        if not activities:
            return {
                'total_images': 0,
                'unique_images': 0,
                'fallback_count': 0,
                'problematic_image_count': 0,
                'quality_score': 0
            }
        
        all_images = []
        fallback_count = 0
        problematic_count = 0
        
        # Problematic image ID from Jerusalem issue
        problematic_image = "photo-1469854523086"
        
        for activity in activities:
            activity_images = []
            
            if activity.get('image_url'):
                activity_images.append(activity['image_url'])
            if activity.get('images'):
                activity_images.extend(activity['images'])
            
            all_images.extend(activity_images)
            
            # Check for fallback/problematic images
            for img in activity_images:
                if 'fallback' in str(img).lower() or problematic_image in str(img):
                    if problematic_image in str(img):
                        problematic_count += 1
                    else:
                        fallback_count += 1
                    break  # Count once per activity
        
        unique_images = len(set(all_images))
        total_images = len(all_images)
        
        # Calculate quality score
        quality_score = 100
        if problematic_count > 0:
            quality_score -= (problematic_count / len(activities)) * 50
        if fallback_count > 0:
            quality_score -= (fallback_count / len(activities)) * 30
        if unique_images < total_images:
            quality_score -= ((total_images - unique_images) / total_images) * 20
        
        quality_score = max(0, min(100, quality_score))
        
        return {
            'total_images': total_images,
            'unique_images': unique_images,
            'fallback_count': fallback_count,
            'problematic_image_count': problematic_count,
            'quality_score': round(quality_score, 1),
            'has_problematic_image': problematic_count > 0
        }

    async def run_verification(self):
        """Exécuter la vérification complète"""
        logger.info("🚀 Starting Final Image System Verification...")
        logger.info("=" * 60)
        
        # Test destinations
        test_cases = [
            {"destination": "Jerusalem, Israel", "interests": ["culture"], "session": "final_test_jerusalem_001"},
            {"destination": "Naples, Italy", "interests": ["gastronomy"], "session": "final_test_naples_002"},
            {"destination": "Marrakech, Morocco", "interests": ["culture"], "session": "final_test_marrakech_003"},
            {"destination": "Sydney, Australia", "interests": ["nature"], "session": "final_test_sydney_004"},
        ]
        
        results = []
        
        for test_case in test_cases:
            result = await self.test_destination(
                test_case["destination"],
                test_case["interests"],
                test_case["session"]
            )
            results.append(result)
            
            if result['status'] == 'success':
                analysis = result['analysis']
                logger.info(f"✅ {result['destination']}: {result['activities_count']} activities")
                logger.info(f"   📸 Images: {analysis['unique_images']}/{analysis['total_images']} unique")
                logger.info(f"   🎯 Quality: {analysis['quality_score']}%")
                logger.info(f"   🚫 Problematic: {analysis['problematic_image_count']}")
                logger.info(f"   ⏱️ Time: {result['response_time']}s")
                
                if analysis['has_problematic_image']:
                    logger.warning(f"   ⚠️ Still using problematic image!")
                else:
                    logger.info(f"   ✅ No problematic images")
            else:
                logger.error(f"❌ {result['destination']}: {result.get('error', 'Unknown error')}")
        
        # Generate summary
        await self.generate_summary(results)

    async def generate_summary(self, results):
        """Générer le résumé final"""
        logger.info("\n" + "=" * 60)
        logger.info("📊 FINAL VERIFICATION SUMMARY")
        logger.info("=" * 60)
        
        successful_tests = [r for r in results if r['status'] == 'success']
        total_tests = len(results)
        
        logger.info(f"🎯 Success Rate: {len(successful_tests)}/{total_tests} ({len(successful_tests)/total_tests*100:.1f}%)")
        
        if successful_tests:
            # Overall statistics
            total_activities = sum(r['activities_count'] for r in successful_tests)
            avg_quality = sum(r['analysis']['quality_score'] for r in successful_tests) / len(successful_tests)
            total_problematic = sum(r['analysis']['problematic_image_count'] for r in successful_tests)
            avg_response_time = sum(r['response_time'] for r in successful_tests) / len(successful_tests)
            
            logger.info(f"📊 Overall Statistics:")
            logger.info(f"   - Total activities generated: {total_activities}")
            logger.info(f"   - Average quality score: {avg_quality:.1f}%")
            logger.info(f"   - Total problematic images: {total_problematic}")
            logger.info(f"   - Average response time: {avg_response_time:.1f}s")
            
            # Check if Jerusalem issue is resolved
            jerusalem_result = next((r for r in successful_tests if 'Jerusalem' in r['destination']), None)
            if jerusalem_result:
                jerusalem_analysis = jerusalem_result['analysis']
                logger.info(f"\n🏛️ JERUSALEM SPECIFIC RESULTS:")
                logger.info(f"   - Activities: {jerusalem_result['activities_count']}")
                logger.info(f"   - Quality score: {jerusalem_analysis['quality_score']}%")
                logger.info(f"   - Problematic images: {jerusalem_analysis['problematic_image_count']}")
                logger.info(f"   - Fallback images: {jerusalem_analysis['fallback_count']}")
                
                if jerusalem_analysis['problematic_image_count'] == 0:
                    logger.info(f"   ✅ JERUSALEM ISSUE RESOLVED!")
                else:
                    logger.warning(f"   ❌ Jerusalem still has issues")
        
        # Final verdict
        logger.info(f"\n🎯 FINAL VERDICT:")
        if len(successful_tests) == total_tests:
            total_problematic_all = sum(r['analysis']['problematic_image_count'] for r in successful_tests)
            if total_problematic_all == 0:
                logger.info("✅ ALL TESTS PASSED - Image system working perfectly!")
            else:
                logger.info("⚠️ Tests passed but some problematic images remain")
        else:
            logger.info("❌ Some tests failed - further investigation needed")
        
        logger.info("=" * 60)

async def main():
    """Point d'entrée principal"""
    async with FinalImageVerification() as verifier:
        await verifier.run_verification()

if __name__ == "__main__":
    asyncio.run(main())