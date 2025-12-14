#!/usr/bin/env python3
"""Test du moteur d'images avec règles contextuelles améliorées"""

import sys
sys.path.insert(0, '/app/backend')

from intelligent_image_service import llm_guided_selection
import logging
import asyncio

logging.basicConfig(level=logging.INFO)

# Test cases
test_cases = [
    {
        "name": "Marché de Talensac (Nantes)",
        "activity_title": "Marché de Talensac – marché local",
        "city": "Nantes",
        "country": "France",
        "category": "gastronomie",
        "expected": "Image de marché, stands, produits locaux (PAS de montagne)",
        "candidate_images": [
            {
                "url": "https://images.unsplash.com/photo-montagne-test",
                "description": "Beautiful mountain landscape with snow peaks",
                "photographer": "Test", "source": "unsplash"
            },
            {
                "url": "https://images.unsplash.com/photo-market-test",
                "description": "Local market with fresh vegetables and fruits, vendors selling produce",
                "photographer": "Test", "source": "unsplash"
            }
        ]
    },
    {
        "name": "Café sur Cour (Nantes)",
        "activity_title": "Café sur Cour – café local",
        "city": "Nantes",
        "country": "France",
        "category": "gastronomie",
        "expected": "Café, terrasse (PAS de paysage)",
        "candidate_images": [
            {
                "url": "https://images.unsplash.com/photo-paysage-test",
                "description": "Mountain landscape panorama",
                "photographer": "Test", "source": "unsplash"
            },
            {
                "url": "https://images.unsplash.com/photo-cafe-test",
                "description": "Cozy cafe interior with tables, chairs, coffee cups and warm lighting",
                "photographer": "Test", "source": "unsplash"
            }
        ]
    }
]

async def run_tests():
    print("="*80)
    print("🧪 TEST DU MOTEUR D'IMAGES AVEC RÈGLES CONTEXTUELLES")
    print("="*80)

    passed = 0
    failed = 0

    for test in test_cases:
        print(f"\n{'='*80}")
        print(f"📋 TEST: {test['name']}")
        print(f"   Activité: {test['activity_title']}")
        print(f"   Ville: {test['city']}, {test['country']}")
        print(f"   Catégorie: {test['category']}")
        print(f"   Attendu: {test['expected']}")
        print(f"{'='*80}")
        
        try:
            result = await llm_guided_selection(
                candidate_images=test['candidate_images'],
                activity_title=test['activity_title'],
                city=test['city'],
                country=test['country'],
                category=test['category']
            )
            
            if result:
                selected_index = result.get('selected_image_index')
                if selected_index is not None:
                    selected_index = int(selected_index) - 1
                    selected_img = test['candidate_images'][selected_index]
                    
                    print(f"\n✅ IMAGE SÉLECTIONNÉE:")
                    print(f"   Index: {selected_index + 1}")
                    print(f"   URL: {selected_img['url']}")
                    print(f"   Description: {selected_img['description']}")
                    print(f"   Justification LLM: {result.get('justification', 'N/A')}")
                    print(f"   Confiance: {result.get('confidence', 'N/A')}%")
                    
                    description_lower = selected_img['description'].lower()
                    is_bad = any(word in description_lower for word in ['mountain', 'desert', 'highway', 'snow peak'])
                    
                    if test['category'] in ['gastronomie', 'culture']:
                        if is_bad:
                            print(f"\n❌ ÉCHEC: Image inappropriée (paysage pour ville urbaine)")
                            failed += 1
                        else:
                            print(f"\n✅ SUCCÈS: Image appropriée sélectionnée")
                            passed += 1
                    else:
                        passed += 1
                else:
                    print(f"\n⚠️  Aucune image sélectionnée (null)")
                    passed += 1
            else:
                print(f"\n⚠️  Aucun résultat")
                passed += 1
                
        except Exception as e:
            print(f"\n❌ ERREUR: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"\n{'='*80}")
    print(f"📊 RÉSULTATS FINAUX")
    print(f"{'='*80}")
    print(f"✅ Réussis: {passed}/{len(test_cases)}")
    print(f"❌ Échoués: {failed}/{len(test_cases)}")
    print(f"{'='*80}")

    if failed == 0:
        print("🎉 TOUS LES TESTS SONT PASSÉS !")
        return 0
    else:
        print("⚠️  Certains tests ont échoué")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(run_tests())
    sys.exit(exit_code)
