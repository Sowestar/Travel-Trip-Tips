#!/usr/bin/env python3
"""
🧪 Tests des garde-fous qualitatifs supplémentaires

1. Sub_visual_types (léger filtrage additionnel)
2. Règle "sujet dominant" (rejeter si humains/animaux/machines >40%)
3. Soft override Golden Set (score 70-80 → préférer Golden Set)
"""

import sys
sys.path.insert(0, '/app/backend')

from category_rules import (
    get_category_rule,
    check_dominant_subjects,
    validate_image_for_category
)
from golden_set_manager import has_golden_set

print("\n" + "="*70)
print("🧪 TESTS DES GARDE-FOUS QUALITATIFS")
print("="*70)

# ============================================================================
# TEST 1 : Sub_visual_types présents
# ============================================================================

print("\n1️⃣ TEST: Sub_visual_types")
print("-" * 70)

nature_rule = get_category_rule("nature")
plage_rule = get_category_rule("plage")
shopping_rule = get_category_rule("shopping")

if nature_rule and nature_rule.sub_visual_types:
    print(f"✅ Nature a {len(nature_rule.sub_visual_types)} sub_visual_types:")
    for svt in nature_rule.sub_visual_types:
        print(f"   - {svt}")
else:
    print(f"❌ Nature n'a pas de sub_visual_types")

if plage_rule and plage_rule.sub_visual_types:
    print(f"✅ Plage a {len(plage_rule.sub_visual_types)} sub_visual_types:")
    for svt in plage_rule.sub_visual_types:
        print(f"   - {svt}")
else:
    print(f"❌ Plage n'a pas de sub_visual_types")

if shopping_rule and not shopping_rule.sub_visual_types:
    print(f"✅ Shopping n'a pas de sub_visual_types (attendu)")
else:
    print(f"⚠️ Shopping a des sub_visual_types (inattendu)")

# ============================================================================
# TEST 2 : Détection de sujets dominants
# ============================================================================

print("\n2️⃣ TEST: Détection de sujets dominants")
print("-" * 70)

test_cases_dominant = [
    {
        "description": "Beautiful park with trees and walking paths",
        "expected": False,
        "label": "Parc calme (pas dominant)"
    },
    {
        "description": "Park with crowd of people in foreground enjoying picnic",
        "expected": True,
        "label": "Parc avec foule au premier plan"
    },
    {
        "description": "Beach panorama with sea and sand",
        "expected": False,
        "label": "Plage panoramique (pas dominant)"
    },
    {
        "description": "Beach with many people crowded in the sun",
        "expected": True,
        "label": "Plage bondée"
    },
    {
        "description": "Forest trail with hikers",
        "expected": False,
        "label": "Sentier avec randonneurs (arrière-plan)"
    },
    {
        "description": "Trail with group of people in foreground hiking",
        "expected": True,
        "label": "Sentier avec groupe au premier plan"
    },
    {
        "description": "Animal close-up in natural habitat",
        "expected": True,
        "label": "Animal en gros plan"
    },
    {
        "description": "Car in foreground on coastal road",
        "expected": True,
        "label": "Voiture au premier plan"
    }
]

passed_dominant = 0
failed_dominant = 0

for test in test_cases_dominant:
    is_dominant = check_dominant_subjects(test['description'])
    expected = test['expected']
    passed = (is_dominant == expected)
    
    status = "✅" if passed else "❌"
    result = "DOMINANT" if is_dominant else "OK"
    
    print(f"  {status} {test['label']:40s} → {result:10s} (attendu: {'DOMINANT' if expected else 'OK'})")
    
    if passed:
        passed_dominant += 1
    else:
        failed_dominant += 1

print(f"\n  📊 {passed_dominant} PASS | {failed_dominant} FAIL")

# ============================================================================
# TEST 3 : Validation avec reject_dominant_subjects
# ============================================================================

print("\n3️⃣ TEST: Validation avec reject_dominant_subjects activé")
print("-" * 70)

# Nature a reject_dominant_subjects=True
test_cases_nature = [
    {
        "description": "Park with lush vegetation and walking trails",
        "expected_valid": True,
        "label": "Parc avec végétation"
    },
    {
        "description": "Park with crowd of people in foreground and trees",
        "expected_valid": False,
        "label": "Parc avec foule dominante"
    }
]

passed_validation = 0
failed_validation = 0

for test in test_cases_nature:
    is_valid, reason = validate_image_for_category(
        category="nature",
        image_description=test['description']
    )
    
    expected = test['expected_valid']
    passed = (is_valid == expected)
    
    status = "✅" if passed else "❌"
    result = "VALID" if is_valid else "REJECTED"
    
    print(f"  {status} {test['label']:35s} → {result:10s}")
    if not is_valid:
        print(f"      Raison: {reason[:60]}...")
    
    if passed:
        passed_validation += 1
    else:
        failed_validation += 1

print(f"\n  📊 {passed_validation} PASS | {failed_validation} FAIL")

# ============================================================================
# TEST 4 : Configuration reject_dominant_subjects par catégorie
# ============================================================================

print("\n4️⃣ TEST: Configuration reject_dominant_subjects")
print("-" * 70)

categories_to_check = ["shopping", "gastronomie", "culture", "nature", "plage"]

for cat_name in categories_to_check:
    rule = get_category_rule(cat_name)
    if rule:
        status = "✅ Activé" if rule.reject_dominant_subjects else "➖ Désactivé"
        print(f"  {status:15s} - {cat_name}")
    else:
        print(f"  ❌ Non trouvé  - {cat_name}")

# ============================================================================
# TEST 5 : Golden Set disponible pour soft override
# ============================================================================

print("\n5️⃣ TEST: Golden Set disponible pour soft override")
print("-" * 70)

for cat_name in categories_to_check:
    has_gs = has_golden_set(cat_name)
    status = "✅" if has_gs else "❌"
    print(f"  {status} {cat_name:15s} - Golden Set {'disponible' if has_gs else 'manquant'}")

# ============================================================================
# RÉSUMÉ GLOBAL
# ============================================================================

print("\n" + "="*70)
print("📊 RÉSUMÉ GLOBAL")
print("="*70)

total_tests = passed_dominant + failed_dominant + passed_validation + failed_validation
total_passed = passed_dominant + passed_validation
total_failed = failed_dominant + failed_validation

print(f"\n  Total tests: {total_tests}")
print(f"  ✅ PASS: {total_passed}")
print(f"  ❌ FAIL: {total_failed}")

if total_failed == 0:
    print(f"\n  🎉 TOUS LES GARDE-FOUS SONT VALIDÉS")
    sys.exit(0)
else:
    print(f"\n  ⚠️ {total_failed} test(s) ont échoué")
    sys.exit(1)
