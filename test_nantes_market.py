#!/usr/bin/env python3
"""
Test pour Nantes - Marché de Talensac
Doit rejeter les montagnes et privilégier les images de marché/nourriture
"""

import asyncio
import sys
import os

sys.path.insert(0, '/app/backend')

from intelligent_image_service import llm_guided_selection

test_candidates = [
    {
        'url': 'https://images.unsplash.com/photo-mountain-alps',
        'description': 'Beautiful mountain peaks in the Alps with snow',
        'photographer': 'Test Photographer',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-french-market',
        'description': 'French market with fresh produce, vegetables and fruits stands',
        'photographer': 'Test Photographer 2',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-desert-landscape',
        'description': 'Desert landscape with sand dunes',
        'photographer': 'Test Photographer 3',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-food-stalls',
        'description': 'Market food stalls with local products in France',
        'photographer': 'Test Photographer 4',
        'source': 'unsplash'
    }
]

async def test_nantes_market():
    print("\n" + "="*60)
    print("🧪 TEST: Marché de Talensac à Nantes (gastronomie)")
    print("="*60 + "\n")
    
    print("📋 Images candidates:")
    for i, img in enumerate(test_candidates, 1):
        print(f"  {i}. {img['description'][:60]}...")
    
    print("\n⏳ Appel au LLM pour sélection guidée...\n")
    
    result = await llm_guided_selection(
        activity_title="Marché de Talensac",
        city="Nantes",
        country="France",
        category="gastronomie",
        candidate_images=test_candidates
    )
    
    print("\n" + "="*60)
    print("📊 RÉSULTAT")
    print("="*60 + "\n")
    
    if result:
        selected_url = result.get('selected_url', 'N/A')
        justification = result.get('justification', 'N/A')
        confidence = result.get('confidence', 0)
        
        print(f"✅ Image sélectionnée: {selected_url}")
        print(f"📝 Justification: {justification}")
        print(f"🎯 Confiance: {confidence}%\n")
        
        if 'mountain' in selected_url.lower() or 'desert' in selected_url.lower():
            print("❌ ÉCHEC: Paysage inapproprié sélectionné pour Nantes (ville de plaine) !")
            return False
        elif 'market' in selected_url.lower() or 'food' in selected_url.lower():
            print("✅ SUCCÈS: Image de marché/gastronomie sélectionnée !")
            return True
        else:
            print("⚠️ Résultat incertain")
            return None
    else:
        print("❌ Aucune image sélectionnée")
        return None

if __name__ == "__main__":
    try:
        result = asyncio.run(test_nantes_market())
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
