#!/usr/bin/env python3
"""
🧪 TESTS SHOPPING STRICT V2

Tests pour les 6 correctifs shopping :
1. Signaux requis obligatoires (vitrine, enseigne, mall)
2. Contradiction guard (monuments, stades, paysages)
3. Sous-types shopping (mall, passage, street)
4. Golden Set prioritaire
5. Fix Parc → nature (pas shopping)
6. Tests spécifiques captures utilisateur

Résultat attendu : 0 image "monument/paysage/stade" en shopping
"""

import sys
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


def log_result(test_name: str, passed: bool, details: str = ""):
    """Log formaté pour résultat de test"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{status} | {test_name}")
    if details:
        print(f"       └── {details}")


# ============================================================================
# TEST 1: SIGNAUX REQUIS OBLIGATOIRES
# ============================================================================

def test_required_signals_present():
    """Image avec vitrine/enseigne → ACCEPTÉ"""
    test_cases = [
        ("Mall interior with storefronts and retail stores", True, "mall interior"),
        ("Shopping arcade with shop windows and displays", True, "shop windows"),
        ("Street with boutiques and retail signage", True, "boutiques"),
        ("Covered passage with vitrines", True, "vitrines"),
    ]
    
    passed = 0
    for desc, expected, signal in test_cases:
        is_valid, reason = validate_shopping_image_strict(desc, "Centre Commercial")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
    
    log_result(
        "TEST1a: Signaux requis présents → ACCEPTÉ",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas passés"
    )
    return passed == len(test_cases)


def test_required_signals_missing():
    """Image SANS preuve commerciale → REJETÉ"""
    test_cases = [
        ("Beautiful architecture building facade", False, "architecture sans commerce"),
        ("Urban street scene with people walking", False, "scène urbaine sans commerce"),
        ("Modern glass building exterior", False, "bâtiment sans commerce"),
        ("City view with buildings", False, "vue ville sans commerce"),
        ("Bicycle parked on street", False, "vélo pas shopping"),
        ("Downtown plaza with fountain", False, "place publique sans commerce"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_shopping_image_strict(desc, "Centre Commercial")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected} ({reason_test})")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST1b: Architecture/urbain sans commerce → REJETÉ",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas correctement rejetés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 2: CONTRADICTION GUARD
# ============================================================================

def test_contradiction_guard_monuments():
    """Monuments/châteaux en shopping → REJETÉ"""
    test_cases = [
        ("Castle with beautiful gardens", "castle"),
        ("Mont-Saint-Michel at sunset", "mont-saint-michel"),
        ("Cathedral interior with stained glass", "cathedral"),
        ("Palace gardens with fountains", "palace"),
        ("Taj Mahal reflection in water", "taj mahal"),
        ("Pyramids of Giza at dusk", "pyramids"),
    ]
    
    passed = 0
    for desc, forbidden_signal in test_cases:
        is_valid, reason = validate_shopping_image_strict(desc, "Centre Commercial Les Halles")
        if not is_valid and forbidden_signal.lower() in reason.lower():
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' should be REJECTED for '{forbidden_signal}'")
    
    log_result(
        "TEST2a: Monuments/châteaux → REJETÉ",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} monuments correctement rejetés"
    )
    return passed == len(test_cases)


def test_contradiction_guard_nature():
    """Paysages naturels en shopping → REJETÉ"""
    test_cases = [
        ("Mountain landscape with snow", "mountain"),
        ("Beach with palm trees", "beach"),
        ("Forest trail in autumn", "forest"),
        ("Desert dunes at sunrise", "desert"),
        ("Lake reflection of mountains", "lake"),
    ]
    
    passed = 0
    for desc, forbidden_signal in test_cases:
        is_valid, reason = validate_shopping_image_strict(desc, "Centre Commercial")
        if not is_valid:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' should be REJECTED")
    
    log_result(
        "TEST2b: Paysages naturels → REJETÉ",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} paysages correctement rejetés"
    )
    return passed == len(test_cases)


def test_contradiction_guard_stades():
    """Stades/terrains en shopping → REJETÉ"""
    test_cases = [
        ("Stadium with crowd cheering", "stadium"),
        ("Football field with players", "football field"),
        ("Arena concert at night", "arena"),
    ]
    
    passed = 0
    for desc, forbidden_signal in test_cases:
        is_valid, reason = validate_shopping_image_strict(desc, "Centre Commercial")
        if not is_valid:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' should be REJECTED")
    
    log_result(
        "TEST2c: Stades/terrains → REJETÉ",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} stades correctement rejetés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 3: SOUS-TYPES SHOPPING
# ============================================================================

def test_shopping_subtype_detection():
    """Détection correcte des sous-types"""
    test_cases = [
        ("Centre Commercial Les Halles", "shopping_mall"),
        ("Centre Commercial Val d'Europe", "shopping_mall"),
        ("Galeries Lafayette", "shopping_mall"),
        ("Passage du Havre", "covered_passage"),
        ("Passage des Panoramas", "covered_passage"),
        ("Galerie Marchande Saint-Lazare", "covered_passage"),
        ("Rue de Rivoli - Zone Commerçante", "shopping_street"),
        ("Avenue des Champs-Élysées", "shopping_street"),
        ("Boulevard Haussmann", "shopping_street"),
    ]
    
    passed = 0
    for title, expected_subtype in test_cases:
        detected = detect_shopping_subtype(title)
        if detected == expected_subtype:
            passed += 1
        else:
            print(f"    ⚠️ '{title}' → got '{detected}', expected '{expected_subtype}'")
    
    log_result(
        "TEST3: Détection sous-types shopping",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} sous-types correctement détectés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 4: GOLDEN SET PRIORITAIRE
# ============================================================================

def test_golden_set_priority():
    """Golden Set prioritaire si score < 85 ou pas de preuve"""
    test_cases = [
        # (score, subtype, has_visual_proof, expected_golden)
        (70, "shopping_mall", True, True),    # Score bas → Golden
        (80, "shopping_mall", False, True),   # Pas de preuve → Golden
        (90, "shopping_mall", True, False),   # Score haut + preuve → pas Golden
        (75, "covered_passage", True, True),  # Passage score bas → Golden
        (85, "shopping_street", True, False), # Street score OK → pas Golden
    ]
    
    passed = 0
    for score, subtype, has_proof, expected_golden in test_cases:
        result = should_use_golden_set_shopping(score, subtype, has_proof)
        if result == expected_golden:
            passed += 1
        else:
            print(f"    ⚠️ score={score}, subtype={subtype} → got {result}, expected {expected_golden}")
    
    log_result(
        "TEST4: Golden Set prioritaire",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} décisions Golden Set correctes"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 5: FIX PARC → NATURE (pas shopping)
# ============================================================================

def test_parc_routing():
    """Parc ne doit jamais être taggé shopping"""
    test_cases = [
        ("Parc des Buttes-Chaumont", "shopping", "nature"),
        ("Parc Monceau", "shopping_mall", "nature"),
        ("Jardin du Luxembourg", "shopping", "nature"),
        ("Bois de Vincennes", "shopping", "nature"),
        ("Square des Batignolles", "shopping", "nature"),
    ]
    
    passed = 0
    for title, original_cat, expected_cat in test_cases:
        routed = route_category_v2(title, "", original_cat)
        if routed == expected_cat:
            passed += 1
        else:
            print(f"    ⚠️ '{title}' → got '{routed}', expected '{expected_cat}'")
    
    log_result(
        "TEST5: Parc → nature (pas shopping)",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} parcs correctement routés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 6: CAS RÉELS DE LA CAPTURE UTILISATEUR
# ============================================================================

def test_real_cases_from_screenshot():
    """Tests basés sur les erreurs vues dans la capture"""
    test_cases = [
        # (title, image_description, should_be_valid)
        
        # Centre Commercial Les Halles → château/parc ❌
        ("Centre Commercial Les Halles", 
         "Castle with beautiful gardens and autumn trees", 
         False),
        
        # Passage du Havre → Mont-Saint-Michel ❌
        ("Passage du Havre",
         "Mont-Saint-Michel silhouette at sunset with reflection",
         False),
        
        # Parc des Buttes-Chaumont → stade PSG ❌
        ("Parc des Buttes-Chaumont",
         "Stadium with Ici c'est Paris sign and empty seats",
         False),
        
        # Cas valides
        ("Centre Commercial Les Halles",
         "Shopping mall interior with storefronts and retail stores",
         True),
        
        ("Passage du Havre",
         "Covered passage with glass roof and shop windows",
         True),
    ]
    
    passed = 0
    for title, desc, expected in test_cases:
        # Router la catégorie d'abord
        if "parc" in title.lower():
            # Le parc ne devrait pas être validé comme shopping
            routed = route_category_v2(title, "", "shopping")
            if routed == "nature":
                if not expected:  # On s'attendait à un rejet
                    passed += 1
                    continue
        
        # Pour les autres, valider comme shopping
        is_valid, reason = validate_shopping_image_strict(desc, title)
        
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{title}' + '{desc[:30]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST6: Cas réels de la capture",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas réels correctement traités"
    )
    return passed == len(test_cases)


# ============================================================================
# MAIN
# ============================================================================

def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*70)
    print("🧪 TESTS SHOPPING STRICT V2 - Validation complète")
    print("="*70)
    
    results = []
    
    # Test 1: Signaux requis
    print("\n" + "-"*50)
    print("📦 TEST 1: Signaux requis obligatoires")
    print("-"*50)
    results.append(test_required_signals_present())
    results.append(test_required_signals_missing())
    
    # Test 2: Contradiction guard
    print("\n" + "-"*50)
    print("🚫 TEST 2: Contradiction Guard")
    print("-"*50)
    results.append(test_contradiction_guard_monuments())
    results.append(test_contradiction_guard_nature())
    results.append(test_contradiction_guard_stades())
    
    # Test 3: Sous-types
    print("\n" + "-"*50)
    print("🏷️ TEST 3: Sous-types Shopping")
    print("-"*50)
    results.append(test_shopping_subtype_detection())
    
    # Test 4: Golden Set
    print("\n" + "-"*50)
    print("🏆 TEST 4: Golden Set Prioritaire")
    print("-"*50)
    results.append(test_golden_set_priority())
    
    # Test 5: Parc routing
    print("\n" + "-"*50)
    print("🌳 TEST 5: Parc → Nature")
    print("-"*50)
    results.append(test_parc_routing())
    
    # Test 6: Cas réels
    print("\n" + "-"*50)
    print("📸 TEST 6: Cas réels de la capture")
    print("-"*50)
    results.append(test_real_cases_from_screenshot())
    
    # Résumé
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*70)
    print(f"📊 RÉSULTAT FINAL: {passed}/{total} tests passés")
    print("="*70)
    
    if passed == total:
        print("🎉 TOUS LES TESTS PASSENT!")
        return True
    else:
        print(f"⚠️ {total - passed} test(s) échoué(s)")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
