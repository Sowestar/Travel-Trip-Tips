#!/usr/bin/env python3
"""
🧪 TEST COMPLET DU FLUX DE RECHERCHE ET AFFICHAGE DES IMAGES
Tests spécifiques pour les problèmes signalés après rollback Git:
1. Photos des cartes d'activité ne s'affichent pas
2. Vidéo de loading ne se lance pas  
3. Carrousel des villes rares ne s'affiche pas
"""

import asyncio
import httpx
import json
import logging
import os
import sys
import time
from typing import Dict, List, Any

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration de l'environnement de test
BACKEND_URL = "https://seo-migration-prod.preview.emergentagent.com/api"
TIMEOUT = 30.0

class ImageDisplayFlowTests:
    """Tests pour le flux complet de recherche et affichage des images"""
    
    def __init__(self):
        self.client = None
        self.test_results = []
    
    async def setup(self):
        """Initialisation des tests"""
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT))
        logger.info("🚀 Starting Image Display Flow Tests")
    
    async def teardown(self):
        """Nettoyage après tests"""
        if self.client:
            await self.client.aclose()
        logger.info("🏁 Tests completed")
    
    async def test_paris_loading_intelligence(self) -> Dict[str, Any]:
        """TEST 1 - Loading Intelligence pour Paris (vidéo + photos)"""
        logger.info("🇫🇷 TEST 1 - Loading Intelligence Paris")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Paris, France", "language": "fr"}
            )
            
            result = {
                "test_name": "Paris Loading Intelligence",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Vidéo de loading présente
                video_url = data.get('globe_video_url', '') or data.get('video_url', '')
                has_video = bool(video_url and 'cloudinary.com' in video_url)
                result["details"].append(f"✅ Video URL: {'✓' if has_video else '✗'} - {video_url[:50]}...")
                
                # Vérification 2: 7 photos comme indiqué dans le curl
                photos = data.get('photos', [])
                photo_count = len(photos)
                result["details"].append(f"✅ Photos count: {photo_count}/7 {'✓' if photo_count == 7 else '✗'}")
                
                # Vérification 3: Chaque photo a une URL valide
                valid_photo_urls = 0
                for i, photo in enumerate(photos):
                    url = photo.get('url', '')
                    if url and ('unsplash.com' in url or 'pexels.com' in url):
                        valid_photo_urls += 1
                        result["details"].append(f"   Photo {i+1}: ✓ {url[:60]}...")
                    else:
                        result["details"].append(f"   Photo {i+1}: ✗ Invalid URL: {url}")
                
                result["details"].append(f"✅ Valid photo URLs: {valid_photo_urls}/{photo_count}")
                
                # Vérification 4: Continent détecté (Europe pour Paris)
                continent = data.get('continent', '')
                is_europe = continent.lower() == 'europe'
                result["details"].append(f"✅ Continent: {continent} {'✓' if is_europe else '✗'}")
                
                # Vérification 5: Status OK
                status = data.get('status', '')
                result["details"].append(f"✅ Status: {status} {'✓' if status == 'ok' else '✗'}")
                
                # Déterminer le résultat final
                if (has_video and photo_count == 7 and valid_photo_urls == photo_count and 
                    is_europe and status == 'ok'):
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Paris Loading Intelligence",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_generate_activities_paris(self) -> Dict[str, Any]:
        """TEST 2 - Génération d'activités Paris avec images"""
        logger.info("🎯 TEST 2 - Generate Activities Paris")
        
        try:
            # Payload pour générer des activités à Paris
            payload = {
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture", "gastronomie"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_image_display_001"
                }
            }
            
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            result = {
                "test_name": "Generate Activities Paris",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                activity_count = len(activities)
                
                result["details"].append(f"✅ Activities generated: {activity_count} {'✓' if activity_count >= 5 else '✗'}")
                
                # Vérifier que chaque activité a des images
                activities_with_images = 0
                activities_with_valid_urls = 0
                
                for i, activity in enumerate(activities):
                    # Vérifier image_url (backward compatibility)
                    image_url = activity.get('image_url', '')
                    has_image_url = bool(image_url)
                    
                    # Vérifier images array (nouveau format)
                    images = activity.get('images', [])
                    has_images_array = len(images) > 0
                    
                    if has_image_url or has_images_array:
                        activities_with_images += 1
                    
                    # Vérifier que les URLs sont valides
                    valid_urls = []
                    if has_image_url and ('unsplash.com' in image_url or 'pexels.com' in image_url):
                        valid_urls.append(image_url)
                    
                    for img_url in images:
                        if 'unsplash.com' in img_url or 'pexels.com' in img_url:
                            valid_urls.append(img_url)
                    
                    if valid_urls:
                        activities_with_valid_urls += 1
                        result["details"].append(f"   Activity {i+1}: ✓ {len(valid_urls)} valid image(s)")
                    else:
                        result["details"].append(f"   Activity {i+1}: ✗ No valid images")
                
                result["details"].append(f"✅ Activities with images: {activities_with_images}/{activity_count}")
                result["details"].append(f"✅ Activities with valid URLs: {activities_with_valid_urls}/{activity_count}")
                
                # Stocker l'ID de la première activité pour le test suivant
                if activities:
                    self.test_activity_id = activities[0].get('id')
                    result["details"].append(f"✅ First activity ID: {self.test_activity_id}")
                
                # Déterminer le résultat final
                if (activity_count >= 5 and activities_with_images == activity_count and 
                    activities_with_valid_urls >= activity_count * 0.8):  # 80% avec URLs valides
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Generate Activities Paris",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_activity_detail_endpoint(self) -> Dict[str, Any]:
        """TEST 3 - Endpoint détail d'activité avec images"""
        logger.info("🔍 TEST 3 - Activity Detail Endpoint")
        
        try:
            # D'abord générer une activité pour avoir un ID
            payload = {
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_activity_detail_001"
                }
            }
            
            gen_response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            result = {
                "test_name": "Activity Detail Endpoint",
                "status": "FAIL",
                "response_code": 0,
                "details": []
            }
            
            if gen_response.status_code == 200:
                gen_data = gen_response.json()
                activities = gen_data.get('activities', [])
                
                if activities:
                    activity_id = activities[0].get('id')
                    result["details"].append(f"✅ Generated activity ID: {activity_id}")
                    
                    # Tester l'endpoint de détail
                    detail_response = await self.client.get(
                        f"{BACKEND_URL}/activities/{activity_id}",
                        params={"language": "fr"}
                    )
                    
                    result["response_code"] = detail_response.status_code
                    
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        
                        # Vérifier les champs requis pour l'affichage
                        required_fields = ['id', 'name', 'description', 'images', 'city', 'country']
                        missing_fields = []
                        
                        for field in required_fields:
                            if field not in detail_data:
                                missing_fields.append(field)
                        
                        if not missing_fields:
                            result["details"].append("✅ All required fields present")
                        else:
                            result["details"].append(f"❌ Missing fields: {missing_fields}")
                        
                        # Vérifier les images
                        images = detail_data.get('images', [])
                        image_count = len(images)
                        result["details"].append(f"✅ Images count: {image_count}")
                        
                        valid_image_urls = 0
                        for i, img_url in enumerate(images):
                            if 'unsplash.com' in img_url or 'pexels.com' in img_url:
                                valid_image_urls += 1
                                result["details"].append(f"   Image {i+1}: ✓ Valid URL")
                            else:
                                result["details"].append(f"   Image {i+1}: ✗ Invalid URL: {img_url}")
                        
                        result["details"].append(f"✅ Valid image URLs: {valid_image_urls}/{image_count}")
                        
                        # Vérifier les coordonnées pour la mini-carte
                        coordinates = detail_data.get('coordinates', [])
                        has_coordinates = len(coordinates) == 2
                        result["details"].append(f"✅ Coordinates: {'✓' if has_coordinates else '✗'} {coordinates}")
                        
                        # Déterminer le résultat final
                        if (not missing_fields and image_count > 0 and 
                            valid_image_urls == image_count and has_coordinates):
                            result["status"] = "PASS"
                        else:
                            result["status"] = "PARTIAL"
                    
                    else:
                        result["details"].append(f"❌ Detail endpoint error: {detail_response.status_code}")
                        if detail_response.text:
                            result["details"].append(f"Response: {detail_response.text[:200]}")
                
                else:
                    result["details"].append("❌ No activities generated for detail test")
            
            else:
                result["details"].append(f"❌ Generation failed: {gen_response.status_code}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Activity Detail Endpoint",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_rare_city_carousel(self) -> Dict[str, Any]:
        """TEST 4 - Carrousel ville rare (Osh, Kyrgyzstan)"""
        logger.info("🏔️ TEST 4 - Rare City Carousel (Osh, Kyrgyzstan)")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Osh, Kyrgyzstan", "language": "fr"}
            )
            
            result = {
                "test_name": "Rare City Carousel",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Status (peut être fallback pour ville rare)
                status = data.get('status', '')
                result["details"].append(f"✅ Status: {status}")
                
                # Vérification 2: Photos présentes (même en fallback)
                photos = data.get('photos', [])
                photo_count = len(photos)
                result["details"].append(f"✅ Photos count: {photo_count} {'✓' if photo_count > 0 else '✗'}")
                
                # Vérification 3: Vidéo présente
                video_url = data.get('globe_video_url', '') or data.get('video_url', '')
                has_video = bool(video_url)
                result["details"].append(f"✅ Video URL: {'✓' if has_video else '✗'}")
                
                # Vérification 4: Continent détecté (Asia pour Kyrgyzstan)
                continent = data.get('continent', '')
                is_asia = continent.lower() == 'asia'
                result["details"].append(f"✅ Continent: {continent} {'✓' if is_asia else '✗'}")
                
                # Vérification 5: Messages de chargement
                messages = data.get('split_flap_messages', [])
                has_messages = len(messages) > 0
                result["details"].append(f"✅ Loading messages: {len(messages)} {'✓' if has_messages else '✗'}")
                
                # Pour une ville rare, on accepte le fallback
                if photo_count > 0 and has_video and has_messages:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Rare City Carousel",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_bishkek_activities(self) -> Dict[str, Any]:
        """TEST 5 - Génération d'activités Bishkek (ville rare)"""
        logger.info("🏔️ TEST 5 - Bishkek Activities Generation")
        
        try:
            payload = {
                "destination": "Bishkek, Kyrgyzstan",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["nature", "culture"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_bishkek_001"
                }
            }
            
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            result = {
                "test_name": "Bishkek Activities Generation",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                activity_count = len(activities)
                
                result["details"].append(f"✅ Activities generated: {activity_count}")
                
                if activity_count > 0:
                    # Vérifier que les activités ont des images
                    activities_with_images = 0
                    for i, activity in enumerate(activities):
                        images = activity.get('images', [])
                        image_url = activity.get('image_url', '')
                        
                        if images or image_url:
                            activities_with_images += 1
                            result["details"].append(f"   Activity {i+1}: ✓ Has images")
                        else:
                            result["details"].append(f"   Activity {i+1}: ✗ No images")
                    
                    result["details"].append(f"✅ Activities with images: {activities_with_images}/{activity_count}")
                    
                    # Pour une ville rare, on accepte même quelques activités
                    if activity_count >= 3 and activities_with_images >= 2:
                        result["status"] = "PASS"
                    else:
                        result["status"] = "PARTIAL"
                else:
                    result["details"].append("❌ No activities generated for rare city")
                    result["status"] = "FAIL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Bishkek Activities Generation",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_backend_logs_analysis(self) -> Dict[str, Any]:
        """TEST 6 - Analyse des logs backend pour erreurs d'images"""
        logger.info("📋 TEST 6 - Backend Logs Analysis")
        
        result = {
            "test_name": "Backend Logs Analysis",
            "status": "INFO",
            "details": []
        }
        
        try:
            # Lire les logs du backend
            import subprocess
            log_result = subprocess.run(
                ["tail", "-n", "200", "/var/log/supervisor/backend.out.log"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if log_result.returncode == 0:
                logs = log_result.stdout
                
                # Rechercher les erreurs liées aux images
                image_errors = []
                error_keywords = [
                    "image search error", "unsplash error", "pexels error",
                    "image validation failed", "no images found", "image url invalid"
                ]
                
                for keyword in error_keywords:
                    if keyword.lower() in logs.lower():
                        image_errors.append(keyword)
                
                result["details"].append(f"🔍 Image-related errors found: {len(image_errors)}")
                for error in image_errors:
                    result["details"].append(f"   ⚠️ {error}")
                
                # Rechercher les succès d'images
                success_keywords = [
                    "image found", "unsplash success", "pexels success",
                    "image validated", "loading intelligence generated"
                ]
                
                success_count = 0
                for keyword in success_keywords:
                    success_count += logs.lower().count(keyword.lower())
                
                result["details"].append(f"✅ Image success messages: {success_count}")
                
                # Rechercher les erreurs CORS ou réseau
                network_errors = logs.lower().count("cors") + logs.lower().count("network error")
                result["details"].append(f"🌐 Network/CORS errors: {network_errors}")
                
                if len(image_errors) == 0 and success_count > 0:
                    result["status"] = "PASS"
                elif len(image_errors) < 3:
                    result["status"] = "PARTIAL"
                else:
                    result["status"] = "FAIL"
            
            else:
                result["details"].append("⚠️ Could not read backend logs")
                result["status"] = "PARTIAL"
        
        except Exception as e:
            result["details"].append(f"❌ Error reading logs: {str(e)}")
            result["status"] = "ERROR"
        
        return result
    
    async def run_all_tests(self):
        """Exécute tous les tests"""
        await self.setup()
        
        tests = [
            self.test_paris_loading_intelligence,
            self.test_generate_activities_paris,
            self.test_activity_detail_endpoint,
            self.test_rare_city_carousel,
            self.test_bishkek_activities,
            self.test_backend_logs_analysis
        ]
        
        for test_func in tests:
            try:
                result = await test_func()
                self.test_results.append(result)
                logger.info(f"✅ {result['test_name']}: {result['status']}")
            except Exception as e:
                logger.error(f"❌ Error in {test_func.__name__}: {str(e)}")
                self.test_results.append({
                    "test_name": test_func.__name__,
                    "status": "ERROR",
                    "error": str(e)
                })
        
        await self.teardown()
        return self.test_results
    
    def print_summary(self):
        """Affiche le résumé des tests"""
        print("\n" + "="*80)
        print("🧪 IMAGE DISPLAY FLOW - TEST RESULTS SUMMARY")
        print("="*80)
        
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        partial = sum(1 for r in self.test_results if r['status'] == 'PARTIAL')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
        errors = sum(1 for r in self.test_results if r['status'] == 'ERROR')
        
        print(f"📊 RESULTS: {passed} PASS | {partial} PARTIAL | {failed} FAIL | {errors} ERROR")
        print()
        
        for result in self.test_results:
            status_icon = {
                'PASS': '✅',
                'PARTIAL': '⚠️',
                'FAIL': '❌',
                'ERROR': '💥'
            }.get(result['status'], '❓')
            
            print(f"{status_icon} {result['test_name']}: {result['status']}")
            
            if result.get('details'):
                for detail in result['details']:
                    print(f"   {detail}")
            
            if result.get('error'):
                print(f"   Error: {result['error']}")
            
            print()
        
        # Diagnostic spécifique aux problèmes signalés
        print("🎯 DIAGNOSTIC DES PROBLÈMES SIGNALÉS:")
        print("1. Photos des cartes d'activité ne s'affichent pas")
        print("2. Vidéo de loading ne se lance pas")
        print("3. Carrousel des villes rares ne s'affiche pas")
        print()
        
        # Analyser les résultats pour identifier les problèmes
        loading_intelligence_ok = any(r['test_name'] == 'Paris Loading Intelligence' and r['status'] == 'PASS' for r in self.test_results)
        activities_images_ok = any(r['test_name'] == 'Generate Activities Paris' and r['status'] == 'PASS' for r in self.test_results)
        rare_city_ok = any(r['test_name'] == 'Rare City Carousel' and r['status'] == 'PASS' for r in self.test_results)
        
        print(f"✅ Loading Intelligence (vidéo + photos): {'OK' if loading_intelligence_ok else 'PROBLÈME'}")
        print(f"✅ Images des activités: {'OK' if activities_images_ok else 'PROBLÈME'}")
        print(f"✅ Carrousel villes rares: {'OK' if rare_city_ok else 'PROBLÈME'}")
        
        overall_success = passed >= 4 and errors <= 1
        print(f"\n🏆 OVERALL RESULT: {'SUCCESS' if overall_success else 'NEEDS ATTENTION'}")
        
        return overall_success

async def main():
    """Fonction principale"""
    tester = ImageDisplayFlowTests()
    
    try:
        await tester.run_all_tests()
        success = tester.print_summary()
        
        # Retourner le code de sortie approprié
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        logger.info("Tests interrompus par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur fatale: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())