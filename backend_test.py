#!/usr/bin/env python3
"""
🧪 BACKEND INTEGRATION TESTS - Strict Image Pipeline Bug Fixes v3

Tests d'intégration pour les 3 bugs corrigés :
1. Bug catégorisation : marchés/food incorrectement taggés "shopping"
2. Bug filtrage : shopping montrait animaux, terrains de sport
3. Bug requêtes : requêtes trop génériques pour shopping_mall

Tests demandés dans la review :
- Test route_category_from_content integration
- Test hard_context_filter integration  
- Test generate_strict_queries integration
- Test import et compilation backend
"""

import sys
import os
import asyncio
import traceback

# Ajouter le backend au path
sys.path.insert(0, '/app/backend')

def test_imports():
    """Test 5: Test import et compilation backend"""
    print("\n🔧 TEST 5: Import et compilation backend")
    print("-" * 50)
    
    try:
        # Test imports principaux
        from strict_image_pipeline import route_category_from_content, hard_context_filter, generate_strict_queries
        print("✅ strict_image_pipeline imports OK")
        
        from intelligent_image_service import universal_image_validation
        print("✅ intelligent_image_service imports OK")
        
        # Test imports de dépendances
        from category_rules import normalize_category, get_category_rule
        print("✅ category_rules imports OK")
        
        from config import UNSPLASH_API_KEY, PEXELS_API_KEY
        print("✅ config imports OK")
        
        print("✅ PASS | Tous les imports fonctionnent")
        return True
        
    except Exception as e:
        print(f"❌ FAIL | Erreur d'import: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return False


def test_route_category_integration():
    """Test 1: Test d'intégration route_category_from_content"""
    print("\n🔀 TEST 1: Intégration route_category_from_content")
    print("-" * 50)
    
    try:
        from strict_image_pipeline import route_category_from_content
        
        # Test case 1: Marché de Talensac avec category="shopping" → retourne "food_market"
        result1 = route_category_from_content(
            title="Marché de Talensac - produits locaux",
            description="Découvrez les étals colorés avec fruits, légumes et spécialités locales",
            original_category="shopping"
        )
        
        # Test case 2: Centre Commercial Les Portes avec category="shopping" → reste "shopping"
        result2 = route_category_from_content(
            title="Centre Commercial Les Portes",
            description="Parcourez de nombreuses boutiques et magasins sous un même toit",
            original_category="shopping"
        )
        
        # Vérifications
        test1_pass = result1 == "food_market"
        test2_pass = result2 == "shopping"
        
        print(f"Test 1 - Marché → food_market: {'✅ PASS' if test1_pass else '❌ FAIL'} (got: {result1})")
        print(f"Test 2 - Shopping → shopping: {'✅ PASS' if test2_pass else '❌ FAIL'} (got: {result2})")
        
        if test1_pass and test2_pass:
            print("✅ PASS | Route category integration working")
            return True
        else:
            print("❌ FAIL | Route category integration failed")
            return False
            
    except Exception as e:
        print(f"❌ FAIL | Erreur route_category_from_content: {e}")
        return False


def test_hard_context_filter_integration():
    """Test 2: Test d'intégration hard_context_filter"""
    print("\n🚫 TEST 2: Intégration hard_context_filter")
    print("-" * 50)
    
    try:
        from strict_image_pipeline import hard_context_filter
        
        # Test case 1: Image avec "otter swimming" + category="shopping" → REJETÉ
        passes1, reason1 = hard_context_filter(
            image_description="otter swimming in clear water",
            category="shopping"
        )
        
        # Test case 2: Image avec "shopping mall interior" + category="shopping" → ACCEPTÉ
        passes2, reason2 = hard_context_filter(
            image_description="shopping mall interior with stores and boutiques",
            category="shopping"
        )
        
        # Test case 3: Image avec "sports field" + category="food_market" → REJETÉ
        passes3, reason3 = hard_context_filter(
            image_description="sports field with green grass and goal posts",
            category="food_market"
        )
        
        # Test case 4: Image avec "fresh produce market" + category="food_market" → ACCEPTÉ
        passes4, reason4 = hard_context_filter(
            image_description="fresh produce market stalls with fruits and vegetables",
            category="food_market"
        )
        
        # Vérifications
        test1_pass = not passes1  # Doit être rejeté
        test2_pass = passes2      # Doit être accepté
        test3_pass = not passes3  # Doit être rejeté
        test4_pass = passes4      # Doit être accepté
        
        print(f"Test 1 - Otter + shopping → REJECT: {'✅ PASS' if test1_pass else '❌ FAIL'} (got: {passes1})")
        print(f"Test 2 - Mall interior + shopping → ACCEPT: {'✅ PASS' if test2_pass else '❌ FAIL'} (got: {passes2})")
        print(f"Test 3 - Sports field + food_market → REJECT: {'✅ PASS' if test3_pass else '❌ FAIL'} (got: {passes3})")
        print(f"Test 4 - Produce market + food_market → ACCEPT: {'✅ PASS' if test4_pass else '❌ FAIL'} (got: {passes4})")
        
        if test1_pass and test2_pass and test3_pass and test4_pass:
            print("✅ PASS | Hard context filter integration working")
            return True
        else:
            print("❌ FAIL | Hard context filter integration failed")
            return False
            
    except Exception as e:
        print(f"❌ FAIL | Erreur hard_context_filter: {e}")
        return False


def test_generate_strict_queries_integration():
    """Test 3: Test d'intégration generate_strict_queries"""
    print("\n🎯 TEST 3: Intégration generate_strict_queries")
    print("-" * 50)
    
    try:
        from strict_image_pipeline import generate_strict_queries
        
        # Test pour shopping_mall
        queries = generate_strict_queries(
            title="Centre Commercial Val d'Europe",
            city="Paris",
            country="France",
            category="shopping_mall",
            tags=["shopping_mall"]
        )
        
        # Extraire les textes des requêtes
        query_texts = [q[0].lower() for q in queries]
        
        # Vérifier que les requêtes contiennent les termes requis
        required_terms = [
            "shopping mall interior",
            "shopping center", 
            "storefront"
        ]
        
        found_terms = []
        for term in required_terms:
            if any(term in query for query in query_texts):
                found_terms.append(term)
        
        print(f"Requêtes générées: {len(queries)}")
        print(f"Termes requis trouvés: {found_terms}")
        print(f"Exemples de requêtes: {query_texts[:3]}")
        
        # Test réussi si au moins 2 termes requis sont présents
        test_pass = len(found_terms) >= 2
        
        if test_pass:
            print("✅ PASS | Generate strict queries integration working")
            return True
        else:
            print("❌ FAIL | Generate strict queries missing required terms")
            return False
            
    except Exception as e:
        print(f"❌ FAIL | Erreur generate_strict_queries: {e}")
        return False


def test_universal_image_validation_integration():
    """Test 4: Test d'intégration universal_image_validation"""
    print("\n🔍 TEST 4: Intégration universal_image_validation")
    print("-" * 50)
    
    try:
        from intelligent_image_service import universal_image_validation
        
        # Test case 1: Image valide pour shopping
        image1 = {
            'description': 'shopping mall interior with stores and boutiques',
            'url': 'https://example.com/mall.jpg',
            'source': 'test'
        }
        
        is_valid1, penalty1, reason1 = universal_image_validation(
            image=image1,
            category="shopping",
            activity_title="Centre Commercial Les Portes"
        )
        
        # Test case 2: Image invalide pour shopping (animal)
        image2 = {
            'description': 'cute otter swimming in water',
            'url': 'https://example.com/otter.jpg',
            'source': 'test'
        }
        
        is_valid2, penalty2, reason2 = universal_image_validation(
            image=image2,
            category="shopping", 
            activity_title="Centre Commercial Les Portes"
        )
        
        # Test case 3: Image valide pour food_market
        image3 = {
            'description': 'fresh produce market stalls with fruits and vegetables',
            'url': 'https://example.com/market.jpg',
            'source': 'test'
        }
        
        is_valid3, penalty3, reason3 = universal_image_validation(
            image=image3,
            category="food_market",
            activity_title="Marché de Talensac"
        )
        
        print(f"Test 1 - Mall interior + shopping: {'✅ VALID' if is_valid1 else '❌ INVALID'} ({reason1})")
        print(f"Test 2 - Otter + shopping: {'✅ INVALID' if not is_valid2 else '❌ VALID'} ({reason2})")
        print(f"Test 3 - Market stalls + food_market: {'✅ VALID' if is_valid3 else '❌ INVALID'} ({reason3})")
        
        # Tests réussis si validation correcte
        test1_pass = is_valid1  # Doit être valide
        test2_pass = not is_valid2  # Doit être invalide
        test3_pass = is_valid3  # Doit être valide
        
        if test1_pass and test2_pass and test3_pass:
            print("✅ PASS | Universal image validation integration working")
            return True
        else:
            print("❌ FAIL | Universal image validation integration failed")
            return False
            
    except Exception as e:
        print(f"❌ FAIL | Erreur universal_image_validation: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return False


def run_all_integration_tests():
    """Exécute tous les tests d'intégration"""
    print("\n" + "="*70)
    print("🧪 TESTS D'INTÉGRATION - Pipeline Strict d'Images v3")
    print("="*70)
    
    results = []
    
    # Test 1: Route category integration
    results.append(test_route_category_integration())
    
    # Test 2: Hard context filter integration
    results.append(test_hard_context_filter_integration())
    
    # Test 3: Generate strict queries integration
    results.append(test_generate_strict_queries_integration())
    
    # Test 4: Universal image validation integration
    results.append(test_universal_image_validation_integration())
    
    # Test 5: Import et compilation
    results.append(test_imports())
    
    # Résumé
    passed = sum(results)
    total = len(results)
    
    print("\n" + "="*70)
    print(f"📊 RÉSULTAT FINAL: {passed}/{total} tests d'intégration passés")
    print("="*70)
    
    if passed == total:
        print("🎉 TOUS LES TESTS D'INTÉGRATION PASSENT!")
        return True
    else:
        print(f"⚠️ {total - passed} test(s) d'intégration échoué(s)")
        return False


if __name__ == "__main__":
    success = run_all_integration_tests()
    sys.exit(0 if success else 1)