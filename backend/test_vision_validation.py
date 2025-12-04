"""
🧪 Test Vision Validation - Cas réels

Ce script teste la validation vision avec des cas concrets
"""

import asyncio
from vision_validator_strict import validate_image_with_vision
import json

async def test_vision_validation():
    """Test avec plusieurs images réelles"""
    
    print("="*70)
    print("🧪 TEST VISION VALIDATION")
    print("="*70)
    print()
    
    # Test 1 : Image correcte de Trevi
    print("Test 1 : Fontaine de Trevi (image correcte)")
    print("-"*70)
    result1 = await validate_image_with_vision(
        image_url="https://images.unsplash.com/photo-1552832230-c0197dd311b5",
        activity_name="Fontaine de Trevi - œuvre baroque",
        city="Rome",
        country="Italy",
        aliases=["Trevi Fountain"]
    )
    print(json.dumps(result1, indent=2))
    print()
    
    # Test 2 : Image correcte du Colisée
    print("Test 2 : Colisée (image correcte)")
    print("-"*70)
    result2 = await validate_image_with_vision(
        image_url="https://images.unsplash.com/photo-1552832230-c0197dd311b5",
        activity_name="Colisée - amphithéâtre majestueux",
        city="Rome",
        country="Italy",
        aliases=["Colosseum", "Colosseo"]
    )
    print(json.dumps(result2, indent=2))
    print()
    
    # Test 3 : Image INCORRECTE (photo générique de restaurant)
    print("Test 3 : Marché Campo de' Fiori (image INCORRECTE - restaurant générique)")
    print("-"*70)
    result3 = await validate_image_with_vision(
        image_url="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4",
        activity_name="Marché de Campo de' Fiori - couleurs et saveurs",
        city="Rome",
        country="Italy",
        aliases=["Campo de Fiori Market"]
    )
    print(json.dumps(result3, indent=2))
    print()
    
    # Résumé
    print("="*70)
    print("📊 RÉSUMÉ")
    print("="*70)
    print(f"Test 1 (Trevi): {'✅ ACCEPT' if result1['accept'] else '❌ REJECT'} (score: {result1['final_score']})")
    print(f"Test 2 (Colisée): {'✅ ACCEPT' if result2['accept'] else '❌ REJECT'} (score: {result2['final_score']})")
    print(f"Test 3 (Restaurant): {'✅ ACCEPT' if result3['accept'] else '❌ REJECT'} (score: {result3['final_score']})")
    print()
    
    # Vérifier que le système fonctionne correctement
    if result1['accept'] and result2['accept'] and not result3['accept']:
        print("✅ SUCCÈS : Le système valide correctement les bonnes images et rejette les mauvaises")
    else:
        print("⚠️ ATTENTION : Résultats inattendus")


if __name__ == '__main__':
    asyncio.run(test_vision_validation())
