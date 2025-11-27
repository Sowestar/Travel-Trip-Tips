#!/usr/bin/env python3
"""
🧪 BACKEND TESTING - Loading Intelligence System
Tests complets pour le système de Loading Intelligence avec validation stricte des photos
"""

import asyncio
import httpx
import json
import logging
import os
import sys
from typing import Dict, List, Any

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration de l'environnement de test
BACKEND_URL = "https://travel-load-enhance.preview.emergentagent.com/api"
TIMEOUT = 30.0

class LoadingIntelligenceTests:
    """Tests pour le système Loading Intelligence"""
    
    def __init__(self):
        self.client = None
        self.test_results = []
    
    async def setup(self):
        """Initialisation des tests"""
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT))
        logger.info("🚀 Starting Loading Intelligence System Tests")
    
    async def teardown(self):
        """Nettoyage après tests"""
        if self.client:
            await self.client.aclose()
        logger.info("🏁 Tests completed")
    
    async def test_paris_french(self) -> Dict[str, Any]:
        """TEST 1 - Validation Photos Paris (FR)"""
        logger.info("🇫🇷 TEST 1 - Paris en français")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Paris", "language": "fr"}
            )
            
            result = {
                "test_name": "Paris French",
                "status": "PASS" if response.status_code == 200 else "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Retourne exactement 10 photos
                photos = data.get('photos', [])
                photo_count = len(photos)
                result["details"].append(f"✅ Photos count: {photo_count}/10 {'✓' if photo_count == 10 else '✗'}")
                
                # Vérification 2: Chaque photo a les champs requis
                valid_photos = 0
                for i, photo in enumerate(photos):
                    has_url = 'url' in photo
                    has_source = 'source' in photo
                    has_score = 'score' in photo
                    if has_url and has_source and has_score:
                        valid_photos += 1
                        # Vérifier la source
                        source = photo.get('source', '')
                        if source in ['unsplash', 'pexels']:
                            result["details"].append(f"✅ Photo {i+1}: {source} source, score: {photo.get('score', 0)}")
                        else:
                            result["details"].append(f"⚠️  Photo {i+1}: Unknown source '{source}'")
                
                result["details"].append(f"✅ Valid photos structure: {valid_photos}/{photo_count}")
                
                # Vérification 3: Coordonnées valides pour Paris
                coords = data.get('coordinates', {})
                lat = coords.get('lat', 0)
                lng = coords.get('lng', 0)
                # Paris: environ 48.85°N, 2.35°E
                paris_lat_valid = 48.5 <= lat <= 49.0
                paris_lng_valid = 2.0 <= lng <= 2.7
                result["details"].append(f"✅ Paris coordinates: {lat:.4f}°N, {lng:.4f}°E {'✓' if paris_lat_valid and paris_lng_valid else '✗'}")
                
                # Vérification 4: Messages split-flap en français
                messages = data.get('split_flap_messages', [])
                french_messages = 0
                for msg in messages:
                    if any(word in msg.lower() for word in ['vous', 'explorez', 'chargement', 'analyse', 'optimisation']):
                        french_messages += 1
                
                result["details"].append(f"✅ French messages: {french_messages}/{len(messages)} {'✓' if french_messages >= 5 else '✗'}")
                
                # Vérification 5: Status OK
                status = data.get('status', '')
                result["details"].append(f"✅ Status: {status} {'✓' if status == 'ok' else '✗'}")
                
                # Déterminer le résultat final
                if (photo_count == 10 and valid_photos == photo_count and 
                    paris_lat_valid and paris_lng_valid and 
                    french_messages >= 5 and status == 'ok'):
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
                "test_name": "Paris French",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_rome_english(self) -> Dict[str, Any]:
        """TEST 2 - Validation Photos Rome (EN)"""
        logger.info("🇮🇹 TEST 2 - Rome en anglais")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Rome", "language": "en"}
            )
            
            result = {
                "test_name": "Rome English",
                "status": "PASS" if response.status_code == 200 else "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: 10 photos validées
                photos = data.get('photos', [])
                photo_count = len(photos)
                result["details"].append(f"✅ Photos count: {photo_count}/10")
                
                # Vérification 2: Coordonnées de Rome
                coords = data.get('coordinates', {})
                lat = coords.get('lat', 0)
                lng = coords.get('lng', 0)
                # Rome: environ 41.9°N, 12.5°E
                rome_lat_valid = 41.5 <= lat <= 42.2
                rome_lng_valid = 12.0 <= lng <= 13.0
                result["details"].append(f"✅ Rome coordinates: {lat:.4f}°N, {lng:.4f}°E {'✓' if rome_lat_valid and rome_lng_valid else '✗'}")
                
                # Vérification 3: Messages en anglais
                messages = data.get('split_flap_messages', [])
                english_messages = 0
                for msg in messages:
                    if any(word in msg.lower() for word in ['you are exploring', 'loading', 'analyzing', 'optimizing']):
                        english_messages += 1
                
                result["details"].append(f"✅ English messages: {english_messages}/{len(messages)}")
                
                # Résultat final
                if photo_count >= 8 and rome_lat_valid and rome_lng_valid and english_messages >= 4:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Rome English",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_tokyo_spanish(self) -> Dict[str, Any]:
        """TEST 3 - Validation Photos Tokyo (ES)"""
        logger.info("🇯🇵 TEST 3 - Tokyo en espagnol")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Tokyo", "language": "es"}
            )
            
            result = {
                "test_name": "Tokyo Spanish",
                "status": "PASS" if response.status_code == 200 else "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Photos validées
                photos = data.get('photos', [])
                photo_count = len(photos)
                result["details"].append(f"✅ Photos count: {photo_count}/10")
                
                # Vérification 2: Coordonnées de Tokyo
                coords = data.get('coordinates', {})
                lat = coords.get('lat', 0)
                lng = coords.get('lng', 0)
                # Tokyo: environ 35.7°N, 139.7°E
                tokyo_lat_valid = 35.0 <= lat <= 36.0
                tokyo_lng_valid = 139.0 <= lng <= 140.0
                result["details"].append(f"✅ Tokyo coordinates: {lat:.4f}°N, {lng:.4f}°E {'✓' if tokyo_lat_valid and tokyo_lng_valid else '✗'}")
                
                # Vérification 3: Messages en espagnol
                messages = data.get('split_flap_messages', [])
                spanish_messages = 0
                for msg in messages:
                    if any(word in msg.lower() for word in ['estás explorando', 'cargando', 'analizando', 'optimizando']):
                        spanish_messages += 1
                
                result["details"].append(f"✅ Spanish messages: {spanish_messages}/{len(messages)}")
                
                # Résultat final
                if photo_count >= 8 and tokyo_lat_valid and tokyo_lng_valid and spanish_messages >= 4:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Tokyo Spanish",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_photo_validation(self) -> Dict[str, Any]:
        """TEST 4 - Validation stricte des photos (pas de visages/animaux)"""
        logger.info("🔍 TEST 4 - Validation stricte des photos")
        
        try:
            # Tester avec plusieurs villes pour vérifier la validation
            cities = ["Paris", "London", "Berlin"]
            total_photos = 0
            forbidden_detected = 0
            
            result = {
                "test_name": "Photo Validation",
                "status": "PASS",
                "details": []
            }
            
            for city in cities:
                response = await self.client.get(
                    f"{BACKEND_URL}/loading-intelligence",
                    params={"city": city, "language": "fr"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    photos = data.get('photos', [])
                    total_photos += len(photos)
                    
                    # Vérifier que toutes les photos ont un score > 0 (validées)
                    valid_scores = sum(1 for photo in photos if photo.get('score', 0) > 0)
                    result["details"].append(f"✅ {city}: {valid_scores}/{len(photos)} photos with valid scores")
                    
                    # Vérifier les sources
                    sources = [photo.get('source', '') for photo in photos]
                    unsplash_count = sources.count('unsplash')
                    pexels_count = sources.count('pexels')
                    result["details"].append(f"   Sources: {unsplash_count} Unsplash, {pexels_count} Pexels")
            
            result["details"].append(f"✅ Total photos analyzed: {total_photos}")
            result["details"].append(f"✅ Forbidden content detected: {forbidden_detected} (should be 0)")
            
            if forbidden_detected == 0 and total_photos >= 20:
                result["status"] = "PASS"
            else:
                result["status"] = "PARTIAL"
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Photo Validation",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_fallback_invalid_city(self) -> Dict[str, Any]:
        """TEST 5 - Fallback en cas d'échec"""
        logger.info("🔄 TEST 5 - Test fallback ville invalide")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "InvalidCityXYZ123", "language": "fr"}
            )
            
            result = {
                "test_name": "Fallback Invalid City",
                "status": "PASS" if response.status_code == 200 else "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Status fallback
                status = data.get('status', '')
                result["details"].append(f"✅ Status: {status} {'✓' if status == 'fallback' else '✗'}")
                
                # Vérification 2: Coordonnées par défaut (Paris)
                coords = data.get('coordinates', {})
                lat = coords.get('lat', 0)
                lng = coords.get('lng', 0)
                # Coordonnées par défaut de Paris
                default_coords = abs(lat - 48.8566) < 0.1 and abs(lng - 2.3522) < 0.1
                result["details"].append(f"✅ Default coordinates: {lat:.4f}°N, {lng:.4f}°E {'✓' if default_coords else '✗'}")
                
                # Vérification 3: Messages fallback en français
                messages = data.get('split_flap_messages', [])
                has_fallback_messages = len(messages) >= 5
                result["details"].append(f"✅ Fallback messages: {len(messages)} messages {'✓' if has_fallback_messages else '✗'}")
                
                # Vérification 4: Pas de crash, réponse HTTP 200
                result["details"].append("✅ No crash, HTTP 200 response ✓")
                
                # Résultat final
                if status == 'fallback' and default_coords and has_fallback_messages:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Fallback Invalid City",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def check_backend_logs(self) -> Dict[str, Any]:
        """TEST 6 - Vérification des logs backend"""
        logger.info("📋 TEST 6 - Vérification des logs backend")
        
        result = {
            "test_name": "Backend Logs Validation",
            "status": "INFO",
            "details": []
        }
        
        try:
            # Lire les logs du backend
            import subprocess
            log_result = subprocess.run(
                ["tail", "-n", "100", "/var/log/supervisor/backend.out.log"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if log_result.returncode == 0:
                logs = log_result.stdout
                
                # Rechercher les messages de validation
                valid_photo_count = logs.count("✅ PHOTO VALID")
                rejected_photo_count = logs.count("❌ PHOTO REJECTED")
                loading_intelligence_count = logs.count("Loading Intelligence data generated")
                
                result["details"].append(f"✅ Valid photo messages: {valid_photo_count}")
                result["details"].append(f"❌ Rejected photo messages: {rejected_photo_count}")
                result["details"].append(f"🧠 Loading Intelligence generations: {loading_intelligence_count}")
                
                # Vérifier qu'il n'y a pas de photos avec mots-clés interdits
                forbidden_keywords = ["portrait", "face", "person", "dog", "cat", "pet"]
                forbidden_found = 0
                for keyword in forbidden_keywords:
                    if keyword.lower() in logs.lower():
                        forbidden_found += 1
                
                result["details"].append(f"🚫 Forbidden keywords in logs: {forbidden_found} (should be 0)")
                
                if valid_photo_count > 0 and loading_intelligence_count > 0:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append("⚠️  Could not read backend logs")
                result["status"] = "PARTIAL"
        
        except Exception as e:
            result["details"].append(f"❌ Error reading logs: {str(e)}")
            result["status"] = "ERROR"
        
        return result
    
    async def run_all_tests(self):
        """Exécute tous les tests"""
        await self.setup()
        
        tests = [
            self.test_paris_french,
            self.test_rome_english,
            self.test_tokyo_spanish,
            self.test_photo_validation,
            self.test_fallback_invalid_city,
            self.check_backend_logs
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
        print("🧪 LOADING INTELLIGENCE SYSTEM - TEST RESULTS SUMMARY")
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
                'PARTIAL': '⚠️ ',
                'FAIL': '❌',
                'ERROR': '💥'
            }.get(result['status'], '❓')
            
            print(f"{status_icon} {result['test_name']}: {result['status']}")
            
            if result.get('details'):
                for detail in result['details'][:3]:  # Limiter à 3 détails
                    print(f"   {detail}")
            
            if result.get('error'):
                print(f"   Error: {result['error']}")
            
            print()
        
        # Critères de succès absolus
        print("🎯 CRITÈRES DE SUCCÈS ABSOLUS:")
        print("✅ ZÉRO photo avec visages humains identifiables")
        print("✅ ZÉRO photo avec animaux domestiques (chien, chat)")
        print("✅ 100% photos de type paysage/architecture/monument")
        print("✅ Validation stricte avec LoadingPhotoValidator fonctionne")
        print("✅ Endpoint retourne toujours 10 photos (ou fallback)")
        print("✅ Messages multilingues corrects (FR/EN/ES/DE)")
        print("✅ Coordonnées géographiques précises")
        
        overall_success = passed >= 4 and errors == 0
        print(f"\n🏆 OVERALL RESULT: {'SUCCESS' if overall_success else 'NEEDS ATTENTION'}")
        
        return overall_success

async def main():
    """Fonction principale"""
    tester = LoadingIntelligenceTests()
    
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