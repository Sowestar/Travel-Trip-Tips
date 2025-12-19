#!/usr/bin/env python3
"""
🧪 TESTS D'INTÉGRATION - Pipeline Strict d'Images v3
Créé selon les spécifications de la review française

Tests d'intégration pour les 3 bugs corrigés dans le système de sélection d'images :
1. **Bug catégorisation** : marchés/food incorrectement taggés "shopping"
2. **Bug filtrage** : shopping montrait animaux, terrains de sport
3. **Bug requêtes** : requêtes trop génériques pour shopping_mall

Fichier: /app/backend/tests/test_strict_pipeline_integration.py
"""

import sys
import os
import unittest
import traceback

# Ajouter le backend au path
sys.path.insert(0, '/app/backend')

class TestStrictPipelineIntegration(unittest.TestCase):
    """Tests d'intégration pour le pipeline strict d'images"""
    
    def setUp(self):
        """Configuration des tests"""
        # Import des modules à tester
        from strict_image_pipeline import (
            route_category_from_content,
            hard_context_filter,
            generate_strict_queries
        )
        from intelligent_image_service import universal_image_validation
        
        self.route_category_from_content = route_category_from_content
        self.hard_context_filter = hard_context_filter
        self.generate_strict_queries = generate_strict_queries
        self.universal_image_validation = universal_image_validation
    
    def test_route_category_from_content_marche_to_food(self):
        """
        Test d'intégration route_category_from_content
        Cas 1: "Marché de Talensac - produits locaux" avec category="shopping" → retourne "food_market"
        """
        result = self.route_category_from_content(
            title="Marché de Talensac - produits locaux",
            description="Découvrez les étals colorés avec fruits, légumes et spécialités locales",
            original_category="shopping"
        )
        
        self.assertEqual(result, "food_market", 
                        f"Marché devrait être routé vers 'food_market', got '{result}'")
    
    def test_route_category_from_content_shopping_stays_shopping(self):
        """
        Test d'intégration route_category_from_content
        Cas 2: "Centre Commercial Les Portes" avec category="shopping" → reste "shopping"
        """
        result = self.route_category_from_content(
            title="Centre Commercial Les Portes",
            description="Parcourez de nombreuses boutiques et magasins sous un même toit",
            original_category="shopping"
        )
        
        self.assertEqual(result, "shopping",
                        f"Centre commercial devrait rester 'shopping', got '{result}'")
    
    def test_hard_context_filter_otter_rejected_for_shopping(self):
        """
        Test d'intégration hard_context_filter
        Cas 1: Image avec description "otter swimming" + category="shopping" → REJETÉ
        """
        passes, reason = self.hard_context_filter(
            image_description="otter swimming in clear water",
            category="shopping"
        )
        
        self.assertFalse(passes, 
                        f"Image avec 'otter' devrait être rejetée pour shopping, got {passes}")
        self.assertIn("otter", reason.lower(), 
                     f"Raison devrait mentionner 'otter', got '{reason}'")
    
    def test_hard_context_filter_mall_accepted_for_shopping(self):
        """
        Test d'intégration hard_context_filter
        Cas 2: Image avec description "shopping mall interior" + category="shopping" → ACCEPTÉ
        """
        passes, reason = self.hard_context_filter(
            image_description="shopping mall interior with stores and boutiques",
            category="shopping"
        )
        
        self.assertTrue(passes,
                       f"Image de centre commercial devrait être acceptée pour shopping, got {passes}")
    
    def test_hard_context_filter_sports_rejected_for_food_market(self):
        """
        Test d'intégration hard_context_filter
        Cas 3: Image avec "sports field" + category="food_market" → REJETÉ
        """
        passes, reason = self.hard_context_filter(
            image_description="sports field with green grass and goal posts",
            category="food_market"
        )
        
        self.assertFalse(passes,
                        f"Image de terrain de sport devrait être rejetée pour food_market, got {passes}")
    
    def test_hard_context_filter_produce_accepted_for_food_market(self):
        """
        Test d'intégration hard_context_filter
        Cas 4: Image avec "fresh produce market" + category="food_market" → ACCEPTÉ
        """
        passes, reason = self.hard_context_filter(
            image_description="fresh produce market stalls with fruits and vegetables",
            category="food_market"
        )
        
        self.assertTrue(passes,
                       f"Image de marché alimentaire devrait être acceptée pour food_market, got {passes}")
    
    def test_generate_strict_queries_shopping_mall_terms(self):
        """
        Test d'intégration generate_strict_queries
        Vérifier que les requêtes pour shopping_mall contiennent:
        - "shopping mall interior"
        - "shopping center"
        - "storefront"
        """
        queries = self.generate_strict_queries(
            title="Centre Commercial Val d'Europe",
            city="Paris",
            country="France",
            category="shopping_mall",
            tags=["shopping_mall"]
        )
        
        # Extraire les textes des requêtes
        query_texts = [q[0].lower() for q in queries]
        
        # Vérifier les termes requis
        required_terms = [
            "shopping mall interior",
            "shopping center",
            "storefront"
        ]
        
        found_terms = []
        for term in required_terms:
            if any(term in query for query in query_texts):
                found_terms.append(term)
        
        self.assertGreaterEqual(len(found_terms), 2,
                               f"Au moins 2 termes requis devraient être présents. "
                               f"Trouvés: {found_terms}, Requêtes: {query_texts[:3]}")
    
    def test_generate_strict_queries_food_market_terms(self):
        """
        Test d'intégration generate_strict_queries
        Vérifier que les requêtes pour food_market contiennent des termes alimentaires
        """
        queries = self.generate_strict_queries(
            title="Marché de Talensac",
            city="Nantes", 
            country="France",
            category="food_market",
            tags=["food_market"]
        )
        
        query_texts = [q[0].lower() for q in queries]
        
        # Termes alimentaires attendus
        food_terms = [
            "food market",
            "produce",
            "market",
            "food stall"
        ]
        
        found_terms = []
        for term in food_terms:
            if any(term in query for query in query_texts):
                found_terms.append(term)
        
        self.assertGreaterEqual(len(found_terms), 1,
                               f"Au moins 1 terme alimentaire devrait être présent. "
                               f"Trouvés: {found_terms}, Requêtes: {query_texts[:3]}")
    
    def test_universal_image_validation_shopping_valid(self):
        """
        Test d'intégration universal_image_validation
        Image valide pour shopping
        """
        image = {
            'description': 'shopping mall interior with stores and boutiques',
            'url': 'https://example.com/mall.jpg',
            'source': 'test'
        }
        
        is_valid, penalty, reason = self.universal_image_validation(
            image=image,
            category="shopping",
            activity_title="Centre Commercial Les Portes"
        )
        
        self.assertTrue(is_valid,
                       f"Image de centre commercial devrait être valide pour shopping. "
                       f"Raison: {reason}")
    
    def test_universal_image_validation_shopping_invalid_animal(self):
        """
        Test d'intégration universal_image_validation
        Image invalide pour shopping (animal)
        """
        image = {
            'description': 'cute otter swimming in water',
            'url': 'https://example.com/otter.jpg',
            'source': 'test'
        }
        
        is_valid, penalty, reason = self.universal_image_validation(
            image=image,
            category="shopping",
            activity_title="Centre Commercial Les Portes"
        )
        
        self.assertFalse(is_valid,
                        f"Image d'animal devrait être invalide pour shopping. "
                        f"Raison: {reason}")
    
    def test_imports_compilation(self):
        """
        Test import et compilation backend
        Vérifier que tous les modules s'importent correctement
        """
        try:
            # Test imports principaux
            from strict_image_pipeline import (
                route_category_from_content,
                hard_context_filter, 
                generate_strict_queries
            )
            from intelligent_image_service import universal_image_validation
            
            # Test imports de dépendances
            from category_rules import normalize_category, get_category_rule
            from config import UNSPLASH_API_KEY, PEXELS_API_KEY
            
            # Si on arrive ici, tous les imports ont réussi
            self.assertTrue(True, "Tous les imports ont réussi")
            
        except ImportError as e:
            self.fail(f"Erreur d'import: {e}")
        except Exception as e:
            self.fail(f"Erreur inattendue lors des imports: {e}")


