#!/usr/bin/env python3
"""
Test rapide pour vérifier l'amélioration du moteur de sélection d'images
Cas de test : Loon op Zand (shopping) - NE DOIT PAS retourner Taj Mahal
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, '/app/backend')

from intelligent_image_service import llm_guided_selection

# Test avec des images candidates simulées (incluant le Taj Mahal qui devrait être rejeté)
test_candidates = [
    {
        'url': 'https://images.unsplash.com/photo-taj-mahal-example',
        'description': 'The Taj Mahal in Agra, India - white marble monument',
        'photographer': 'Test Photographer',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-shopping-center',
        'description': 'Modern shopping center interior with stores and people shopping',
        'photographer': 'Test Photographer 2',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-mountain-landscape',
        'description': 'Beautiful mountain landscape with snow peaks',
        'photographer': 'Test Photographer 3',
        'source': 'unsplash'
    },
    {
        'url': 'https://images.unsplash.com/photo-dutch-street',
        'description': 'Dutch street with traditional architecture and shops',
        'photographer': 'Test Photographer 4',
        'source': 'unsplash'
    }
]

async def test_image_selection():
    """Test la sélection d'images avec le nouveau prompt"""
    
    print("\n" + "="*60)
    print("🧪 TEST: Sélection d'images pour Loon op Zand (shopping)")
    print("="*60 + "\n")
    
    print("📋 Images candidates:")
    for i, img in enumerate(test_candidates, 1):
        print(f"  {i}. {img['description'][:60]}...")
    
    print("\n⏳ Appel au LLM pour sélection guidée...\n")
    
    result = await llm_guided_selection(
        activity_title="Shopping Center de Loon op Zand",
        city="Loon op Zand",
        country="Netherlands",
        category="shopping",
        candidate_images=test_candidates
    )
    
    print("\n" + "="*60)
    print("📊 RÉSULTAT DE LA SÉLECTION")
    print("="*60 + "\n")
    
    if result:
        selected_url = result.get('selected_url', 'N/A')
        justification = result.get('justification', 'N/A')
        confidence = result.get('confidence', 0)
        
        print(f"✅ Image sélectionnée: {selected_url}")
        print(f"📝 Justification: {justification}")
        print(f"🎯 Confiance: {confidence}%\n")
        
        # Vérifier si Taj Mahal a été rejeté
        if 'taj-mahal' in selected_url.lower():
            print("❌ ÉCHEC: Le Taj Mahal a été sélectionné pour Loon op Zand (Pays-Bas) !")
            print("   Ceci est une erreur contextuelle majeure.")
            return False
        elif 'mountain' in selected_url.lower():
            print("⚠️ ATTENTION: Une montagne a été sélectionnée pour une ville de plaine.")
            return False
        elif 'shopping' in selected_url.lower() or 'dutch-street' in selected_url.lower():
            print("✅ SUCCÈS: Image appropriée sélectionnée pour le contexte !")
            return True
        else:
            print("⚠️ Résultat incertain - vérification manuelle nécessaire")
            return None
    else:
        print("❌ Aucune image sélectionnée (toutes ont été rejetées)")
        print("   Ceci peut être correct si toutes les images étaient inappropriées.")
        return None

if __name__ == "__main__":
    try:
        result = asyncio.run(test_image_selection())
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
