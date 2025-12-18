#!/usr/bin/env python3
"""
Test des règles BLOQUANTES pour la catégorie shopping
Cas critiques : Leclerc Romainville, Val d'Europe, Galerie marchande
"""

import asyncio
import sys
import os

sys.path.insert(0, '/app/backend')

from intelligent_image_service import llm_guided_selection

# Test 1: Centre Commercial Leclerc Romainville
test_cases = [
    {
        'name': 'Leclerc Romainville',
        'activity': 'Centre Commercial Leclerc Romainville - Galeries de Shopping',
        'city': 'Romainville',
        'country': 'France',
        'candidates': [
            {
                'url': 'https://images.unsplash.com/photo-castle-france',
                'description': 'Beautiful French castle with gardens and architecture',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-leclerc-store',
                'description': 'Leclerc supermarket storefront with logo and entrance',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-monument-historical',
                'description': 'Historical monument in France',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-shopping-mall-interior',
                'description': 'Modern shopping mall interior with stores and shops',
                'photographer': 'Test',
                'source': 'unsplash'
            }
        ],
        'should_reject': ['castle', 'monument', 'historical'],
        'should_accept': ['leclerc', 'shopping-mall', 'store']
    },
    {
        'name': 'Val d\'Europe',
        'activity': 'Centre Commercial Val d\'Europe - Shopping Mall',
        'city': 'Marne-la-Vallée',
        'country': 'France',
        'candidates': [
            {
                'url': 'https://images.unsplash.com/photo-empty-ramp',
                'description': 'Empty outdoor ramp and walkway',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-parking-lot',
                'description': 'Empty parking lot with concrete',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-val-europe-mall',
                'description': 'Val d\'Europe shopping center with stores and shoppers',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-retail-shops',
                'description': 'Retail shops with visible storefronts and brands',
                'photographer': 'Test',
                'source': 'unsplash'
            }
        ],
        'should_reject': ['empty-ramp', 'parking'],
        'should_accept': ['val-europe-mall', 'retail-shops']
    },
    {
        'name': 'Galerie Marchande',
        'activity': 'Galerie marchande les Quatre Temps',
        'city': 'La Défense',
        'country': 'France',
        'candidates': [
            {
                'url': 'https://images.unsplash.com/photo-abstract-architecture',
                'description': 'Modern architecture with glass and steel structure',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-administrative-building',
                'description': 'Administrative building facade',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-shopping-gallery',
                'description': 'Shopping gallery with glass roof and visible stores',
                'photographer': 'Test',
                'source': 'unsplash'
            },
            {
                'url': 'https://images.unsplash.com/photo-retail-corridor',
                'description': 'Shopping corridor with boutiques and shoppers',
                'photographer': 'Test',
                'source': 'unsplash'
            }
        ],
        'should_reject': ['abstract-architecture', 'administrative'],
        'should_accept': ['shopping-gallery', 'retail-corridor']
    }
]

async def test_single_case(test_case):
    """Test un cas spécifique"""
    print("\n" + "="*70)
    print(f"🧪 TEST: {test_case['name']}")
    print("="*70)
    print(f"Activité: {test_case['activity']}")
    print(f"Lieu: {test_case['city']}, {test_case['country']}\n")
    
    print("📋 Images candidates:")
    for i, img in enumerate(test_case['candidates'], 1):
        print(f"  {i}. {img['description'][:60]}...")
    
    print("\n⏳ Appel au LLM...\n")
    
    result = await llm_guided_selection(
        activity_title=test_case['activity'],
        city=test_case['city'],
        country=test_case['country'],
        category="shopping",
        candidate_images=test_case['candidates']
    )
    
    print("-" * 70)
    print("📊 RÉSULTAT")
    print("-" * 70)
    
    success = False
    
    if result:
        selected_url = result.get('selected_url', 'N/A')
        justification = result.get('justification', 'N/A')
        confidence = result.get('confidence', 0)
        
        print(f"✅ Image sélectionnée: {selected_url}")
        print(f"📝 Justification: {justification}")
        print(f"🎯 Confiance: {confidence}%\n")
        
        # Vérifier si l'image rejetée a été sélectionnée
        rejected_found = any(reject_term in selected_url.lower() for reject_term in test_case['should_reject'])
        accepted_found = any(accept_term in selected_url.lower() for accept_term in test_case['should_accept'])
        
        if rejected_found:
            print(f"❌ ÉCHEC: Image inappropriée sélectionnée (château/rampe/architecture abstraite)")
            success = False
        elif accepted_found:
            print(f"✅ SUCCÈS: Image appropriée avec commerce visible sélectionnée !")
            success = True
        else:
            print(f"⚠️ INCERTAIN: Image sélectionnée non prévue dans les tests")
            success = None
    else:
        print("⚠️ Aucune image sélectionnée (toutes rejetées)")
        print("   Ceci peut être correct si aucune image n'était appropriée")
        success = None
    
    return success

async def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*70)
    print("🚀 TESTS DES RÈGLES BLOQUANTES SHOPPING")
    print("="*70)
    
    results = []
    
    for test_case in test_cases:
        result = await test_single_case(test_case)
        results.append((test_case['name'], result))
    
    # Résumé final
    print("\n" + "="*70)
    print("📊 RÉSUMÉ FINAL")
    print("="*70 + "\n")
    
    for name, result in results:
        status = "✅ PASS" if result is True else ("❌ FAIL" if result is False else "⚠️ UNCERTAIN")
        print(f"{status} - {name}")
    
    # Succès global si tous les tests passent
    all_pass = all(r is True for _, r in results)
    
    if all_pass:
        print("\n✅ TOUS LES TESTS PASSENT !")
        return True
    else:
        print("\n❌ CERTAINS TESTS ONT ÉCHOUÉ")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(run_all_tests())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERREUR CRITIQUE: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
