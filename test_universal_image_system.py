#!/usr/bin/env python3
"""
🧪 TESTS DU SYSTÈME UNIVERSEL DE SÉLECTION D'IMAGES

Valide les 5 catégories critiques :
- Shopping
- Gastronomie  
- Culture
- Nature
- Plage

Pour chaque catégorie :
1. Cas valide ✅
2. Cas esthétique mais faux ❌
3. Fallback Golden Set ✅
"""

import asyncio
import sys
import os

sys.path.insert(0, '/app/backend')

from category_rules import (
    get_category_rule,
    validate_image_for_category,
    normalize_category
)
from golden_set_manager import (
    get_best_golden_image,
    has_golden_set,
    get_golden_set_stats
)
from intelligent_image_service import universal_image_validation

# ============================================================================
# CAS DE TEST PAR CATÉGORIE
# ============================================================================

TEST_CASES = {
    "shopping": {
        "valid": {
            "description": "Modern shopping mall interior with multiple boutiques and visible brand stores",
            "url": "https://example.com/valid-mall.jpg",
            "expected": True
        },
        "invalid_aesthetic": {
            "description": "Beautiful historic castle with gardens and architecture in France",
            "url": "https://example.com/castle.jpg",
            "expected": False,
            "reason": "château"
        },
        "invalid_empty": {
            "description": "Empty outdoor ramp and modern building exterior",
            "url": "https://example.com/empty-ramp.jpg",
            "expected": False,
            "reason": "no commerce visible"
        }
    },
    
    "gastronomie": {
        "valid": {
            "description": "French bistro with set tables, dining area and restaurant atmosphere",
            "url": "https://example.com/valid-restaurant.jpg",
            "expected": True
        },
        "invalid_landscape": {
            "description": "Mountain landscape with snow peaks and alpine scenery",
            "url": "https://example.com/mountain.jpg",
            "expected": False,
            "reason": "mountain for gastronomy"
        },
        "invalid_portrait": {
            "description": "Portrait of person in isolated setting without food or restaurant context",
            "url": "https://example.com/portrait.jpg",
            "expected": False,
            "reason": "no food/restaurant"
        }
    },
    
    "culture": {
        "valid": {
            "description": "Museum exhibition hall with artworks and cultural displays",
            "url": "https://example.com/valid-museum.jpg",
            "expected": True
        },
        "invalid_traffic": {
            "description": "City road with traffic and cars in urban setting",
            "url": "https://example.com/traffic.jpg",
            "expected": False,
            "reason": "traffic/road"
        },
        "invalid_empty": {
            "description": "Empty modern interior without cultural context or exhibits",
            "url": "https://example.com/empty-interior.jpg",
            "expected": False,
            "reason": "no cultural element"
        }
    },
    
    "nature": {
        "valid": {
            "description": "Park trail with lush vegetation, trees and natural scenery",
            "url": "https://example.com/valid-park.jpg",
            "expected": True
        },
        "invalid_extreme": {
            "description": "Extreme high mountain peaks with rocky terrain and snow",
            "url": "https://example.com/extreme-mountain.jpg",
            "expected": False,
            "reason": "extreme landscape"
        },
        "invalid_road": {
            "description": "Highway road through landscape with cars and asphalt",
            "url": "https://example.com/highway.jpg",
            "expected": False,
            "reason": "road/highway"
        }
    },
    
    "plage": {
        "valid": {
            "description": "Beach with sand, sea waves and coastal scenery",
            "url": "https://example.com/valid-beach.jpg",
            "expected": True
        },
        "invalid_pool": {
            "description": "Swimming pool with clear water in resort setting",
            "url": "https://example.com/pool.jpg",
            "expected": False,
            "reason": "pool instead of beach"
        },
        "invalid_lake": {
            "description": "Lake surrounded by mountains with calm water",
            "url": "https://example.com/lake.jpg",
            "expected": False,
            "reason": "lake instead of sea"
        }
    }
}

# ============================================================================
# FONCTIONS DE TEST
# ============================================================================

def test_single_image(category: str, test_name: str, test_data: dict) -> bool:
    """Teste une seule image"""
    
    image = {
        'description': test_data['description'],
        'url': test_data['url']
    }
    
    is_valid, penalty, reason = universal_image_validation(
        image=image,
        category=category,
        activity_title=f"Test {category}"
    )
    
    expected = test_data['expected']
    passed = (is_valid == expected)
    
    status = "✅ PASS" if passed else "❌ FAIL"
    validity = "Valid" if is_valid else "Rejected"
    
    print(f"    {status} | {test_name:20s} | {validity:10s} | {reason[:40]}")
    
    if not passed:
        print(f"         Expected: {expected}, Got: {is_valid}")
    
    return passed

