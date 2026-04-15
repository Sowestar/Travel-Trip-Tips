#!/usr/bin/env python3
"""
🧪 TEST INTÉGRATION SHOPPING STRICT V2 DANS SERVER.PY

Tests d'intégration pour vérifier que la validation stricte shopping
est correctement intégrée dans le flux principal de server.py.

Points d'intégration testés:
1. Import du pipeline strict V2
2. Validation stricte à l'acceptation des images (ligne ~5281)
3. Validation dans select_best_image() (ligne ~1401)
"""

import sys
import os
import asyncio
import httpx
import json
from unittest.mock import patch, MagicMock

# Add backend to path
sys.path.insert(0, '/app/backend')

from server import UnsplashService, app
from strict_image_pipeline_v2 import (
    validate_shopping_image_strict,
    detect_shopping_subtype
)


def log_test_result(test_name: str, passed: bool, details: str = ""):
    """Log formaté pour résultat de test"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{status} | {test_name}")
    if details:
        print(f"       └── {details}")


class TestShoppingStrictIntegration:
    """Tests d'intégration pour Shopping Strict V2"""
    
    def __init__(self):
        self.unsplash_service = UnsplashService("test_key")
    
    def test_imports_available(self):
        """Test 1: Vérifier que tous les imports sont disponibles"""
        try:
            # Test imports from server.py
            from server import UnsplashService, app
            
            # Test imports from strict_image_pipeline_v2
            from strict_image_pipeline_v2 import (
                validate_shopping_image_strict,
                detect_shopping_subtype,
                route_category_v2,
                hard_context_filter_v2,
                should_use_golden_set_shopping,
                SHOPPING_FORBIDDEN_SIGNALS
            )
            
            log_test_result(
                "Imports disponibles",
                True,
                "Tous les imports nécessaires sont disponibles"
            )
            return True
            
        except ImportError as e:
            log_test_result(
                "Imports disponibles", 
                False, 
                f"Import error: {e}"
            )
            return False
    
    def test_unsplash_service_integration(self):
        """Test 2: Tester l'intégration dans UnsplashService.select_best_image"""
        
        # Mock image results with forbidden content for shopping
        mock_results = [
            {
                'id': 'castle-image-123',
                'description': 'Beautiful castle with gardens',
                'alt_description': 'Medieval castle architecture',
                'urls': {'regular': 'https://images.unsplash.com/castle-123'},
                'user': {'name': 'Test User'},
                'tags': [{'title': 'castle'}, {'title': 'architecture'}]
            },
            {
                'id': 'mall-image-456', 
                'description': 'Shopping mall interior with storefronts',
                'alt_description': 'Modern shopping center',
                'urls': {'regular': 'https://images.unsplash.com/mall-456'},
                'user': {'name': 'Test User'},
                'tags': [{'title': 'shopping'}, {'title': 'mall'}]
            }
        ]
        
        # Test concepts for shopping category
        shopping_concepts = {
            'landmark': 'centre commercial',
            'activity_type': 'shopping',
            'category': 'shopping',
            'all_concepts': ['shopping', 'mall', 'boutique']
        }
        
        # Test with shopping query - should reject castle, accept mall
        query = "centre commercial shopping mall"
        city = "Paris, France"
        
        try:
            # This should internally use the strict validation
            best_image = self.unsplash_service.select_best_image(
                mock_results, 
                shopping_concepts, 
                query, 
                diversity_index=0,
                city=city
            )
            
            # Should return the mall image, not the castle
            if best_image and 'mall' in best_image.get('id', ''):
                log_test_result(
                    "UnsplashService intégration shopping",
                    True,
                    "Images château rejetées, images mall acceptées"
                )
                return True
            else:
                log_test_result(
                    "UnsplashService intégration shopping",
                    False,
                    f"Mauvaise sélection d'image: {best_image.get('id') if best_image else 'None'}"
                )
                return False
                
        except Exception as e:
            log_test_result(
                "UnsplashService intégration shopping",
                False,
                f"Erreur lors du test: {e}"
            )
            return False
    
    def test_shopping_validation_functions(self):
        """Test 3: Tester les fonctions de validation shopping directement"""
        
        test_cases = [
            # (description, activity_title, expected_valid, test_name)
            ("Beautiful castle with gardens", "Centre Commercial Les Halles", False, "Château rejeté"),
            ("Mountain landscape with snow", "Shopping Mall", False, "Montagne rejetée"), 
            ("Stadium with crowd cheering", "Passage du Havre", False, "Stade rejeté"),
            ("Shopping mall interior with storefronts", "Centre Commercial", True, "Mall accepté"),
            ("Covered passage with shop windows", "Galerie Marchande", True, "Passage accepté")
        ]
        
        passed = 0
        total = len(test_cases)
        
        for description, title, expected, test_name in test_cases:
            try:
                is_valid, reason = validate_shopping_image_strict(description, title)
                
                if is_valid == expected:
                    passed += 1
                    print(f"    ✅ {test_name}: {is_valid} (attendu: {expected})")
                else:
                    print(f"    ❌ {test_name}: {is_valid} (attendu: {expected}) - {reason}")
                    
            except Exception as e:
                print(f"    ❌ {test_name}: Erreur - {e}")
        
        success = passed == total
        log_test_result(
            "Fonctions validation shopping",
            success,
            f"{passed}/{total} cas de validation corrects"
        )
        return success
    
    def test_subtype_detection(self):
        """Test 4: Tester la détection des sous-types shopping"""
        
        test_cases = [
            ("Centre Commercial Les Halles", "shopping_mall"),
            ("Passage du Havre", "covered_passage"),
            ("Rue de Rivoli - Zone Commerçante", "shopping_street"),
            ("Galeries Lafayette", "shopping_mall"),
            ("Boulevard Haussmann", "shopping_street")
        ]
        
        passed = 0
        total = len(test_cases)
        
        for title, expected_subtype in test_cases:
            try:
                detected = detect_shopping_subtype(title)
                
                if detected == expected_subtype:
                    passed += 1
                    print(f"    ✅ '{title}' → {detected}")
                else:
                    print(f"    ❌ '{title}' → {detected} (attendu: {expected_subtype})")
                    
            except Exception as e:
                print(f"    ❌ '{title}': Erreur - {e}")
        
        success = passed == total
        log_test_result(
            "Détection sous-types shopping",
            success,
            f"{passed}/{total} sous-types correctement détectés"
        )
        return success

    async def test_backend_health(self):
        """Test 5: Vérifier que le backend démarre sans erreur"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get("https://seo-migration-prod.preview.emergentagent.com/api/health")
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "healthy":
                        log_test_result(
                            "Backend santé",
                            True,
                            f"Backend healthy: {data}"
                        )
                        return True
                
                log_test_result(
                    "Backend santé",
                    False,
                    f"Status: {response.status_code}, Data: {response.text}"
                )
                return False
                
        except Exception as e:
            log_test_result(
                "Backend santé",
                False,
                f"Erreur connexion: {e}"
            )
            return False

    async def test_e2e_shopping_activities(self):
        """Test 6: Test e2e génération d'activités shopping à Paris"""
        try:
            # Payload pour générer des activités shopping à Paris
            payload = {
                "destination": "Paris, France",
                "profile": {
                    "travelers_count": 2,
                    "has_children": False,
                    "interests": ["shopping"],
                    "language": "fr",
                    "transport_mode": "walking",
                    "user_session": "test_shopping_strict_integration_001",
                    "premium_categories": ["shopping_lifestyle"],
                    "premium_subcategories": ["shopping_centers"],
                    "show_only_off_beaten_path": False
                },
                "search_type": "premium"
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://seo-migration-prod.preview.emergentagent.com/api/generate-activities",
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    activities = data.get("activities", [])
                    
                    if len(activities) >= 3:
                        # Vérifier qu'aucune activité n'a d'images de château/monument
                        forbidden_found = False
                        forbidden_images = []
                        
                        for activity in activities:
                            images = activity.get("images", [])
                            title = activity.get("title", "")
                            
                            for image_url in images:
                                # Vérifier les signaux interdits dans l'URL
                                url_lower = image_url.lower()
                                for forbidden in ['castle', 'chateau', 'palace', 'cathedral', 
                                                'monument', 'mountain', 'stadium', 'eiffel']:
                                    if forbidden in url_lower:
                                        forbidden_found = True
                                        forbidden_images.append({
                                            'activity': title,
                                            'image': image_url,
                                            'forbidden_signal': forbidden
                                        })
                        
                        if not forbidden_found:
                            log_test_result(
                                "E2E génération shopping Paris",
                                True,
                                f"{len(activities)} activités générées, aucune image interdite détectée"
                            )
                            return True
                        else:
                            log_test_result(
                                "E2E génération shopping Paris",
                                False,
                                f"Images interdites trouvées: {forbidden_images}"
                            )
                            return False
                    else:
                        log_test_result(
                            "E2E génération shopping Paris",
                            False,
                            f"Pas assez d'activités générées: {len(activities)}"
                        )
                        return False
                else:
                    log_test_result(
                        "E2E génération shopping Paris",
                        False,
                        f"Erreur API: {response.status_code} - {response.text}"
                    )
                    return False
                    
        except Exception as e:
            log_test_result(
                "E2E génération shopping Paris",
                False,
                f"Erreur: {e}"
            )
            return False


async def run_all_integration_tests():
    """Exécuter tous les tests d'intégration"""
    print("\n" + "="*80)
    print("🧪 TESTS INTÉGRATION SHOPPING STRICT V2 DANS SERVER.PY")
    print("="*80)
    
    tester = TestShoppingStrictIntegration()
    results = []
    
    # Test 1: Imports
    print("\n" + "-"*60)
    print("📦 TEST 1: Vérification des imports")
    print("-"*60)
    results.append(tester.test_imports_available())
    
    # Test 2: UnsplashService integration
    print("\n" + "-"*60)
    print("🖼️ TEST 2: Intégration UnsplashService")
    print("-"*60)
    results.append(tester.test_unsplash_service_integration())
    
    # Test 3: Validation functions
    print("\n" + "-"*60)
    print("🔒 TEST 3: Fonctions de validation shopping")
    print("-"*60)
    results.append(tester.test_shopping_validation_functions())
    
    # Test 4: Subtype detection
    print("\n" + "-"*60)
    print("🏷️ TEST 4: Détection sous-types shopping")
    print("-"*60)
    results.append(tester.test_subtype_detection())
    
    # Test 5: Backend health
    print("\n" + "-"*60)
    print("🏥 TEST 5: Santé du backend")
    print("-"*60)
    results.append(await tester.test_backend_health())
    
    # Test 6: E2E shopping activities
    print("\n" + "-"*60)
    print("🛍️ TEST 6: E2E génération activités shopping")
    print("-"*60)
    results.append(await tester.test_e2e_shopping_activities())
    
    # Résumé final
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*80)
    print(f"📊 RÉSULTAT FINAL INTÉGRATION: {passed}/{total} tests passés")
    print("="*80)
    
    if passed == total:
        print("🎉 TOUS LES TESTS D'INTÉGRATION PASSENT!")
        print("✅ Shopping Strict V2 est correctement intégré dans server.py")
        return True
    else:
        print(f"⚠️ {total - passed} test(s) d'intégration échoué(s)")
        print("❌ L'intégration Shopping Strict V2 nécessite des corrections")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_integration_tests())
    sys.exit(0 if success else 1)