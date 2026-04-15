#!/usr/bin/env python3
"""
Diagnostic complet des problèmes d'images pour Jerusalem

**Contexte:**
- Jerusalem génère 6 activités (bon!)
- Mais 5/6 utilisent la même image de fallback (photo-1469854523086)
- Le "système ultime d'images" ne semble pas être appelé pour les activités du fallback

**Tests à effectuer:**
1. Vérifier que le système ultime fonctionne
2. Analyser les logs backend
3. Tester le flux complet
4. Vérifier le prompt LLM de validation
"""

import asyncio
import aiohttp
import json
import time
import logging
import subprocess
import os
from typing import Dict, List, Any
from urllib.parse import urlparse

# Configuration
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://seo-migration-prod.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class JerusalemImageDiagnostic:
    def __init__(self):
        self.session = None
        self.test_results = {}
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120))
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def test_ultimate_system_direct(self):
        """Test 1: Vérifier que le système ultime fonctionne directement"""
        logger.info("🎯 Testing Ultimate Image System Direct Call...")
        
        try:
            # Test direct call to ultimate image system
            # We'll test this by calling the generate-activities endpoint and checking logs
            payload = {
                "destination": "Jerusalem, Israel",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_jerusalem_ultimate_001"
                }
            }
            
            logger.info("📞 Calling /api/generate-activities for Jerusalem...")
            start_time = time.time()
            
            async with self.session.post(
                f"{API_BASE}/generate-activities",
                json=payload,
                headers={'Content-Type': 'application/json'}
            ) as response:
                
                response_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    activities = data.get('activities', [])
                    
                    # Analyze images for fallback patterns
                    image_analysis = self.analyze_jerusalem_images(activities)
                    
                    self.test_results['ultimate_system_direct'] = {
                        'status': 'success',
                        'response_time': round(response_time, 2),
                        'activities_count': len(activities),
                        'image_analysis': image_analysis,
                        'activities': activities
                    }
                    
                    logger.info(f"✅ Jerusalem: {len(activities)} activities generated in {response_time:.2f}s")
                    logger.info(f"📸 Fallback image usage: {image_analysis['fallback_count']}/{len(activities)} activities")
                    logger.info(f"🔄 Duplicate images: {image_analysis['duplicate_count']} found")
                    
                    # Check for the specific problematic image
                    problematic_image = "photo-1469854523086"
                    problematic_count = sum(1 for activity in activities 
                                          if problematic_image in str(activity.get('image_url', '')) or 
                                             any(problematic_image in str(img) for img in activity.get('images', [])))
                    
                    if problematic_count > 0:
                        logger.warning(f"⚠️ Found {problematic_count} activities using problematic image {problematic_image}")
                    
                else:
                    error_text = await response.text()
                    self.test_results['ultimate_system_direct'] = {
                        'status': 'error',
                        'status_code': response.status,
                        'error': error_text[:500]
                    }
                    logger.error(f"❌ Jerusalem API call failed: HTTP {response.status}")
                    
        except Exception as e:
            logger.error(f"❌ Error testing ultimate system: {e}")
            self.test_results['ultimate_system_direct'] = {
                'status': 'exception',
                'error': str(e)
            }

    def analyze_jerusalem_images(self, activities: List[Dict]) -> Dict[str, Any]:
        """Analyser les images des activités de Jerusalem pour détecter les problèmes"""
        if not activities:
            return {
                'total_activities': 0,
                'fallback_count': 0,
                'duplicate_count': 0,
                'unique_images': 0,
                'image_sources': {},
                'issues': ['No activities generated']
            }
        
        all_images = []
        fallback_indicators = ['photo-1469854523086', 'fallback', 'generic']
        fallback_count = 0
        image_sources = {'unsplash': 0, 'pexels': 0, 'cloudinary': 0, 'other': 0}
        
        for activity in activities:
            activity_images = []
            
            # Collect all images from activity
            if activity.get('image_url'):
                activity_images.append(activity['image_url'])
            if activity.get('images'):
                activity_images.extend(activity['images'])
            
            all_images.extend(activity_images)
            
            # Check for fallback usage
            for img in activity_images:
                if any(indicator in str(img) for indicator in fallback_indicators):
                    fallback_count += 1
                    break  # Count once per activity
                
                # Categorize image source
                if 'unsplash.com' in str(img):
                    image_sources['unsplash'] += 1
                elif 'pexels.com' in str(img):
                    image_sources['pexels'] += 1
                elif 'cloudinary.com' in str(img):
                    image_sources['cloudinary'] += 1
                else:
                    image_sources['other'] += 1
        
        # Count duplicates
        unique_images = len(set(all_images))
        duplicate_count = len(all_images) - unique_images
        
        # Identify issues
        issues = []
        if fallback_count > len(activities) * 0.5:
            issues.append(f"High fallback usage: {fallback_count}/{len(activities)} activities")
        if duplicate_count > 0:
            issues.append(f"Duplicate images detected: {duplicate_count} duplicates")
        if unique_images < 3 and len(activities) >= 6:
            issues.append(f"Low image diversity: only {unique_images} unique images for {len(activities)} activities")
        
        return {
            'total_activities': len(activities),
            'total_images': len(all_images),
            'fallback_count': fallback_count,
            'duplicate_count': duplicate_count,
            'unique_images': unique_images,
            'image_sources': image_sources,
            'issues': issues,
            'fallback_percentage': round(fallback_count / len(activities) * 100, 1) if activities else 0
        }

    async def analyze_backend_logs(self):
        """Test 2: Analyser les logs backend pour les traces du système ultime"""
        logger.info("🔍 Analyzing Backend Logs for Ultimate System Traces...")
        
        try:
            # Check supervisor backend logs
            log_files = [
                '/var/log/supervisor/backend.out.log',
                '/var/log/supervisor/backend.err.log'
            ]
            
            log_analysis = {
                'ultimate_system_traces': [],
                'fallback_traces': [],
                'image_system_traces': [],
                'errors': []
            }
            
            for log_file in log_files:
                try:
                    result = subprocess.run(
                        ['tail', '-n', '200', log_file],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    if result.returncode == 0:
                        log_content = result.stdout
                        
                        # Search for specific patterns
                        ultimate_patterns = [
                            '🎯 Getting image for fallback activity',
                            'ULTIMATE IMAGE RELEVANCE SYSTEM',
                            'get_ultimate_activity_image',
                            'ultimate_image_orchestrator',
                            'ImageRelevanceEngine'
                        ]
                        
                        fallback_patterns = [
                            'fallback activity',
                            'photo-1469854523086',
                            'Using fallback image',
                            'Fallback image provider'
                        ]
                        
                        image_patterns = [
                            'Enhanced image search',
                            'Unsplash search',
                            'Pexels search',
                            'Image validation'
                        ]
                        
                        # Count pattern occurrences
                        for pattern in ultimate_patterns:
                            if pattern in log_content:
                                log_analysis['ultimate_system_traces'].append(pattern)
                        
                        for pattern in fallback_patterns:
                            if pattern in log_content:
                                log_analysis['fallback_traces'].append(pattern)
                        
                        for pattern in image_patterns:
                            if pattern in log_content:
                                log_analysis['image_system_traces'].append(pattern)
                        
                        # Look for errors
                        error_lines = [line for line in log_content.split('\n') 
                                     if 'ERROR' in line or 'Exception' in line]
                        log_analysis['errors'].extend(error_lines[-5:])  # Last 5 errors
                        
                    else:
                        log_analysis['errors'].append(f"Could not read {log_file}: exit code {result.returncode}")
                        
                except subprocess.TimeoutExpired:
                    log_analysis['errors'].append(f"Timeout reading {log_file}")
                except Exception as e:
                    log_analysis['errors'].append(f"Error reading {log_file}: {e}")
            
            self.test_results['backend_logs'] = {
                'status': 'success',
                'analysis': log_analysis,
                'ultimate_traces_found': len(log_analysis['ultimate_system_traces']),
                'fallback_traces_found': len(log_analysis['fallback_traces'])
            }
            
            logger.info(f"🔍 Ultimate system traces found: {len(log_analysis['ultimate_system_traces'])}")
            logger.info(f"🔄 Fallback traces found: {len(log_analysis['fallback_traces'])}")
            
            if log_analysis['ultimate_system_traces']:
                logger.info(f"   Found traces: {', '.join(log_analysis['ultimate_system_traces'][:3])}")
            else:
                logger.warning("⚠️ No ultimate system traces found in logs!")
            
        except Exception as e:
            logger.error(f"❌ Error analyzing backend logs: {e}")
            self.test_results['backend_logs'] = {
                'status': 'error',
                'error': str(e)
            }

    async def test_complete_flow(self):
        """Test 3: Tester le flux complet avec capture de logs"""
        logger.info("🔄 Testing Complete Jerusalem Flow with Log Capture...")
        
        try:
            # Clear any existing logs first (optional)
            logger.info("📝 Starting fresh Jerusalem test...")
            
            payload = {
                "destination": "Jerusalem, Israel",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_jerusalem_flow_002"
                }
            }
            
            # Capture logs before request
            logs_before = await self.capture_recent_logs()
            
            start_time = time.time()
            
            async with self.session.post(
                f"{API_BASE}/generate-activities",
                json=payload,
                headers={'Content-Type': 'application/json'}
            ) as response:
                
                response_time = time.time() - start_time
                
                # Wait a moment for logs to be written
                await asyncio.sleep(2)
                
                # Capture logs after request
                logs_after = await self.capture_recent_logs()
                
                if response.status == 200:
                    data = await response.json()
                    activities = data.get('activities', [])
                    
                    # Detailed analysis
                    detailed_analysis = self.detailed_activity_analysis(activities)
                    
                    self.test_results['complete_flow'] = {
                        'status': 'success',
                        'response_time': round(response_time, 2),
                        'activities_count': len(activities),
                        'detailed_analysis': detailed_analysis,
                        'logs_captured': {
                            'before_count': len(logs_before),
                            'after_count': len(logs_after),
                            'new_logs': logs_after[len(logs_before):] if len(logs_after) > len(logs_before) else []
                        }
                    }
                    
                    logger.info(f"✅ Complete flow test successful: {len(activities)} activities")
                    logger.info(f"📊 Unique images: {detailed_analysis['unique_image_count']}")
                    logger.info(f"🎯 Ultimate system calls: {detailed_analysis['ultimate_system_calls']}")
                    
                else:
                    error_text = await response.text()
                    self.test_results['complete_flow'] = {
                        'status': 'error',
                        'status_code': response.status,
                        'error': error_text[:500]
                    }
                    
        except Exception as e:
            logger.error(f"❌ Error in complete flow test: {e}")
            self.test_results['complete_flow'] = {
                'status': 'exception',
                'error': str(e)
            }

    async def capture_recent_logs(self) -> List[str]:
        """Capturer les logs récents du backend"""
        try:
            result = subprocess.run(
                ['tail', '-n', '50', '/var/log/supervisor/backend.out.log'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return result.stdout.split('\n')
            else:
                return []
                
        except Exception:
            return []

    def detailed_activity_analysis(self, activities: List[Dict]) -> Dict[str, Any]:
        """Analyse détaillée des activités générées"""
        if not activities:
            return {
                'unique_image_count': 0,
                'ultimate_system_calls': 0,
                'fallback_usage': 0,
                'image_quality_score': 0,
                'activities_details': []
            }
        
        unique_images = set()
        ultimate_calls = 0
        fallback_usage = 0
        activities_details = []
        
        for i, activity in enumerate(activities):
            activity_detail = {
                'index': i + 1,
                'title': activity.get('title', 'No title'),
                'images': [],
                'uses_fallback': False,
                'image_sources': []
            }
            
            # Collect images
            if activity.get('image_url'):
                activity_detail['images'].append(activity['image_url'])
                unique_images.add(activity['image_url'])
            
            if activity.get('images'):
                activity_detail['images'].extend(activity['images'])
                unique_images.update(activity['images'])
            
            # Check for fallback usage
            for img in activity_detail['images']:
                if 'photo-1469854523086' in str(img) or 'fallback' in str(img):
                    activity_detail['uses_fallback'] = True
                    fallback_usage += 1
                    break
                
                # Determine image source
                if 'unsplash.com' in str(img):
                    activity_detail['image_sources'].append('unsplash')
                elif 'pexels.com' in str(img):
                    activity_detail['image_sources'].append('pexels')
                elif 'cloudinary.com' in str(img):
                    activity_detail['image_sources'].append('cloudinary')
                else:
                    activity_detail['image_sources'].append('other')
            
            activities_details.append(activity_detail)
        
        # Calculate quality score
        image_quality_score = 100
        if fallback_usage > 0:
            image_quality_score -= (fallback_usage / len(activities)) * 50
        
        duplicate_rate = (len(activities) - len(unique_images)) / len(activities) if activities else 0
        image_quality_score -= duplicate_rate * 30
        
        image_quality_score = max(0, min(100, image_quality_score))
        
        return {
            'unique_image_count': len(unique_images),
            'ultimate_system_calls': ultimate_calls,  # Would need log analysis to determine
            'fallback_usage': fallback_usage,
            'image_quality_score': round(image_quality_score, 1),
            'activities_details': activities_details,
            'duplicate_rate': round(duplicate_rate * 100, 1)
        }

    async def test_llm_validation_prompt(self):
        """Test 4: Vérifier le prompt LLM de validation"""
        logger.info("🤖 Testing LLM Validation Prompt System...")
        
        # This test would check if the LLM prompt is properly rejecting inappropriate images
        # For now, we'll analyze the results from previous tests
        
        if 'ultimate_system_direct' in self.test_results:
            activities = self.test_results['ultimate_system_direct'].get('activities', [])
            
            # Check for inappropriate images (like "van dans le désert" for Jerusalem)
            inappropriate_indicators = [
                'desert', 'van', 'camping', 'safari', 'dune', 'camel',
                'photo-1469854523086'  # The specific problematic image
            ]
            
            inappropriate_count = 0
            total_images = 0
            
            for activity in activities:
                activity_images = []
                if activity.get('image_url'):
                    activity_images.append(activity['image_url'])
                if activity.get('images'):
                    activity_images.extend(activity['images'])
                
                total_images += len(activity_images)
                
                for img in activity_images:
                    if any(indicator in str(img).lower() for indicator in inappropriate_indicators):
                        inappropriate_count += 1
            
            validation_score = 100 - (inappropriate_count / max(total_images, 1) * 100)
            
            self.test_results['llm_validation'] = {
                'status': 'success',
                'inappropriate_images': inappropriate_count,
                'total_images': total_images,
                'validation_score': round(validation_score, 1),
                'is_working': inappropriate_count == 0
            }
            
            logger.info(f"🤖 LLM Validation: {inappropriate_count}/{total_images} inappropriate images")
            logger.info(f"📊 Validation score: {validation_score:.1f}%")
            
        else:
            self.test_results['llm_validation'] = {
                'status': 'skipped',
                'reason': 'No activities data available from previous tests'
            }

    async def run_complete_diagnostic(self):
        """Exécuter le diagnostic complet"""
        logger.info("🚀 Starting Complete Jerusalem Image Diagnostic...")
        logger.info("=" * 70)
        
        # Test 1: Ultimate system direct
        await self.test_ultimate_system_direct()
        
        # Test 2: Backend logs analysis
        await self.analyze_backend_logs()
        
        # Test 3: Complete flow test
        await self.test_complete_flow()
        
        # Test 4: LLM validation prompt
        await self.test_llm_validation_prompt()
        
        # Generate diagnostic report
        await self.generate_diagnostic_report()

    async def generate_diagnostic_report(self):
        """Générer le rapport de diagnostic détaillé"""
        logger.info("=" * 70)
        logger.info("📋 RAPPORT DE DIAGNOSTIC - PROBLÈMES D'IMAGES JERUSALEM")
        logger.info("=" * 70)
        
        # Test 1: Ultimate System Direct
        if 'ultimate_system_direct' in self.test_results:
            result = self.test_results['ultimate_system_direct']
            logger.info("1️⃣ TEST SYSTÈME ULTIME DIRECT:")
            if result['status'] == 'success':
                analysis = result['image_analysis']
                logger.info(f"   ✅ Status: SUCCESS")
                logger.info(f"   📊 Activités générées: {result['activities_count']}")
                logger.info(f"   🖼️ Images fallback: {analysis['fallback_count']}/{analysis['total_activities']} ({analysis['fallback_percentage']}%)")
                logger.info(f"   🔄 Images dupliquées: {analysis['duplicate_count']}")
                logger.info(f"   🎯 Images uniques: {analysis['unique_images']}")
                
                if analysis['issues']:
                    logger.info(f"   ⚠️ Problèmes détectés:")
                    for issue in analysis['issues']:
                        logger.info(f"      - {issue}")
            else:
                logger.info(f"   ❌ Status: {result['status'].upper()}")
                logger.info(f"   Error: {result.get('error', 'Unknown error')}")
        
        # Test 2: Backend Logs
        if 'backend_logs' in self.test_results:
            result = self.test_results['backend_logs']
            logger.info("\n2️⃣ ANALYSE DES LOGS BACKEND:")
            if result['status'] == 'success':
                logger.info(f"   🔍 Traces système ultime: {result['ultimate_traces_found']}")
                logger.info(f"   🔄 Traces fallback: {result['fallback_traces_found']}")
                
                analysis = result['analysis']
                if analysis['ultimate_system_traces']:
                    logger.info(f"   ✅ Traces trouvées: {', '.join(analysis['ultimate_system_traces'][:3])}")
                else:
                    logger.info(f"   ❌ AUCUNE trace du système ultime trouvée!")
                
                if analysis['errors']:
                    logger.info(f"   ⚠️ Erreurs récentes: {len(analysis['errors'])}")
            else:
                logger.info(f"   ❌ Erreur d'analyse: {result.get('error', 'Unknown')}")
        
        # Test 3: Complete Flow
        if 'complete_flow' in self.test_results:
            result = self.test_results['complete_flow']
            logger.info("\n3️⃣ TEST FLUX COMPLET:")
            if result['status'] == 'success':
                analysis = result['detailed_analysis']
                logger.info(f"   ✅ Status: SUCCESS")
                logger.info(f"   ⏱️ Temps de réponse: {result['response_time']}s")
                logger.info(f"   🎯 Score qualité images: {analysis['image_quality_score']}%")
                logger.info(f"   🔄 Taux de duplication: {analysis['duplicate_rate']}%")
                logger.info(f"   📊 Usage fallback: {analysis['fallback_usage']}/{result['activities_count']} activités")
            else:
                logger.info(f"   ❌ Status: {result['status'].upper()}")
        
        # Test 4: LLM Validation
        if 'llm_validation' in self.test_results:
            result = self.test_results['llm_validation']
            logger.info("\n4️⃣ VALIDATION LLM:")
            if result['status'] == 'success':
                logger.info(f"   🤖 Score validation: {result['validation_score']}%")
                logger.info(f"   🚫 Images inappropriées: {result['inappropriate_images']}/{result['total_images']}")
                logger.info(f"   ✅ Système fonctionnel: {'OUI' if result['is_working'] else 'NON'}")
            else:
                logger.info(f"   ⏭️ Test ignoré: {result.get('reason', 'Unknown')}")
        
        logger.info("\n" + "=" * 70)
        
        # DIAGNOSTIC FINAL
        logger.info("🎯 DIAGNOSTIC FINAL:")
        
        # Determine main issues
        main_issues = []
        
        if 'ultimate_system_direct' in self.test_results:
            result = self.test_results['ultimate_system_direct']
            if result['status'] == 'success':
                analysis = result['image_analysis']
                if analysis['fallback_percentage'] > 50:
                    main_issues.append(f"Usage excessif d'images fallback ({analysis['fallback_percentage']}%)")
                if analysis['duplicate_count'] > 2:
                    main_issues.append(f"Trop d'images dupliquées ({analysis['duplicate_count']})")
        
        if 'backend_logs' in self.test_results:
            result = self.test_results['backend_logs']
            if result['status'] == 'success' and result['ultimate_traces_found'] == 0:
                main_issues.append("Système ultime d'images non appelé (aucune trace dans les logs)")
        
        if main_issues:
            logger.info("❌ PROBLÈMES IDENTIFIÉS:")
            for i, issue in enumerate(main_issues, 1):
                logger.info(f"   {i}. {issue}")
        else:
            logger.info("✅ Aucun problème majeur détecté")
        
        # RECOMMANDATIONS
        logger.info("\n💡 RECOMMANDATIONS:")
        if 'backend_logs' in self.test_results and self.test_results['backend_logs'].get('ultimate_traces_found', 0) == 0:
            logger.info("   1. Vérifier que le système ultime d'images est bien appelé dans le code")
            logger.info("   2. Ajouter des logs de debug pour tracer l'exécution")
        
        if 'ultimate_system_direct' in self.test_results:
            result = self.test_results['ultimate_system_direct']
            if result['status'] == 'success':
                analysis = result['image_analysis']
                if analysis['fallback_percentage'] > 50:
                    logger.info("   3. Améliorer la logique de sélection d'images pour réduire les fallbacks")
                if analysis['duplicate_count'] > 0:
                    logger.info("   4. Implémenter une meilleure diversification des images")
        
        logger.info("=" * 70)

async def main():
    """Point d'entrée principal pour le diagnostic Jerusalem"""
    async with JerusalemImageDiagnostic() as diagnostic:
        await diagnostic.run_complete_diagnostic()

if __name__ == "__main__":
    asyncio.run(main())