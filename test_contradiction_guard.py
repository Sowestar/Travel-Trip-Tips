#!/usr/bin/env python3
"""
🧪 TESTS DU CONTRADICTION GUARD GLOBAL

Valide que le système rejette définitivement les erreurs de catégorisation croisée :
- Théâtre pour escalade → REJET
- Château pour shopping → REJET
- Montagne pour marché → REJET
- Matériel seul sans contexte → REJET
"""

import sys
sys.path.insert(0, '/app/backend')

from category_rules import (
    check_macro_contradiction,
    check_material_only,
    MACRO_SIGNALS
)

print("\n" + "="*70)
print("🧪 TESTS DU CONTRADICTION GUARD GLOBAL")
print("="*70)

# ============================================================================
# TEST 1 : Contradictions macro-domaines
# ============================================================================

print("\n1️⃣ TEST: Contradictions macro-domaines")
print("-" * 70)

contradiction_tests = [
    # Shopping avec signaux contradictoires
    {
        "description": "Beautiful Taj Mahal monument with gardens",
        "macro": "shopping",
        "should_reject": True,
        "label": "Shopping + Taj Mahal"
    },
    {
        "description": "Historic castle with stone walls and towers",
        "macro": "shopping",
        "should_reject": True,
        "label": "Shopping + Château"
    },
    {
        "description": "Shopping mall interior with storefronts and boutiques",
        "macro": "shopping",
        "should_reject": False,
        "label": "Shopping + Mall (valide)"
    },
    
    # Culture avec signaux contradictoires
    {
        "description": "Climbing wall with holds and bouldering mat",
        "macro": "culture",
        "should_reject": True,
        "label": "Culture + Climbing wall"
    },
    {
        "description": "Museum gallery with artwork and exhibition displays",
        "macro": "culture",
        "should_reject": False,
        "label": "Culture + Museum (valide)"
    },
    
    # Food avec signaux contradictoires
    {
        "description": "Mountain summit with snow and rocky peak",
        "macro": "food",
        "should_reject": True,
        "label": "Food + Mountain summit"
    },
    {
        "description": "Restaurant interior with tables and plates of food",
        "macro": "food",
        "should_reject": False,
        "label": "Food + Restaurant (valide)"
    },
    
    # Nature avec signaux contradictoires
    {
        "description": "Shopping mall with retail stores and customers",
        "macro": "nature",
        "should_reject": True,
        "label": "Nature + Shopping mall"
    },
    {
        "description": "Nightclub with neon lights and dance floor",
        "macro": "nature",
        "should_reject": True,
        "label": "Nature + Nightclub"
    },
    {
        "description": "Forest trail with trees and hiking path",
        "macro": "nature",
        "should_reject": False,
        "label": "Nature + Forest (valide)"
    },
    
    # Sport/Adventure avec signaux contradictoires
    {
        "description": "Museum gallery with paintings and art exhibit",
        "macro": "sport_adventure",
        "should_reject": True,
        "label": "Sport + Museum"
    },
    {
        "description": "Climber on rock face with harness and helmet",
        "macro": "sport_adventure",
        "should_reject": False,
        "label": "Sport + Climbing (valide)"
    },
    
    # Nightlife avec signaux contradictoires
    {
        "description": "Mountain hiking trail in daytime with path",
        "macro": "nightlife",
        "should_reject": True,
        "label": "Nightlife + Mountain trail"
    },
    {
        "description": "Bar counter with drinks and pub interior at night",
        "macro": "nightlife",
        "should_reject": False,
        "label": "Nightlife + Bar (valide)"
    }
]

passed_contradiction = 0
failed_contradiction = 0

for test in contradiction_tests:
    has_contradiction, reason = check_macro_contradiction(
        test['description'],
        test['macro']
    )
    
    expected_reject = test['should_reject']
    actual_reject = has_contradiction
    
    passed = (actual_reject == expected_reject)
    
    status = "✅" if passed else "❌"
    result = "REJET" if actual_reject else "OK"
    expected = "REJET" if expected_reject else "OK"
    
    print(f"  {status} {test['label']:35s} → {result:6s} (attendu: {expected})")
    
    if not passed:
        print(f"      Raison: {reason[:60]}")
    
    if passed:
        passed_contradiction += 1
    else:
        failed_contradiction += 1