def test_category(category: str, test_cases: dict) -> tuple[int, int]:
    """Teste tous les cas d'une catégorie"""
    
    print(f"\n{'='*70}")
    print(f"🧪 TEST CATÉGORIE: {category.upper()}")
    print(f"{'='*70}")
    
    # Vérifier que la catégorie a des règles
    rule = get_category_rule(category)
    if not rule:
        print(f"  ⚠️ Catégorie '{category}' n'a pas de règles définies")
        return 0, 0
    
    print(f"📂 Règles chargées: {len(rule.required_keywords)} keywords requis, "
          f"{len(rule.forbidden_keywords)} interdits")
    
    # Tester les cas
    passed = 0
    failed = 0
    
    for test_name, test_data in test_cases.items():
        result = test_single_image(category, test_name, test_data)
        if result:
            passed += 1
        else:
            failed += 1
    
    # Tester le Golden Set
    print(f"\n  🏆 Golden Set:")
    golden_url = get_best_golden_image(category)
    if golden_url:
        print(f"    ✅ Disponible: {golden_url[:60]}...")
    else:
        print(f"    ❌ Non disponible")
        failed += 1
    
    print(f"\n  📊 Résultat: {passed} PASS | {failed} FAIL")
    
    return passed, failed

def run_all_tests():
    """Exécute tous les tests"""
    
    print("\n" + "="*70)
    print("🚀 TESTS DU SYSTÈME UNIVERSEL DE SÉLECTION D'IMAGES")
    print("="*70)
    
    # Stats Golden Set
    print("\n📊 Statistiques Golden Set:")
    stats = get_golden_set_stats()
    print(f"  - Catégories totales: {stats['total_categories']}")
    print(f"  - Images totales: {stats['total_images']}")
    print(f"  - Avec placeholders: {stats['placeholder_categories']}")
    print(f"  - Cloudinary: {stats['cloudinary_categories']}")
    
    # Tests par catégorie
    total_passed = 0
    total_failed = 0
    
    for category, tests in TEST_CASES.items():
        passed, failed = test_category(category, tests)
        total_passed += passed
        total_failed += failed
    
    # Résumé global
    print("\n" + "="*70)
    print("📊 RÉSUMÉ GLOBAL")
    print("="*70)
    
    total_tests = total_passed + total_failed
    success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
    
    print(f"\n  Total: {total_tests} tests")
    print(f"  ✅ PASS: {total_passed}")
    print(f"  ❌ FAIL: {total_failed}")
    print(f"  📈 Taux de réussite: {success_rate:.1f}%")
    
    if total_failed == 0:
        print(f"\n  🎉 TOUS LES TESTS PASSENT !")
        return True
    else:
        print(f"\n  ⚠️ {total_failed} test(s) ont échoué")
        return False

# ============================================================================
# TESTS ADDITIONNELS - NORMALISATION
# ============================================================================

def test_category_normalization():
    """Teste la normalisation des noms de catégories"""
    
    print("\n" + "="*70)
    print("🔄 TESTS DE NORMALISATION DES CATÉGORIES")
    print("="*70)
    
    test_cases = [
        ("shopping", "shopping"),
        ("Shopping", "shopping"),
        ("SHOPPING", "shopping"),
        ("centre commercial", "shopping"),
        ("mall", "shopping"),
        ("restaurant", "gastronomie"),
        ("bistro", "gastronomie"),
        ("musée", "culture"),
        ("museum", "culture"),
        ("parc", "nature"),
        ("plage", "plage"),
        ("beach", "plage"),
    ]
    
    passed = 0
    failed = 0
    
    for input_cat, expected_cat in test_cases:
        normalized = normalize_category(input_cat)
        result = (normalized == expected_cat)
        
        status = "✅" if result else "❌"
        print(f"  {status} '{input_cat}' → '{normalized}' (attendu: '{expected_cat}')")
        
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n  📊 {passed} PASS | {failed} FAIL")
    return failed == 0

# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    try:
        # Tests principaux
        main_success = run_all_tests()
        
        # Tests de normalisation
        norm_success = test_category_normalization()
        
        # Résultat final
        if main_success and norm_success:
            print("\n✅ TOUS LES TESTS SONT VALIDÉS")
            sys.exit(0)
        else:
            print("\n❌ CERTAINS TESTS ONT ÉCHOUÉ")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
