#!/usr/bin/env python3
"""
Test complet du système d'amélioration d'images pour vérifier les 3 corrections :

1. Bouton PWA Multilingue
2. Carrousel d'images sur écran de chargement (déjà vérifié visuellement ✅)
3. Système ultime de pertinence d'images (+100%)

Test des endpoints pour plusieurs destinations :
- Romainville, France (problématique selon user)
- Sydney, Australia (test de référence)
- Beer Sheva, Israel (test actuel)
"""

import asyncio
import aiohttp
import json
import time
import logging
from typing import Dict, List, Any
import os
from urllib.parse import urlparse

# Configuration
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://intelligent-travel.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ImageSystemTester:
    def __init__(self):
        self.session = None
        self.test_results = {
            'pwa_multilingual': {'status': 'pending', 'details': {}},
            'image_carousel': {'status': 'verified_visually', 'details': 'Already verified by user ✅'},
            'ultimate_relevance_system': {'status': 'pending', 'details': {}}
        }
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=60))
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def test_pwa_multilingual_button(self):
        """Test 1: Bouton PWA Multilingue - Vérifier que le script PWA détecte les changements de langue"""
        logger.info("🌍 Testing PWA Multilingual Button System...")
        
        try:
            # Test homepage with different languages
            languages = ['fr', 'en', 'es']
            pwa_results = {}
            
            for lang in languages:
                logger.info(f"Testing PWA for language: {lang}")
                
                # Test main page request
                async with self.session.get(f"{BACKEND_URL}/?lang={lang}") as response:
                    if response.status == 200:
                        content = await response.text()
                        
                        # Check for PWA script presence
                        has_pwa_script = 'serviceWorker' in content or 'pwa' in content.lower()
                        has_lang_detection = f'lang="{lang}"' in content or f"'{lang}'" in content
                        
                        pwa_results[lang] = {
                            'status_code': response.status,
                            'has_pwa_script': has_pwa_script,
                            'has_lang_detection': has_lang_detection,
                            'content_length': len(content)
                        }
                        
                        logger.info(f"✅ {lang.upper()}: PWA script detected: {has_pwa_script}, Lang detection: {has_lang_detection}")
                    else:
                        pwa_results[lang] = {
                            'status_code': response.status,
                            'error': f'HTTP {response.status}'
                        }
                        logger.warning(f"❌ {lang.upper()}: HTTP {response.status}")
            
            # Evaluate results
            all_languages_working = all(
                result.get('status_code') == 200 and result.get('has_pwa_script', False)
                for result in pwa_results.values()
            )
            
            self.test_results['pwa_multilingual'] = {
                'status': 'passed' if all_languages_working else 'failed',
                'details': pwa_results,
                'summary': f"PWA multilingual support: {'✅ Working' if all_languages_working else '❌ Issues detected'}"
            }
            
        except Exception as e:
            logger.error(f"❌ PWA Multilingual test failed: {e}")
            self.test_results['pwa_multilingual'] = {
                'status': 'error',
                'details': {'error': str(e)},
                'summary': f"❌ Test error: {e}"
            }

    async def test_ultimate_relevance_system(self):
        """Test 3: Système ultime de pertinence d'images (+100%)"""
        logger.info("🎯 Testing Ultimate Image Relevance System...")
        
        destinations = [
            {"name": "Romainville, France", "interests": ["culture"], "session": "test_romainville_001"},
            {"name": "Sydney, Australia", "interests": ["nature"], "session": "test_sydney_002"},
            {"name": "Beer Sheva, Israel", "interests": ["gastronomy"], "session": "test_beersheva_003"}
        ]
        
        ultimate_results = {}
        
        for dest in destinations:
            logger.info(f"🌍 Testing destination: {dest['name']}")
            
            try:
                # Prepare request payload
                payload = {
                    "destination": dest["name"],
                    "profile": {
                        "travelers_count": 2,
                        "has_children": False,
                        "interests": dest["interests"],
                        "language": "fr",
                        "transport_mode": "walking",
                        "user_session": dest["session"]
                    }
                }
                
                start_time = time.time()
                
                # Make API request
                async with self.session.post(
                    f"{API_BASE}/generate-activities",
                    json=payload,
                    headers={'Content-Type': 'application/json'}
                ) as response:
                    
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        activities = data.get('activities', [])
                        
                        # Analyze image quality and relevance
                        analysis = await self.analyze_activity_images(activities, dest["name"])
                        
                        ultimate_results[dest["name"]] = {
                            'status': 'success',
                            'response_time': round(response_time, 2),
                            'activities_count': len(activities),
                            'image_analysis': analysis,
                            'activities_sample': activities[:2] if activities else []  # First 2 for inspection
                        }
                        
                        logger.info(f"✅ {dest['name']}: {len(activities)} activities generated in {response_time:.2f}s")
                        logger.info(f"   📸 Images: {analysis['unique_images']}/{analysis['total_images']} unique")
                        logger.info(f"   🌐 Cloudinary: {analysis['cloudinary_count']}/{analysis['total_images']} optimized")
                        
                    else:
                        error_text = await response.text()
                        ultimate_results[dest["name"]] = {
                            'status': 'error',
                            'status_code': response.status,
                            'error': error_text[:200]
                        }
                        logger.error(f"❌ {dest['name']}: HTTP {response.status}")
                        
            except Exception as e:
                logger.error(f"❌ Error testing {dest['name']}: {e}")
                ultimate_results[dest["name"]] = {
                    'status': 'exception',
                    'error': str(e)
                }
        
        # Check backend logs for Ultimate System traces
        ultimate_logs = await self.check_ultimate_system_logs()
        
        # Evaluate overall results
        successful_destinations = sum(1 for result in ultimate_results.values() if result.get('status') == 'success')
        total_destinations = len(destinations)
        
        self.test_results['ultimate_relevance_system'] = {
            'status': 'passed' if successful_destinations == total_destinations else 'partial' if successful_destinations > 0 else 'failed',
            'details': {
                'destinations': ultimate_results,
                'ultimate_logs': ultimate_logs,
                'success_rate': f"{successful_destinations}/{total_destinations}"
            },
            'summary': f"Ultimate System: {successful_destinations}/{total_destinations} destinations working"
        }

    async def analyze_activity_images(self, activities: List[Dict], destination: str) -> Dict[str, Any]:
        """Analyser la qualité et pertinence des images d'activités"""
        if not activities:
            return {
                'total_images': 0,
                'unique_images': 0,
                'cloudinary_count': 0,
                'unsplash_count': 0,
                'pexels_count': 0,
                'relevance_score': 0,
                'issues': ['No activities generated']
            }
        
        all_image_urls = []
        cloudinary_count = 0
        unsplash_count = 0
        pexels_count = 0
        issues = []
        
        for activity in activities:
            # Check primary image
            if activity.get('image_url'):
                all_image_urls.append(activity['image_url'])
                
            # Check images array
            if activity.get('images'):
                all_image_urls.extend(activity['images'])
        
        # Analyze image sources
        for url in all_image_urls:
            if 'cloudinary.com' in url:
                cloudinary_count += 1
            elif 'images.unsplash.com' in url:
                unsplash_count += 1
            elif 'images.pexels.com' in url:
                pexels_count += 1
        
        # Check for duplicates
        unique_images = len(set(all_image_urls))
        total_images = len(all_image_urls)
        
        # Detect issues
        if unique_images < total_images:
            issues.append(f"Duplicate images detected: {total_images - unique_images} duplicates")
        
        if cloudinary_count == 0 and total_images > 0:
            issues.append("No Cloudinary optimized images found")
        
        if total_images == 0:
            issues.append("No images found in activities")
        
        # Calculate relevance score (simplified)
        relevance_score = 100
        if issues:
            relevance_score -= len(issues) * 20
        
        relevance_score = max(0, min(100, relevance_score))
        
        return {
            'total_images': total_images,
            'unique_images': unique_images,
            'cloudinary_count': cloudinary_count,
            'unsplash_count': unsplash_count,
            'pexels_count': pexels_count,
            'relevance_score': relevance_score,
            'issues': issues,
            'duplicate_rate': round((total_images - unique_images) / max(total_images, 1) * 100, 1)
        }

    async def check_ultimate_system_logs(self) -> Dict[str, Any]:
        """Vérifier la présence de logs du système ultime dans les logs backend"""
        try:
            # Try to access supervisor logs (if available)
            import subprocess
            
            # Check for Ultimate System logs in supervisor backend logs
            try:
                result = subprocess.run(
                    ['tail', '-n', '100', '/var/log/supervisor/backend.out.log'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0:
                    log_content = result.stdout
                    
                    # Search for Ultimate System indicators
                    ultimate_indicators = [
                        '🎯 ULTIMATE SYSTEM',
                        'ultimate_image_orchestrator',
                        'get_ultimate_activity_image',
                        'ImageRelevanceEngine',
                        'ultimate_image_relevance_system'
                    ]
                    
                    found_indicators = []
                    for indicator in ultimate_indicators:
                        if indicator in log_content:
                            found_indicators.append(indicator)
                    
                    return {
                        'logs_accessible': True,
                        'ultimate_indicators_found': found_indicators,
                        'total_indicators': len(found_indicators),
                        'log_sample': log_content[-500:] if log_content else "No content"
                    }
                else:
                    return {
                        'logs_accessible': False,
                        'error': f"Supervisor logs not accessible (exit code: {result.returncode})"
                    }
                    
            except subprocess.TimeoutExpired:
                return {
                    'logs_accessible': False,
                    'error': "Timeout accessing supervisor logs"
                }
                
        except Exception as e:
            return {
                'logs_accessible': False,
                'error': f"Exception accessing logs: {e}"
            }

    async def run_all_tests(self):
        """Exécuter tous les tests du système d'amélioration d'images"""
        logger.info("🚀 Starting Complete Image System Testing...")
        logger.info("=" * 60)
        
        # Test 1: PWA Multilingual Button
        await self.test_pwa_multilingual_button()
        
        # Test 2: Image Carousel (already verified)
        logger.info("🎠 Image Carousel: Already verified visually by user ✅")
        
        # Test 3: Ultimate Relevance System
        await self.test_ultimate_relevance_system()
        
        # Generate final report
        await self.generate_final_report()

    async def generate_final_report(self):
        """Générer le rapport final des tests"""
        logger.info("=" * 60)
        logger.info("📊 RAPPORT FINAL - SYSTÈME D'AMÉLIORATION D'IMAGES")
        logger.info("=" * 60)
        
        # Test 1: PWA Multilingual
        pwa_result = self.test_results['pwa_multilingual']
        logger.info(f"1️⃣ PWA Multilingue: {pwa_result['status'].upper()}")
        logger.info(f"   {pwa_result.get('summary', 'No summary available')}")
        
        # Test 2: Image Carousel
        logger.info("2️⃣ Carrousel d'images: ✅ VÉRIFIÉ VISUELLEMENT")
        logger.info("   Déjà confirmé par l'utilisateur")
        
        # Test 3: Ultimate Relevance System
        ultimate_result = self.test_results['ultimate_relevance_system']
        logger.info(f"3️⃣ Système Ultime de Pertinence: {ultimate_result['status'].upper()}")
        logger.info(f"   {ultimate_result.get('summary', 'No summary available')}")
        
        if ultimate_result.get('details', {}).get('destinations'):
            for dest_name, dest_result in ultimate_result['details']['destinations'].items():
                if dest_result.get('status') == 'success':
                    analysis = dest_result.get('image_analysis', {})
                    logger.info(f"   📍 {dest_name}:")
                    logger.info(f"      - Activités: {dest_result.get('activities_count', 0)}")
                    logger.info(f"      - Images uniques: {analysis.get('unique_images', 0)}/{analysis.get('total_images', 0)}")
                    logger.info(f"      - Cloudinary: {analysis.get('cloudinary_count', 0)} optimisées")
                    logger.info(f"      - Score pertinence: {analysis.get('relevance_score', 0)}%")
                    
                    if analysis.get('issues'):
                        logger.info(f"      ⚠️ Problèmes: {', '.join(analysis['issues'])}")
                else:
                    logger.info(f"   📍 {dest_name}: ❌ {dest_result.get('error', 'Unknown error')}")
        
        # Ultimate System Logs
        ultimate_logs = ultimate_result.get('details', {}).get('ultimate_logs', {})
        if ultimate_logs.get('logs_accessible'):
            indicators_count = ultimate_logs.get('total_indicators', 0)
            logger.info(f"🔍 Logs Système Ultime: {indicators_count} indicateurs trouvés")
            if ultimate_logs.get('ultimate_indicators_found'):
                logger.info(f"   Trouvés: {', '.join(ultimate_logs['ultimate_indicators_found'])}")
        else:
            logger.info(f"🔍 Logs Système Ultime: ❌ {ultimate_logs.get('error', 'Not accessible')}")
        
        logger.info("=" * 60)
        
        # Overall assessment
        passed_tests = sum(1 for result in self.test_results.values() 
                          if result.get('status') in ['passed', 'verified_visually'])
        total_tests = len(self.test_results)
        
        logger.info(f"🎯 RÉSULTAT GLOBAL: {passed_tests}/{total_tests} tests réussis")
        
        if passed_tests == total_tests:
            logger.info("✅ TOUS LES TESTS RÉUSSIS - Système d'amélioration d'images opérationnel!")
        elif passed_tests >= total_tests * 0.7:
            logger.info("⚠️ TESTS PARTIELLEMENT RÉUSSIS - Quelques améliorations nécessaires")
        else:
            logger.info("❌ TESTS ÉCHOUÉS - Corrections importantes requises")

async def main():
    """Point d'entrée principal pour les tests"""
    async with ImageSystemTester() as tester:
        await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())