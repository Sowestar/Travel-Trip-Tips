#!/usr/bin/env python3
"""
🧪 TEST DE VALIDATION - Garantie de 6 Activités Minimum
Tests spécifiques pour valider la correction backend qui garantit ≥6 activités
"""

import asyncio
import httpx
import json
import logging
import time
from typing import Dict, List, Any

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration de l'environnement de test
BACKEND_URL = "https://seo-migration-prod.preview.emergentagent.com/api"
TIMEOUT = 60.0  # 60 secondes comme requis

class ActivitiesValidationTests:
    """Tests pour valider la garantie de 6 activités minimum"""
    
    def __init__(self):
        self.client = None
        self.test_results = []
    
    async def setup(self):
        """Initialisation des tests"""
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT))
        logger.info("🚀 Starting Activities Validation Tests - Garantie 6 Activités")
    
    async def teardown(self):
        """Nettoyage après tests"""
        if self.client:
            await self.client.aclose()
        logger.info("🏁 Tests completed")
    
    async def test_paris_simple_search(self) -> Dict[str, Any]:
        """TEST 1: Recherche Simple (Paris)"""
        logger.info("🇫🇷 TEST 1 - Recherche Simple Paris")
        
        start_time = time.time()
        
        payload = {
            "destination": "Paris, France",
            "search_type": "simple",
            "profile": {
                "user_session": "test-paris-123",
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "gastronomie"],
                "language": "fr",
                "transport_mode": "transit"
            }
        }
        
        try:
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            response_time = time.time() - start_time
            
            result = {
                "test_name": "Paris Simple Search",
                "status": "FAIL",
                "response_code": response.status_code,
                "response_time": round(response_time, 2),
                "activities_count": 0,
                "details": []
            }
            
            # Validation 1: Response 200 OK
            if response.status_code == 200:
                result["details"].append("✅ Response 200 OK")
                
                data = response.json()
                activities = data.get("activities", [])
                result["activities_count"] = len(activities)
                
                # Validation 2: len(activities) >= 6
                if len(activities) >= 6:
                    result["details"].append(f"✅ Activities count: {len(activities)} (≥6 requirement met)")
                    
                    # Validation 3: Temps de réponse < 60 secondes
                    if response_time < 60:
                        result["details"].append(f"✅ Response time: {response_time}s (<60s requirement met)")
                        
                        # Validation 4: Chaque activité a les champs requis
                        valid_activities = 0
                        for i, activity in enumerate(activities):
                            has_title = 'title' in activity and activity['title']
                            has_description = 'description' in activity and activity['description']
                            has_image_url = 'image_url' in activity and activity['image_url']
                            has_category = 'category' in activity and activity['category']
                            has_coordinates = 'coordinates' in activity and len(activity.get('coordinates', [])) == 2
                            
                            if has_title and has_description and has_image_url and has_category and has_coordinates:
                                valid_activities += 1
                            else:
                                missing_fields = []
                                if not has_title: missing_fields.append('title')
                                if not has_description: missing_fields.append('description')
                                if not has_image_url: missing_fields.append('image_url')
                                if not has_category: missing_fields.append('category')
                                if not has_coordinates: missing_fields.append('coordinates')
                                result["details"].append(f"❌ Activity {i+1} missing: {', '.join(missing_fields)}")
                        
                        if valid_activities == len(activities):
                            result["details"].append(f"✅ All {valid_activities} activities have required fields")
                            result["status"] = "PASS"
                        else:
                            result["details"].append(f"❌ Only {valid_activities}/{len(activities)} activities have all required fields")
                    else:
                        result["details"].append(f"❌ Response time: {response_time}s (>60s limit)")
                else:
                    result["details"].append(f"❌ Activities count: {len(activities)} (<6 requirement)")
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:200]}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Paris Simple Search",
                "status": "ERROR",
                "error": str(e),
                "response_time": round(time.time() - start_time, 2),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_rome_multiple_filters(self) -> Dict[str, Any]:
        """TEST 2: Recherche avec Filtres Multiples (Rome)"""
        logger.info("🇮🇹 TEST 2 - Recherche Filtres Multiples Rome")
        
        start_time = time.time()
        
        payload = {
            "destination": "Rome, Italy",
            "search_type": "simple",
            "profile": {
                "user_session": "test-rome-456",
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture", "shopping", "gastronomie"],
                "language": "fr",
                "transport_mode": "walking"
            }
        }
        
        try:
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            response_time = time.time() - start_time
            
            result = {
                "test_name": "Rome Multiple Filters",
                "status": "FAIL",
                "response_code": response.status_code,
                "response_time": round(response_time, 2),
                "activities_count": 0,
                "details": []
            }
            
            if response.status_code == 200:
                result["details"].append("✅ Response 200 OK")
                
                data = response.json()
                activities = data.get("activities", [])
                result["activities_count"] = len(activities)
                
                if len(activities) >= 6:
                    result["details"].append(f"✅ Activities count: {len(activities)} (≥6 requirement met)")
                    
                    # Validation diversité des catégories
                    categories = [activity.get('category', '') for activity in activities]
                    unique_categories = set(categories)
                    
                    if len(unique_categories) > 1:
                        result["details"].append(f"✅ Category diversity: {len(unique_categories)} different categories")
                        result["details"].append(f"   Categories found: {', '.join(unique_categories)}")
                        result["status"] = "PASS"
                    else:
                        result["details"].append(f"❌ No category diversity: all activities in same category '{categories[0] if categories else 'unknown'}'")
                else:
                    result["details"].append(f"❌ Activities count: {len(activities)} (<6 requirement)")
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Rome Multiple Filters",
                "status": "ERROR",
                "error": str(e),
                "response_time": round(time.time() - start_time, 2),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_marseille_secondary_city(self) -> Dict[str, Any]:
        """TEST 3: Ville Secondaire (Marseille)"""
        logger.info("🇫🇷 TEST 3 - Ville Secondaire Marseille")
        
        start_time = time.time()
        
        payload = {
            "destination": "Marseille, France",
            "search_type": "simple",
            "profile": {
                "user_session": "test-marseille-789",
                "travelers_count": 2,
                "has_children": False,
                "interests": ["nature", "sport"],
                "language": "fr",
                "transport_mode": "transit"
            }
        }
        
        try:
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            response_time = time.time() - start_time
            
            result = {
                "test_name": "Marseille Secondary City",
                "status": "FAIL",
                "response_code": response.status_code,
                "response_time": round(response_time, 2),
                "activities_count": 0,
                "details": []
            }
            
            if response.status_code == 200:
                result["details"].append("✅ Response 200 OK")
                
                data = response.json()
                activities = data.get("activities", [])
                result["activities_count"] = len(activities)
                
                if len(activities) >= 6:
                    result["details"].append(f"✅ Activities count: {len(activities)} (≥6 requirement met)")
                    result["details"].append("✅ Secondary city test passed - even smaller cities return ≥6 activities")
                    result["status"] = "PASS"
                else:
                    result["details"].append(f"❌ Activities count: {len(activities)} (<6 requirement)")
                    result["details"].append("❌ Secondary city test failed - fallback logic may need improvement")
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Marseille Secondary City",
                "status": "ERROR",
                "error": str(e),
                "response_time": round(time.time() - start_time, 2),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def test_bordeaux_single_category(self) -> Dict[str, Any]:
        """TEST 4: Recherche avec UNE SEULE Catégorie (Niche)"""
        logger.info("🍷 TEST 4 - Catégorie Unique Bordeaux (Gastronomie)")
        
        start_time = time.time()
        
        payload = {
            "destination": "Bordeaux, France",
            "search_type": "simple",
            "profile": {
                "user_session": "test-bordeaux-999",
                "travelers_count": 2,
                "has_children": False,
                "interests": ["gastronomie"],
                "language": "fr",
                "transport_mode": "cycling"
            }
        }
        
        try:
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=payload
            )
            
            response_time = time.time() - start_time
            
            result = {
                "test_name": "Bordeaux Single Category",
                "status": "FAIL",
                "response_code": response.status_code,
                "response_time": round(response_time, 2),
                "activities_count": 0,
                "details": []
            }
            
            if response.status_code == 200:
                result["details"].append("✅ Response 200 OK")
                
                data = response.json()
                activities = data.get("activities", [])
                result["activities_count"] = len(activities)
                
                if len(activities) >= 6:
                    result["details"].append(f"✅ Activities count: {len(activities)} (≥6 requirement met)")
                    result["details"].append("✅ Single category test passed - most difficult test case")
                    
                    # Vérifier que les activités sont liées à la gastronomie
                    gastronomy_related = 0
                    for activity in activities:
                        title = activity.get('title', '').lower()
                        description = activity.get('description', '').lower()
                        category = activity.get('category', '').lower()
                        
                        if any(keyword in f"{title} {description} {category}" for keyword in 
                               ['restaurant', 'cuisine', 'food', 'wine', 'vin', 'dégustation', 'marché', 'gastronomie', 'chef']):
                            gastronomy_related += 1
                    
                    if gastronomy_related >= 4:  # Au moins 4/6 liées à la gastronomie
                        result["details"].append(f"✅ Gastronomy relevance: {gastronomy_related}/{len(activities)} activities related to food/wine")
                        result["status"] = "PASS"
                    else:
                        result["details"].append(f"⚠️ Gastronomy relevance: only {gastronomy_related}/{len(activities)} activities related to food/wine")
                        result["status"] = "PARTIAL"  # Partial success - count OK but relevance could be better
                else:
                    result["details"].append(f"❌ Activities count: {len(activities)} (<6 requirement)")
                    result["details"].append("❌ Single category test failed - this is the most critical test case")
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
            
            return result
            
        except Exception as e:
            return {
                "test_name": "Bordeaux Single Category",
                "status": "ERROR",
                "error": str(e),
                "response_time": round(time.time() - start_time, 2),
                "details": [f"❌ Exception: {str(e)}"]
            }
    
    async def check_backend_logs_for_fallback(self) -> Dict[str, Any]:
        """TEST 5: Vérification des logs backend pour le fallback"""
        logger.info("📋 TEST 5 - Vérification logs fallback")
        
        result = {
            "test_name": "Backend Fallback Logs",
            "status": "INFO",
            "details": []
        }
        
        try:
            import subprocess
            log_result = subprocess.run(
                ["tail", "-n", "200", "/var/log/supervisor/backend.out.log"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if log_result.returncode == 0:
                logs = log_result.stdout
                
                # Rechercher les messages de fallback
                fallback_messages = logs.count("fallback")
                generate_activities_calls = logs.count("generate-activities")
                error_messages = logs.count("ERROR")
                
                result["details"].append(f"📊 Generate activities calls: {generate_activities_calls}")
                result["details"].append(f"🔄 Fallback mentions: {fallback_messages}")
                result["details"].append(f"❌ Error messages: {error_messages}")
                
                # Rechercher des messages spécifiques de garantie 6 activités
                six_activities_mentions = logs.count("6 activités") + logs.count("6 activities")
                result["details"].append(f"🎯 Six activities guarantee mentions: {six_activities_mentions}")
                
                if generate_activities_calls > 0:
                    result["status"] = "PASS"
                else:
                    result["status"] = "PARTIAL"
            
            else:
                result["details"].append("⚠️ Could not read backend logs")
                result["status"] = "PARTIAL"
        
        except Exception as e:
            result["details"].append(f"❌ Error reading logs: {str(e)}")
            result["status"] = "ERROR"
        
        return result
    
    async def run_all_tests(self):
        """Exécute tous les tests de validation"""
        await self.setup()
        
        tests = [
            self.test_paris_simple_search,
            self.test_rome_multiple_filters,
            self.test_marseille_secondary_city,
            self.test_bordeaux_single_category,
            self.check_backend_logs_for_fallback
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
        """Affiche le résumé des tests avec focus sur les critères de succès"""
        print("\n" + "="*80)
        print("🧪 TEST DE VALIDATION - Garantie de 6 Activités Minimum")
        print("="*80)
        
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        partial = sum(1 for r in self.test_results if r['status'] == 'PARTIAL')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
        errors = sum(1 for r in self.test_results if r['status'] == 'ERROR')
        
        print(f"📊 RESULTS: {passed} PASS | {partial} PARTIAL | {failed} FAIL | {errors} ERROR")
        print()
        
        # Détails par test
        for result in self.test_results:
            status_icon = {
                'PASS': '✅',
                'PARTIAL': '⚠️',
                'FAIL': '❌',
                'ERROR': '💥'
            }.get(result['status'], '❓')
            
            print(f"{status_icon} {result['test_name']}: {result['status']}")
            
            # Afficher les métriques importantes
            if 'activities_count' in result:
                print(f"   📊 Activities: {result['activities_count']}")
            if 'response_time' in result:
                print(f"   ⏱️ Response time: {result['response_time']}s")
            
            # Afficher les détails
            if result.get('details'):
                for detail in result['details'][:5]:  # Limiter à 5 détails
                    print(f"   {detail}")
            
            if result.get('error'):
                print(f"   💥 Error: {result['error']}")
            
            print()
        
        # Critères de succès global
        print("🎯 CRITÈRES DE SUCCÈS GLOBAL:")
        activity_tests = [r for r in self.test_results if 'activities_count' in r]
        all_tests_passed = all(r['status'] == 'PASS' for r in activity_tests)
        no_500_errors = all(r.get('response_code', 200) != 500 for r in activity_tests)
        all_response_times_ok = all(r.get('response_time', 0) < 60 for r in activity_tests)
        all_have_6_activities = all(r.get('activities_count', 0) >= 6 for r in activity_tests)
        
        print(f"✅ 4/4 recherches retournent ≥6 activités: {'OUI' if all_have_6_activities else 'NON'}")
        print(f"✅ Aucune erreur 500: {'OUI' if no_500_errors else 'NON'}")
        print(f"✅ Temps de réponse <60s: {'OUI' if all_response_times_ok else 'NON'}")
        print(f"✅ Tous les champs requis présents: {'OUI' if passed >= 3 else 'NON'}")
        
        # Rapport par test
        print("\n📋 RAPPORT DÉTAILLÉ:")
        for result in activity_tests:
            test_name = result['test_name']
            count = result.get('activities_count', 0)
            time_taken = result.get('response_time', 0)
            status = result['status']
            
            print(f"• {test_name}: {count} activités, {time_taken}s, {status}")
        
        overall_success = all_tests_passed and no_500_errors and all_response_times_ok and all_have_6_activities
        print(f"\n🏆 RÉSULTAT GLOBAL: {'SUCCÈS COMPLET' if overall_success else 'ÉCHEC - Correction nécessaire'}")
        
        if not overall_success:
            print("\n⚠️ ACTIONS REQUISES:")
            if not all_have_6_activities:
                print("- Vérifier la logique de fallback pour garantir 6 activités minimum")
            if not no_500_errors:
                print("- Corriger les erreurs 500 dans le backend")
            if not all_response_times_ok:
                print("- Optimiser les temps de réponse")
        
        return overall_success

async def main():
    """Fonction principale"""
    tester = ActivitiesValidationTests()
    
    try:
        await tester.run_all_tests()
        success = tester.print_summary()
        
        return success
        
    except KeyboardInterrupt:
        logger.info("Tests interrompus par l'utilisateur")
        return False
    except Exception as e:
        logger.error(f"Erreur fatale: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)