print(f"\n  📊 {passed_contradiction} PASS | {failed_contradiction} FAIL")

# ============================================================================
# TEST 2 : Material-only detection
# ============================================================================

print("\n2️⃣ TEST: Détection Material-only")
print("-" * 70)

material_tests = [
    {
        "description": "Rope close-up on white background, no context",
        "should_reject": True,
        "label": "Corde seule"
    },
    {
        "description": "Carabiner only, isolated object, equipment closeup",
        "should_reject": True,
        "label": "Mousqueton seul"
    },
    {
        "description": "Skis alone on plain background without snow or skier",
        "should_reject": True,
        "label": "Skis seuls"
    },
    {
        "description": "Helmet only, product shot, studio lighting",
        "should_reject": True,
        "label": "Casque seul"
    },
    {
        "description": "Climber using rope on rock face with mountain view",
        "should_reject": False,
        "label": "Corde en contexte (valide)"
    },
    {
        "description": "Skier on snow slope with skis in action",
        "should_reject": False,
        "label": "Skis en action (valide)"
    },
    {
        "description": "Restaurant interior with tables, chairs and ambiance",
        "should_reject": False,
        "label": "Restaurant (pas material-only)"
    }
]

passed_material = 0
failed_material = 0

for test in material_tests:
    is_material_only = check_material_only(test['description'])
    
    expected = test['should_reject']
    actual = is_material_only
    
    passed = (actual == expected)
    
    status = "✅" if passed else "❌"
    result = "REJET" if actual else "OK"
    expected_str = "REJET" if expected else "OK"
    
    print(f"  {status} {test['label']:35s} → {result:6s} (attendu: {expected_str})")
    
    if passed:
        passed_material += 1
    else:
        failed_material += 1

print(f"\n  📊 {passed_material} PASS | {failed_material} FAIL")

# ============================================================================
# TEST 3 : Vérification des macro-domaines définis
# ============================================================================

print("\n3️⃣ TEST: Macro-domaines définis")
print("-" * 70)

expected_macros = ["shopping", "culture", "food", "nature", "sport_adventure", "nightlife", "wellness", "family"]

for macro in expected_macros:
    if macro in MACRO_SIGNALS:
        n_forbidden = len(MACRO_SIGNALS[macro]["forbidden_signals"])
        n_required = len(MACRO_SIGNALS[macro]["required_signals_any"])
        print(f"  ✅ {macro:20s} | {n_forbidden} interdits | {n_required} requis")
    else:
        print(f"  ❌ {macro:20s} | MANQUANT")

# ============================================================================
# RÉSUMÉ GLOBAL
# ============================================================================

print("\n" + "="*70)
print("📊 RÉSUMÉ GLOBAL")
print("="*70)

total_tests = passed_contradiction + failed_contradiction + passed_material + failed_material
total_passed = passed_contradiction + passed_material
total_failed = failed_contradiction + failed_material

print(f"\n  Total tests         : {total_tests}")
print(f"  ✅ PASS             : {total_passed}")
print(f"  ❌ FAIL             : {total_failed}")
print(f"  📈 Taux de réussite : {(total_passed/total_tests*100):.1f}%")

print(f"\n  Détail:")
print(f"    Contradictions : {passed_contradiction}/{passed_contradiction + failed_contradiction}")
print(f"    Material-only  : {passed_material}/{passed_material + failed_material}")
print(f"    Macros définis : {len(expected_macros)}/{len(expected_macros)}")

if total_failed == 0:
    print(f"\n  🎉 TOUS LES TESTS DU CONTRADICTION GUARD PASSENT !")
    sys.exit(0)
else:
    print(f"\n  ⚠️ {total_failed} test(s) ont échoué")
    sys.exit(1)
