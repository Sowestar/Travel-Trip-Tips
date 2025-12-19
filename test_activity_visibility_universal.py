#!/usr/bin/env python3
"""
🧪 TESTS VALIDATION UNIVERSELLE - Activité Observable

Tests pour la règle bloquante universelle :
Une image est valide UNIQUEMENT si l'activité décrite est DIRECTEMENT OBSERVABLE.
"""

import sys
sys.path.insert(0, '/app/backend')

from activity_visibility_validator import (
    detect_activity_from_title,
    validate_activity_visibility,
    ACTIVITY_VISUAL_REQUIREMENTS
)


def log_result(test_name: str, passed: bool, details: str = ""):
    """Log formaté pour résultat de test"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{status} | {test_name}")
    if details:
        print(f"       └── {details}")


# ============================================================================
# TEST 1: DÉTECTION D'ACTIVITÉ
# ============================================================================

def test_activity_detection():
    """Test détection d'activité à partir du titre"""
    test_cases = [
        ("Marché de Jaffa - étals colorés", "market"),
        ("Port de Jaffa - souvenirs marins", "port"),  # port détecté avant shopping
        ("Galeries d'art de Jaffa - créativité locale", "gallery"),
        ("La vieille ville de Jaffa - boutiques uniques", "old_town"),
        ("Centre Commercial Rosny 2", "mall"),
        ("Café de Jaffa - pause gourmande", "restaurant"),
        ("Musée d'histoire locale", "museum"),
        ("Rue Yefet - boutiques artisanales", "shopping"),  # artisanales → shopping
        # Nouvelles catégories transactionnelles
        ("Levi Eshkol - produits locaux", "local_products"),
        ("Wadi Nisnas - culture et commerce", "commerce"),
        ("Haifa Educators Plaza - artisans et saveurs", "artisans"),  # " artisans " avec espaces
    ]
    
    passed = 0
    for title, expected in test_cases:
        detected = detect_activity_from_title(title)
        if detected == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{title}' → got '{detected}', expected '{expected}'")
    
    log_result(
        "TEST1: Détection d'activité",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} activités correctement détectées"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 2: VALIDATION MARCHÉ (cas de la capture)
# ============================================================================