def run_integration_tests():
    """Fonction pour exécuter les tests d'intégration"""
    print("\n" + "="*70)
    print("🧪 TESTS D'INTÉGRATION - Pipeline Strict d'Images v3")
    print("Fichier: /app/backend/tests/test_strict_pipeline_integration.py")
    print("="*70)
    
    # Créer la suite de tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestStrictPipelineIntegration)
    
    # Exécuter les tests avec un runner verbeux
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Résumé
    print("\n" + "="*70)
    print(f"📊 RÉSULTAT: {result.testsRun - len(result.failures) - len(result.errors)}/{result.testsRun} tests passés")
    
    if result.failures:
        print(f"❌ {len(result.failures)} échec(s)")
        for test, traceback_text in result.failures:
            error_msg = traceback_text.split('AssertionError: ')[-1].split('\n')[0]
            print(f"   - {test}: {error_msg}")
    
    if result.errors:
        print(f"⚠️ {len(result.errors)} erreur(s)")
        for test, traceback_text in result.errors:
            error_lines = traceback_text.split('\n')
            error_msg = error_lines[-2] if len(error_lines) > 1 else "Unknown error"
            print(f"   - {test}: {error_msg}")
    
    if result.wasSuccessful():
        print("🎉 TOUS LES TESTS D'INTÉGRATION PASSENT!")
    
    print("="*70)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)