#!/usr/bin/env python3
"""
🧪 TESTS UNITAIRES - Pipeline Strict d'Images

6 tests unitaires (2 par bug) avec logs PASS/FAIL

Bug 1: Routing catégorie (marché/food vs shopping)
Bug 2: Hard context validation (animal, stadium, mountain pour shopping)
Bug 3: Requêtes strictes pour shopping_mall
"""

import sys
import os

# Ajouter le backend au path
sys.path.insert(0, '/app/backend')

from strict_image_pipeline import (
    route_category_from_content,
    hard_context_filter,
    generate_strict_queries,
    HARD_CONTEXT_RULES,
    FOOD_MARKET_SIGNALS,
    SHOPPING_SIGNALS
)


def log_test_result(test_name: str, passed: bool, details: str = ""):
    """Log formaté pour résultat de test"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"\n{status} | {test_name}")
    if details:
        print(f"       └── {details}")


def test_bug1_routing_market_to_food():
    """
    BUG 1 TEST 1: Un marché alimentaire taggé 'shopping' doit être routé vers 'food_market'
    """
    test_cases = [
        {
            "title": "Marché de Talensac - produits locaux",
            "description": "Découvrez les étals de fruits et légumes frais",
            "original_category": "shopping",
            "expected": "food_market"
        },
        {
            "title": "Place des Quinconces - marché local",
            "description": "Visitez ce marché plein de charme avec des produits frais et artisanaux",
            "original_category": "shopping",
            "expected": "food_market"
        },
        {
            "title": "Street food festival - déguster les saveurs locales",
            "description": "Stands de gastronomie locale",
            "original_category": "shopping",
            "expected": "food_market"
        }
    ]
    
    all_passed = True
    details = []
    
    for tc in test_cases:
        result = route_category_from_content(
            tc["title"], 
            tc["description"], 
            tc["original_category"]
        )
        passed = result == tc["expected"]
        
        if not passed:
            all_passed = False
            details.append(f"'{tc['title'][:30]}...' → got '{result}', expected '{tc['expected']}'")
    
    log_test_result(
        "BUG1_TEST1: Routing marché → food_market",
        all_passed,
        "; ".join(details) if details else f"3/3 cas correctement routés"
    )
    
    return all_passed


def test_bug1_routing_shopping_stays_shopping():
    """
    BUG 1 TEST 2: Un vrai shopping (centre commercial, boutiques) doit rester 'shopping'
    """
    test_cases = [
        {
            "title": "Centre Commercial Les Portes d'Agen",
            "description": "Parcourez de nombreuses boutiques sous un même toit dans ce centre commercial moderne",
            "original_category": "shopping",
            "expected": "shopping"
        },
        {
            "title": "Galeries Lafayette - mode et tendances",
            "description": "Découvrez les dernières collections de vêtements et accessoires",
            "original_category": "shopping",
            "expected": "shopping"
        },
        {
            "title": "Boutique de luxe - fashion district",
            "description": "Magasins de mode haut de gamme et retail exclusif",
            "original_category": "shopping",
            "expected": "shopping"
        }
    ]
    
    all_passed = True
    details = []
    
    for tc in test_cases:
        result = route_category_from_content(
            tc["title"], 
            tc["description"], 
            tc["original_category"]
        )
        passed = result == tc["expected"]
        
        if not passed:
            all_passed = False
            details.append(f"'{tc['title'][:30]}...' → got '{result}', expected '{tc['expected']}'")
    
    log_test_result(
        "BUG1_TEST2: Shopping reste shopping",
        all_passed,
        "; ".join(details) if details else f"3/3 cas correctement conservés"
    )
    
    return all_passed


def test_bug2_hard_filter_blocks_animals_for_shopping():
    """
    BUG 2 TEST 1: Shopping doit bloquer les images d'animaux (loutre, wildlife, etc.)
    """
    test_cases = [
        {
            "description": "A cute otter swimming in the water",
            "category": "shopping",
            "should_pass": False,
            "reason": "animal (otter)"
        },
        {
            "description": "Wildlife photography of a deer in the forest",
            "category": "shopping",
            "should_pass": False,
            "reason": "wildlife"
        },
        {
            "description": "Stadium full of fans watching a football match",
            "category": "shopping",
            "should_pass": False,
            "reason": "stadium"
        },
        {
            "description": "Beautiful mountain peak covered in snow",
            "category": "shopping",
            "should_pass": False,
            "reason": "mountain"
        },
        {
            "description": "Shopping mall interior with stores and boutiques",
            "category": "shopping",
            "should_pass": True,
            "reason": "valid shopping"
        }
    ]
    
    all_passed = True
    details = []
    
    for tc in test_cases:
        passes, reason = hard_context_filter(tc["description"], tc["category"])
        passed = passes == tc["should_pass"]
        
        if not passed:
            all_passed = False
            details.append(f"'{tc['description'][:30]}...' → got {passes}, expected {tc['should_pass']} ({tc['reason']})")
    
    log_test_result(
        "BUG2_TEST1: Hard filter bloque animaux/stades/montagnes pour shopping",
        all_passed,
        "; ".join(details) if details else f"5/5 cas correctement filtrés"
    )
    
    return all_passed


def test_bug2_hard_filter_blocks_sports_for_food_market():
    """
    BUG 2 TEST 2: Food market doit bloquer les terrains de sport et vues aériennes de montagne
    """
    test_cases = [
        {
            "description": "Sports field with green grass and goal posts",
            "category": "food_market",
            "should_pass": False,
            "reason": "sports field"
        },
        {
            "description": "Aerial drone shot of mountain landscape",
            "category": "food_market",
            "should_pass": False,
            "reason": "aerial mountain"
        },
        {
            "description": "Close-up portrait of a cat looking at camera",
            "category": "food_market",
            "should_pass": False,
            "reason": "animal close-up"
        },
        {
            "description": "Fresh produce market stalls with fruits and vegetables",
            "category": "food_market",
            "should_pass": True,
            "reason": "valid food market"
        }
    ]
    
    all_passed = True
    details = []
    
    for tc in test_cases:
        passes, reason = hard_context_filter(tc["description"], tc["category"])
        passed = passes == tc["should_pass"]
        
        if not passed:
            all_passed = False
            details.append(f"'{tc['description'][:30]}...' → got {passes}, expected {tc['should_pass']} ({tc['reason']})")
    
    log_test_result(
        "BUG2_TEST2: Hard filter bloque sports/aerial pour food_market",
        all_passed,
        "; ".join(details) if details else f"4/4 cas correctement filtrés"
    )
    
    return all_passed


def test_bug3_strict_queries_for_shopping_mall():
    """
    BUG 3 TEST 1: Requêtes shopping_mall doivent inclure termes stricts
    """
    queries = generate_strict_queries(
        title="Centre Commercial Val d'Europe",
        city="Paris",
        country="France",
        category="shopping_mall",
        tags=["shopping"]
    )
    
    # Vérifier que les requêtes contiennent les bons termes
    query_texts = [q[0].lower() for q in queries]
    
    required_patterns = [
        "shopping mall",
        "shopping center", 
        "storefront",
        "retail"
    ]
    
    found_patterns = []
    for pattern in required_patterns:
        if any(pattern in q for q in query_texts):
            found_patterns.append(pattern)
    
    passed = len(found_patterns) >= 2  # Au moins 2 patterns stricts
    
    log_test_result(
        "BUG3_TEST1: Requêtes shopping_mall incluent termes stricts",
        passed,
        f"Patterns trouvés: {found_patterns}" if found_patterns else "Aucun pattern strict trouvé"
    )
    
    return passed


def test_bug3_strict_queries_for_food_market():
    """
    BUG 3 TEST 2: Requêtes food_market doivent inclure termes de marché alimentaire
    """
    queries = generate_strict_queries(
        title="Marché de Talensac",
        city="Nantes",
        country="France",
        category="food_market",
        tags=["food_market"]
    )
    
    query_texts = [q[0].lower() for q in queries]
    
    required_patterns = [
        "food market",
        "produce",
        "market",
        "food stall"
    ]
    
    found_patterns = []
    for pattern in required_patterns:
        if any(pattern in q for q in query_texts):
            found_patterns.append(pattern)
    
    passed = len(found_patterns) >= 2
    
    log_test_result(
        "BUG3_TEST2: Requêtes food_market incluent termes alimentaires",
        passed,
        f"Patterns trouvés: {found_patterns}" if found_patterns else "Aucun pattern trouvé"
    )
    
    return passed


def run_all_tests():
    """Exécute tous les tests et retourne le résultat global"""
    print("\n" + "="*60)
    print("🧪 TESTS PIPELINE STRICT - 6 Tests (2 par bug)")
    print("="*60)
    
    results = []
    
    # Bug 1: Routing catégorie
    print("\n📦 BUG 1: Routing catégorie (marché/food vs shopping)")
    print("-"*50)
    results.append(test_bug1_routing_market_to_food())
    results.append(test_bug1_routing_shopping_stays_shopping())
    
    # Bug 2: Hard context validation
    print("\n🚫 BUG 2: Hard context validation")
    print("-"*50)
    results.append(test_bug2_hard_filter_blocks_animals_for_shopping())
    results.append(test_bug2_hard_filter_blocks_sports_for_food_market())
    
    # Bug 3: Requêtes strictes
    print("\n🎯 BUG 3: Requêtes strictes")
    print("-"*50)
    results.append(test_bug3_strict_queries_for_shopping_mall())
    results.append(test_bug3_strict_queries_for_food_market())
    
    # Résumé
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*60)
    print(f"📊 RÉSULTAT FINAL: {passed}/{total} tests passés")
    print("="*60)
    
    if passed == total:
        print("🎉 TOUS LES TESTS PASSENT!")
        return True
    else:
        print(f"⚠️ {total - passed} test(s) échoué(s)")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