def test_market_validation():
    """Test validation marché - doit rejeter neige/paysage"""
    test_cases = [
        # (description, expected_valid, reason)
        ("Snow landscape winter scene", False, "neige - pas d'étals"),
        ("Mountain view with snow", False, "paysage hivernal"),
        ("Empty street view", False, "rue vide"),
        ("Market stall with fresh produce and fruits", True, "étals avec produits"),
        ("Vendor selling vegetables at market", True, "vendeur avec légumes"),
        ("Food market with customers shopping", True, "marché avec clients"),
        ("Colorful market stalls with merchandise", True, "étals colorés"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_activity_visibility(desc, "Marché de Jaffa - étals colorés")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST2: Validation marché",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas marché correctement validés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 3: VALIDATION PORT (cas de la capture)
# ============================================================================

def test_port_validation():
    """Test validation port - doit rejeter vue aérienne seule"""
    test_cases = [
        ("Aerial view of coastline", False, "vue aérienne seule"),
        ("Sunset over the sea", False, "coucher de soleil seul"),
        ("Landscape panorama of the coast", False, "paysage seul"),
        ("Fishing boats at the dock with fishermen", True, "bateaux avec pêcheurs"),
        ("Harbor with yachts and marina", True, "port avec yachts"),
        ("Boat moored at the pier", True, "bateau au quai"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_activity_visibility(desc, "Port de Jaffa - souvenirs marins")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST3: Validation port",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas port correctement validés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 4: VALIDATION GALERIE D'ART (cas de la capture)
# ============================================================================

def test_gallery_validation():
    """Test validation galerie - doit rejeter Pyramide du Louvre"""
    test_cases = [
        ("Louvre pyramid at night", False, "pyramide externe, pas galerie"),
        ("Exterior of museum building", False, "extérieur seul"),
        ("Building facade architecture", False, "façade seule"),
        ("Gallery interior with paintings on wall", True, "intérieur avec tableaux"),
        ("Art exhibition with sculptures", True, "exposition avec sculptures"),
        ("Visitors viewing artwork in gallery", True, "visiteurs regardant œuvres"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_activity_visibility(desc, "Galeries d'art de Jaffa - créativité locale")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST4: Validation galerie d'art",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas galerie correctement validés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 5: VALIDATION VIEILLE VILLE (cas de la capture)
# ============================================================================

def test_old_town_validation():
    """Test validation vieille ville - doit rejeter contenu inapproprié"""
    test_cases = [
        ("Inappropriate adult content", False, "contenu inapproprié"),
        ("Modern skyscraper building", False, "bâtiment moderne"),
        ("Old cobblestone streets with historic buildings", True, "rues pavées historiques"),
        ("Narrow alley with old facades and local shops", True, "ruelle avec boutiques"),
        ("Historic archway in old town", True, "arcade historique"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_activity_visibility(desc, "La vieille ville de Jaffa - boutiques uniques")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST5: Validation vieille ville",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas vieille ville correctement validés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 6: VALIDATION SHOPPING
# ============================================================================

def test_shopping_validation():
    """Test validation shopping général"""
    test_cases = [
        ("Empty landscape view", False, "paysage vide"),
        ("Monument statue in park", False, "monument/statue"),
        ("Beach with palm trees", False, "plage"),
        ("Shop window with products display", True, "vitrine avec produits"),
        ("Store interior with shelves and merchandise", True, "intérieur avec rayons"),
        ("Customer shopping with bags", True, "client avec sacs"),
    ]
    
    passed = 0
    for desc, expected, reason_test in test_cases:
        is_valid, reason = validate_activity_visibility(desc, "Rue Yefet - boutiques artisanales")
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{desc[:40]}...' → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST6: Validation shopping",
        passed == len(test_cases),
        f"{passed}/{len(test_cases)} cas shopping correctement validés"
    )
    return passed == len(test_cases)


# ============================================================================
# TEST 7: CAS RÉELS DE LA CAPTURE UTILISATEUR
# ============================================================================

def test_real_capture_cases():
    """Test des cas réels de la capture utilisateur"""
    test_cases = [
        # Les 4 erreurs visibles sur la capture précédente
        ("Marché de Jaffa - étals colorés", "Snow landscape winter mountains", False),
        ("Port de Jaffa - souvenirs marins", "Aerial view of coastline sunset panorama", False),
        ("Galeries d'art de Jaffa - créativité locale", "Louvre pyramid glass architecture night", False),
        ("La vieille ville de Jaffa - boutiques uniques", "Inappropriate adult model posing", False),
        
        # Nouvelles erreurs de la capture Haifa
        ("Levi Eshkol - produits locaux", "Bahai gardens terraced garden landscape panorama", False),
        ("Wadi Nisnas - culture et commerce", "Aerial view cityscape panoramic urban landscape", False),
        ("Haifa Educators Plaza - artisans et saveurs", "Mosaic floor pattern tile decoration", False),
        
        # Cas qui devraient être acceptés
        ("Marché de Jaffa - étals colorés", "Market stall with colorful fruits and vegetables vendor", True),
        ("Port de Jaffa - souvenirs marins", "Fishing boat at dock with souvenirs shop nearby", True),
        ("Galeries d'art de Jaffa", "Gallery interior with local artwork paintings exhibition", True),
        ("Levi Eshkol - produits locaux", "Local products vendor stall with goods and customers", True),
        ("Wadi Nisnas - culture et commerce", "Shop interior with merchandise and seller", True),
        ("Haifa Educators Plaza - artisans", "Artisan craftsman working in workshop with handmade products", True),
    ]
    
    passed = 0
    for title, desc, expected in test_cases:
        is_valid, reason = validate_activity_visibility(desc, title)
        if is_valid == expected:
            passed += 1
        else:
            print(f"    ⚠️ '{title[:30]}...' + '{desc[:30]}...'")
            print(f"       → got {is_valid}, expected {expected}")
            print(f"       Reason: {reason}")
    
    log_result(
        "TEST7: Cas réels de la capture",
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
    print("🧪 TESTS VALIDATION UNIVERSELLE - Activité Observable")
    print("="*70)
    
    results = []
    
    # Test 1: Détection d'activité
    print("\n" + "-"*50)
    print("🔍 TEST 1: Détection d'activité")
    print("-"*50)
    results.append(test_activity_detection())
    
    # Test 2: Marché
    print("\n" + "-"*50)
    print("🏪 TEST 2: Validation marché")
    print("-"*50)
    results.append(test_market_validation())
    
    # Test 3: Port
    print("\n" + "-"*50)
    print("⚓ TEST 3: Validation port")
    print("-"*50)
    results.append(test_port_validation())
    
    # Test 4: Galerie
    print("\n" + "-"*50)
    print("🎨 TEST 4: Validation galerie d'art")
    print("-"*50)
    results.append(test_gallery_validation())
    
    # Test 5: Vieille ville
    print("\n" + "-"*50)
    print("🏛️ TEST 5: Validation vieille ville")
    print("-"*50)
    results.append(test_old_town_validation())
    
    # Test 6: Shopping
    print("\n" + "-"*50)
    print("🛍️ TEST 6: Validation shopping")
    print("-"*50)
    results.append(test_shopping_validation())
    
    # Test 7: Cas réels
    print("\n" + "-"*50)
    print("📸 TEST 7: Cas réels de la capture")
    print("-"*50)
    results.append(test_real_capture_cases())
    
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
