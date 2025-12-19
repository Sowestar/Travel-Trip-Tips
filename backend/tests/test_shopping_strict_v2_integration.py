#!/usr/bin/env python3
"""
🧪 TESTS D'INTÉGRATION SHOPPING STRICT V2
Tests d'intégration pour le pipeline shopping strict v2 avec intelligent_image_service

Tests demandés dans la review:
1. Test d'intégration `universal_image_validation` pour shopping
2. Test routing Parc → nature  
3. Test détection sous-types
4. Vérification backend sans erreur

Auteur: Testing Agent
"""

import sys
import os
sys.path.insert(0, '/app/backend')

from strict_image_pipeline_v2 import (
    route_category_v2,
    detect_shopping_subtype,
    validate_shopping_image_strict,
    hard_context_filter_v2,
    should_use_golden_set_shopping,
    SHOPPING_REQUIRED_SIGNALS,
    SHOPPING_FORBIDDEN_SIGNALS
)

from intelligent_image_service import (
    universal_image_validation,
    route_category_from_content
)

def log_result(test_name: str, passed: bool, details: str = ""):
    """Log formaté pour résultat de test"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{status} | {test_name}")
    if details:
        print(f"       └── {details}")


# ============================================================================
# TEST 1: INTÉGRATION universal_image_validation POUR SHOPPING
# ============================================================================

def test_universal_image_validation_shopping_rejected():
    """Test cas REJETÉS pour shopping via universal_image_validation"""
    test_cases = [
        # Cas rejetés selon la review
        {
            "description": "Castle with beautiful gardens",
            "category": "shopping", 
            "title": "Centre Commercial Les Halles",
            "should_be_valid": False,
            "reason": "château interdit"
        },
        {
            "description": "Mont-Saint-Michel at sunset", 
            "category": "shopping",
            "title": "Passage du Havre",
            "should_be_valid": False,
            "reason": "monument célèbre interdit"
        },
        {
            "description": "Stadium with football field",
            "category": "shopping",
            "title": "Zone Commerçante", 
            "should_be_valid": False,
            "reason": "stade interdit"
        },
        {
            "description": "Mountain landscape with snow",
            "category": "shopping",
            "title": "Centre Commercial",
            "should_be_valid": False,
            "reason": "paysage montagne interdit"
        },
        {
            "description": "Beach with palm trees",
            "category": "shopping", 
            "title": "Mall",
            "should_be_valid": False,
            "reason": "plage interdite"
        }
    ]
    
    passed = 0
    for case in test_cases:
        image = {"description": case["description"]}
        is_valid, penalty, reason = universal_image_validation(
            image, case["category"], case["title"]
        )
        
        if is_valid == case["should_be_valid"]:
            passed += 1
        else:
            print(f"    ⚠️ '{case['description'][:40]}...' → got {is_valid}, expected {case['should_be_valid']}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST1a: universal_image_validation - Cas REJETÉS shopping",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas correctement rejetés"
    )
    return passed == len(test_cases)


def test_universal_image_validation_shopping_accepted():
    """Test cas ACCEPTÉS pour shopping via universal_image_validation"""
    test_cases = [
        # Cas acceptés selon la review
        {
            "description": "Shopping mall interior with storefronts",
            "category": "shopping",
            "title": "Centre Commercial",
            "should_be_valid": True,
            "reason": "mall interior valide"
        },
        {
            "description": "Covered passage with shop windows", 
            "category": "shopping",
            "title": "Passage du Havre",
            "should_be_valid": True,
            "reason": "passage couvert valide"
        },
        {
            "description": "Street with boutiques and retail signage",
            "category": "shopping",
            "title": "Rue de Rivoli",
            "should_be_valid": True,
            "reason": "rue commerçante valide"
        }
    ]
    
    passed = 0
    for case in test_cases:
        image = {"description": case["description"]}
        is_valid, penalty, reason = universal_image_validation(
            image, case["category"], case["title"]
        )
        
        if is_valid == case["should_be_valid"]:
            passed += 1
        else:
            print(f"    ⚠️ '{case['description'][:40]}...' → got {is_valid}, expected {case['should_be_valid']}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST1b: universal_image_validation - Cas ACCEPTÉS shopping",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas correctement acceptés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 2: ROUTING PARC → NATURE
# ============================================================================

def test_parc_routing_integration():
    """Test routing Parc → nature via route_category_v2"""
    test_cases = [
        {
            "title": "Parc des Buttes-Chaumont",
            "original_category": "shopping",
            "expected_category": "nature",
            "description": "Parc urbain avec lac"
        },
        {
            "title": "Jardin du Luxembourg", 
            "original_category": "shopping",
            "expected_category": "nature",
            "description": "Jardin historique"
        }
    ]
    
    passed = 0
    for case in test_cases:
        routed = route_category_v2(
            case["title"], 
            case["description"], 
            case["original_category"]
        )
        
        if routed == case["expected_category"]:
            passed += 1
        else:
            print(f"    ⚠️ '{case['title']}' → got '{routed}', expected '{case['expected_category']}'")
    
    log_result(
        "TEST2: Routing Parc → nature",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} parcs correctement routés vers nature"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 3: DÉTECTION SOUS-TYPES
# ============================================================================

def test_shopping_subtype_detection_integration():
    """Test détection sous-types shopping"""
    test_cases = [
        {
            "title": "Centre Commercial Les Halles",
            "expected_subtype": "shopping_mall"
        },
        {
            "title": "Passage du Havre", 
            "expected_subtype": "covered_passage"
        },
        {
            "title": "Rue de Rivoli - Zone Commerçante",
            "expected_subtype": "shopping_street"
        }
    ]
    
    passed = 0
    for case in test_cases:
        detected = detect_shopping_subtype(case["title"])
        
        if detected == case["expected_subtype"]:
            passed += 1
        else:
            print(f"    ⚠️ '{case['title']}' → got '{detected}', expected '{case['expected_subtype']}'")
    
    log_result(
        "TEST3: Détection sous-types shopping",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} sous-types correctement détectés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 4: VÉRIFICATION BACKEND SANS ERREUR
# ============================================================================

def test_backend_imports():
    """Test que tous les imports backend fonctionnent sans erreur"""
    try:
        # Test imports principaux
        from strict_image_pipeline_v2 import (
            route_category_v2,
            detect_shopping_subtype, 
            validate_shopping_image_strict
        )
        
        from intelligent_image_service import (
            universal_image_validation,
            search_best_image
        )
        
        # Test que les fonctions sont callables
        assert callable(route_category_v2)
        assert callable(detect_shopping_subtype)
        assert callable(validate_shopping_image_strict)
        assert callable(universal_image_validation)
        
        log_result(
            "TEST4a: Imports backend sans erreur",
            True,
            "Tous les imports et fonctions accessibles"
        )
        return True
        
    except Exception as e:
        log_result(
            "TEST4a: Imports backend sans erreur", 
            False,
            f"Erreur import: {e}"
        )
        return False


def test_backend_supervisor_status():
    """Test que le backend supervisor fonctionne"""
    try:
        import subprocess
        result = subprocess.run(
            ["sudo", "supervisorctl", "status", "backend"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        is_running = "RUNNING" in result.stdout
        
        log_result(
            "TEST4b: Backend supervisor status",
            is_running,
            f"Status: {result.stdout.strip()}" if result.stdout else "Pas de sortie"
        )
        return is_running
        
    except Exception as e:
        log_result(
            "TEST4b: Backend supervisor status",
            False, 
            f"Erreur vérification: {e}"
        )
        return False


# ============================================================================
# TEST 5: INTÉGRATION COMPLÈTE PIPELINE
# ============================================================================

def test_complete_pipeline_integration():
    """Test du pipeline complet avec cas réels"""
    test_cases = [
        {
            "title": "Centre Commercial Les Halles",
            "description": "Shopping mall interior with storefronts",
            "original_category": "shopping",
            "expected_valid": True,
            "expected_routed_category": "shopping"
        },
        {
            "title": "Parc des Buttes-Chaumont", 
            "description": "Park with lake and trees",
            "original_category": "shopping",
            "expected_valid": True,  # Valide après routing vers nature
            "expected_routed_category": "nature"
        },
        {
            "title": "Passage du Havre",
            "description": "Mont-Saint-Michel at sunset", 
            "original_category": "shopping",
            "expected_valid": False,  # Monument interdit
            "expected_routed_category": "shopping"
        }
    ]
    
    passed = 0
    for case in test_cases:
        # Test routing
        routed_category = route_category_v2(
            case["title"],
            case["description"], 
            case["original_category"]
        )
        
        # Test validation
        image = {"description": case["description"]}
        is_valid, penalty, reason = universal_image_validation(
            image, routed_category, case["title"]
        )
        
        routing_ok = routed_category == case["expected_routed_category"]
        validation_ok = is_valid == case["expected_valid"]
        
        if routing_ok and validation_ok:
            passed += 1
        else:
            print(f"    ⚠️ '{case['title']}':")
            print(f"       Routing: got '{routed_category}', expected '{case['expected_routed_category']}'")
            print(f"       Validation: got {is_valid}, expected {case['expected_valid']}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST5: Pipeline complet intégration",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas pipeline complet OK"
    )
    return passed == len(test_cases)


# ============================================================================
# MAIN
# ============================================================================

def run_integration_tests():
    """Exécute tous les tests d'intégration"""
    print("\n" + "="*70)
    print("🧪 TESTS D'INTÉGRATION SHOPPING STRICT V2")
    print("="*70)
    
    results = []
    
    # Test 1: universal_image_validation pour shopping
    print("\n" + "-"*50)
    print("🛒 TEST 1: universal_image_validation pour shopping")
    print("-"*50)
    results.append(test_universal_image_validation_shopping_rejected())
    results.append(test_universal_image_validation_shopping_accepted())
    
    # Test 2: Routing Parc → nature
    print("\n" + "-"*50)
    print("🌳 TEST 2: Routing Parc → nature")
    print("-"*50)
    results.append(test_parc_routing_integration())
    
    # Test 3: Détection sous-types
    print("\n" + "-"*50)
    print("🏷️ TEST 3: Détection sous-types")
    print("-"*50)
    results.append(test_shopping_subtype_detection_integration())
    
    # Test 4: Backend sans erreur
    print("\n" + "-"*50)
    print("⚙️ TEST 4: Backend sans erreur")
    print("-"*50)
    results.append(test_backend_imports())
    results.append(test_backend_supervisor_status())
    
    # Test 5: Pipeline complet
    print("\n" + "-"*50)
    print("🔄 TEST 5: Pipeline complet")
    print("-"*50)
    results.append(test_complete_pipeline_integration())
    
    # Résumé
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*70)
    print(f"📊 RÉSULTAT INTÉGRATION: {passed}/{total} tests passés")
    print("="*70)
    
    if passed == total:
        print("🎉 TOUS LES TESTS D'INTÉGRATION PASSENT!")
        return True
    else:
        print(f"⚠️ {total - passed} test(s) d'intégration échoué(s)")
        return False


if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)