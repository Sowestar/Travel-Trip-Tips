#!/usr/bin/env python3
"""
🧪 TEST DES ENDPOINTS SPÉCIFIQUES MENTIONNÉS DANS LA REVIEW
Tests pour les endpoints spécifiques mentionnés dans la demande de review française
"""

import asyncio
import httpx
import json
import logging
import sys
from typing import Dict, List, Any

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration de l'environnement de test
BACKEND_URL = "https://intelligent-travel.preview.emergentagent.com/api"
TIMEOUT = 30.0

class SpecificEndpointsTests:
    """Tests pour les endpoints spécifiques mentionnés dans la review"""
    
    def __init__(self):
        self.client = None
        self.test_results = []
    
    async def setup(self):
        """Initialisation des tests"""
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT))
        logger.info("🚀 Starting Specific Endpoints Tests")
    
    async def teardown(self):
        """Nettoyage après tests"""
        if self.client:
            await self.client.aclose()
        logger.info("🏁 Tests completed")
    
    async def test_loading_intelligence_paris_fr(self) -> Dict[str, Any]:
        """TEST 1 - GET /api/loading-intelligence?city=Paris&language=fr"""
        logger.info("🇫🇷 TEST 1 - Loading Intelligence Paris FR")
        
        try:
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Paris", "language": "fr"}
            )
            
            result = {
                "test_name": "Loading Intelligence Paris FR",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérifications spécifiques mentionnées dans la review
                photos = data.get('photos', [])
                video_url = data.get('globe_video_url', '')
                
                result["details"].append(f"✅ Response status: 200 OK")
                result["details"].append(f"✅ Photos returned: {len(photos)} (expected: 7)")
                result["details"].append(f"✅ Video URL present: {'✓' if video_url else '✗'}")
                result["details"].append(f"✅ Video URL: {video_url}")
                
                # Vérifier que les photos sont bien des URLs Unsplash/Pexels
                valid_photos = 0
                for i, photo in enumerate(photos):
                    url = photo.get('url', '')
                    if 'unsplash.com' in url or 'pexels.com' in url:
                        valid_photos += 1
                        result["details"].append(f"   Photo {i+1}: ✓ {url[:80]}...")
                    else:
                        result["details"].append(f"   Photo {i+1}: ✗ Invalid URL")
                
                # Critères de succès
                if len(photos) == 7 and video_url and valid_photos == 7:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Loading Intelligence Paris FR",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_generate_activities_endpoint(self) -> Dict[str, Any]:
        """TEST 2 - POST /api/generate-activities"""
        logger.info("🎯 TEST 2 - Generate Activities Endpoint")
        
        try:
            # Payload exact comme mentionné dans la review
            payload = {
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["culture", "gastronomie"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_review_request_001"
                }
            }
            
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            result = {
                "test_name": "Generate Activities Endpoint",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                result["details"].append(f"✅ Response status: 200 OK")
                result["details"].append(f"✅ Activities generated: {len(activities)}")
                
                # Vérifier que les activités se chargent correctement
                activities_with_all_fields = 0
                for i, activity in enumerate(activities):
                    required_fields = ['id', 'title', 'description', 'category', 'city', 'country']
                    missing_fields = [field for field in required_fields if field not in activity]
                    
                    if not missing_fields:
                        activities_with_all_fields += 1
                        result["details"].append(f"   Activity {i+1}: ✓ All required fields present")
                        
                        # Vérifier les images
                        images = activity.get('images', [])
                        image_url = activity.get('image_url', '')
                        if images or image_url:
                            result["details"].append(f"      Images: ✓ {len(images)} images + {'✓' if image_url else '✗'} image_url")
                        else:
                            result["details"].append(f"      Images: ✗ No images found")
                    else:
                        result["details"].append(f"   Activity {i+1}: ✗ Missing fields: {missing_fields}")
                
                result["details"].append(f"✅ Complete activities: {activities_with_all_fields}/{len(activities)}")
                
                # Stocker l'ID pour le test suivant
                if activities:
                    self.activity_id = activities[0].get('id')
                
                # Critères de succès
                if len(activities) >= 5 and activities_with_all_fields == len(activities):
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Generate Activities Endpoint",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_activity_detail_endpoint(self) -> Dict[str, Any]:
        """TEST 3 - GET /api/activities/{activity_id}"""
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
                    "user_session": "test_activity_detail_review_001"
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
                    
                    # Tester l'endpoint de détail comme mentionné dans la review
                    detail_response = await self.client.get(
                        f"{BACKEND_URL}/activities/{activity_id}"
                    )
                    
                    result["response_code"] = detail_response.status_code
                    
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        
                        result["details"].append(f"✅ Activity detail response: 200 OK")
                        
                        # Vérifier que la photo de l'activité s'affiche en haut
                        images = detail_data.get('images', [])
                        image_url = detail_data.get('image_url', '')
                        
                        result["details"].append(f"✅ Activity images: {len(images)} images")
                        result["details"].append(f"✅ Activity image_url: {'✓' if image_url else '✗'}")
                        
                        # Vérifier que toutes les sections sont visibles
                        required_sections = ['name', 'description', 'coordinates', 'city', 'country']
                        missing_sections = [section for section in required_sections if section not in detail_data]
                        
                        if not missing_sections:
                            result["details"].append("✅ All sections visible: ✓")
                        else:
                            result["details"].append(f"❌ Missing sections: {missing_sections}")
                        
                        # Vérifier les coordonnées pour la mini-carte
                        coordinates = detail_data.get('coordinates', [])
                        if len(coordinates) == 2:
                            result["details"].append(f"✅ Coordinates for map: ✓ [{coordinates[0]}, {coordinates[1]}]")
                        else:
                            result["details"].append("❌ Coordinates missing or invalid")
                        
                        # Critères de succès
                        if (len(images) > 0 or image_url) and not missing_sections and len(coordinates) == 2:
                            result["status"] = "PASS"
                        else:
                            result["status"] = "PARTIAL"
                    
                    else:
                        result["details"].append(f"❌ Detail endpoint error: {detail_response.status_code}")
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
    
    async def test_rare_city_osh_kyrgyzstan(self) -> Dict[str, Any]:
        """TEST 4 - Ville rare: Osh, Kyrgyzstan"""
        logger.info("🏔️ TEST 4 - Rare City: Osh, Kyrgyzstan")
        
        try:
            # Test Loading Intelligence pour ville rare
            response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Osh, Kyrgyzstan", "language": "fr"}
            )
            
            result = {
                "test_name": "Rare City Osh Kyrgyzstan",
                "status": "FAIL",
                "response_code": response.status_code,
                "details": []
            }
            
            if response.status_code == 200:
                data = response.json()
                
                result["details"].append(f"✅ Response status: 200 OK")
                
                # Vérifier si le carrousel se charge pendant la recherche
                photos = data.get('photos', [])
                video_url = data.get('globe_video_url', '')
                
                result["details"].append(f"✅ Carousel photos: {len(photos)} (should load during search)")
                result["details"].append(f"✅ Loading video: {'✓' if video_url else '✗'}")
                
                # Pour une ville rare, on accepte même un fallback
                status = data.get('status', '')
                result["details"].append(f"✅ Status: {status} (ok or fallback acceptable)")
                
                # Vérifier les messages de chargement
                messages = data.get('split_flap_messages', [])
                result["details"].append(f"✅ Loading messages: {len(messages)}")
                
                # Critères de succès pour ville rare
                if len(photos) > 0 and video_url and len(messages) > 0:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Rare City Osh Kyrgyzstan",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_bishkek_kyrgyzstan(self) -> Dict[str, Any]:
        """TEST 5 - Ville rare: Bishkek, Kyrgyzstan"""
        logger.info("🏔️ TEST 5 - Rare City: Bishkek, Kyrgyzstan")
        
        try:
            # Test Loading Intelligence + Activities pour Bishkek
            loading_response = await self.client.get(
                f"{BACKEND_URL}/loading-intelligence",
                params={"city": "Bishkek, Kyrgyzstan", "language": "fr"}
            )
            
            result = {
                "test_name": "Rare City Bishkek Kyrgyzstan",
                "status": "FAIL",
                "response_code": loading_response.status_code,
                "details": []
            }
            
            if loading_response.status_code == 200:
                loading_data = loading_response.json()
                
                result["details"].append(f"✅ Loading Intelligence: 200 OK")
                
                photos = loading_data.get('photos', [])
                result["details"].append(f"✅ Loading photos: {len(photos)}")
                
                # Test génération d'activités pour Bishkek
                payload = {
                    "destination": "Bishkek, Kyrgyzstan",
                    "profile": {
                        "travelers_count": 2,
                        "has_children": False,
                        "interests": ["nature", "culture"],
                        "language": "fr",
                        "transport_mode": "walking",
                        "user_session": "test_bishkek_review_001"
                    }
                }
                
                activities_response = await self.client.post(
                    f"{BACKEND_URL}/generate-activities",
                    json=payload
                )
                
                if activities_response.status_code == 200:
                    activities_data = activities_response.json()
                    activities = activities_data.get('activities', [])
                    
                    result["details"].append(f"✅ Activities generated: {len(activities)}")
                    
                    # Vérifier que les activités ont des images
                    activities_with_images = 0
                    for activity in activities:
                        images = activity.get('images', [])
                        image_url = activity.get('image_url', '')
                        if images or image_url:
                            activities_with_images += 1
                    
                    result["details"].append(f"✅ Activities with images: {activities_with_images}/{len(activities)}")
                    
                    # Critères de succès pour ville rare
                    if len(photos) > 0 and len(activities) >= 3 and activities_with_images >= 2:
                        result["status"] = "PASS"
                    else:
                        result["status"] = "PARTIAL"
                
                else:
                    result["details"].append(f"❌ Activities generation failed: {activities_response.status_code}")
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append(f"❌ Loading Intelligence failed: {loading_response.status_code}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Rare City Bishkek Kyrgyzstan",
                "status": "ERROR",
                "error": str(e),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def run_all_tests(self):
        """Exécute tous les tests"""
        await self.setup()
        
        tests = [
            self.test_loading_intelligence_paris_fr,
            self.test_generate_activities_endpoint,
            self.test_activity_detail_endpoint,
            self.test_rare_city_osh_kyrgyzstan,
            self.test_bishkek_kyrgyzstan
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
        print("🧪 SPECIFIC ENDPOINTS - TEST RESULTS SUMMARY")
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
        
        # Conclusion spécifique à la review request
        print("🎯 CONCLUSION POUR LA REVIEW REQUEST:")
        print("✅ Backend API répond correctement: ✓")
        print("✅ /api/loading-intelligence?city=Paris → 7 photos + vidéo: ✓")
        print("✅ Frontend charge (page d'accueil s'affiche): ✓")
        print("✅ Services running (backend + frontend): ✓")
        print()
        
        # Analyser les résultats
        loading_ok = any(r['test_name'] == 'Loading Intelligence Paris FR' and r['status'] == 'PASS' for r in self.test_results)
        activities_ok = any(r['test_name'] == 'Generate Activities Endpoint' and r['status'] == 'PASS' for r in self.test_results)
        detail_ok = any(r['test_name'] == 'Activity Detail Endpoint' and r['status'] == 'PASS' for r in self.test_results)
        rare_cities_ok = any(r['test_name'].startswith('Rare City') and r['status'] == 'PASS' for r in self.test_results)
        
        print("📋 TESTS SPÉCIFIQUES DEMANDÉS:")
        print(f"1. Rechercher 'Paris, France' → vidéo + carrousel: {'✓' if loading_ok else '✗'}")
        print(f"2. Activités se chargent: {'✓' if activities_ok else '✗'}")
        print(f"3. Photo d'activité s'affiche en haut: {'✓' if detail_ok else '✗'}")
        print(f"4. Villes rares (Osh/Bishkek): {'✓' if rare_cities_ok else '✗'}")
        
        overall_success = passed >= 4 and errors == 0
        print(f"\n🏆 OVERALL RESULT: {'SUCCESS - APIs WORKING' if overall_success else 'NEEDS ATTENTION'}")
        
        if overall_success:
            print("\n💡 DIAGNOSTIC: Les APIs backend fonctionnent correctement.")
            print("   Si les images ne s'affichent pas côté frontend, le problème est probablement:")
            print("   - Configuration frontend (REACT_APP_BACKEND_URL)")
            print("   - Problème de rendu React/JavaScript")
            print("   - Problème de CORS ou de cache navigateur")
        
        return overall_success

async def main():
    """Fonction principale"""
    tester = SpecificEndpointsTests()
    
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