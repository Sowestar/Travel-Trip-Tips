"""
Test complet du système intelligent d'images :
1. Recherche intelligente
2. Validation IA
3. Détection doublons
4. Auto-correction
"""

import asyncio
from intelligent_image_service import search_diverse_images_batch
from ai_image_validator import validate_activity_images_batch, auto_fix_low_quality_and_duplicates

async def test_full_workflow():
    print("🧪 TEST COMPLET DU SYSTÈME D'IMAGES\n")
    print("="*60)
    
    # Activités de test (Égypte - cas avec doublons connus)
    activities = [
        {
            'title': 'Pyramides de Gizeh - structure majestueuse',
            'description': 'Découvrez les pyramides emblématiques',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['culture', 'histoire']
        },
        {
            'title': 'Musée Égyptien - trésors anciens',
            'description': 'Explorez les antiquités égyptiennes',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['culture', 'musée']
        },
        {
            'title': 'Mosquée Mohammed Ali - architecture incroyable',
            'description': 'Admirez l\'architecture ottomane',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['culture', 'architecture']
        },
        {
            'title': 'Khan el-Khalili - souk vibrant',
            'description': 'Parcourez le marché historique',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['shopping', 'culture']
        },
        {
            'title': 'Parc Al-Azhar - oasis de verdure',
            'description': 'Détendez-vous dans ce parc urbain',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['nature', 'détente']
        },
        {
            'title': 'Nile Corniche - promenade au bord du Nil',
            'description': 'Promenez-vous le long du fleuve',
            'city': 'Cairo',
            'country': 'Egypt',
            'tags': ['nature', 'promenade']
        }
    ]
    
    # ÉTAPE 1: Recherche d'images diversifiées
    print("\n📍 ÉTAPE 1: RECHERCHE D'IMAGES INTELLIGENTES")
    print("="*60)
    activities_with_images = await search_diverse_images_batch(activities)
    
    # Afficher résultats
    print("\n📊 Résultats recherche:")
    for i, act in enumerate(activities_with_images):
        print(f"  {i+1}. {act['title']}")
        if act.get('image_url'):
            print(f"     ✅ {act['image_url'][:70]}...")
            print(f"     📊 Score: {act.get('image_metadata', {}).get('score', 'N/A')}")
        else:
            print(f"     ❌ Aucune image")
    
    # ÉTAPE 2: Validation IA + Détection doublons
    print("\n\n📍 ÉTAPE 2: VALIDATION IA + DÉTECTION DOUBLONS")
    print("="*60)
    validation = await validate_activity_images_batch(activities_with_images)
    
    # Afficher stats
    print("\n📊 STATISTIQUES DE VALIDATION:")
    print(f"  Total: {validation['stats']['total']}")
    print(f"  ✅ Haute qualité (≥80): {validation['stats']['high_quality']}")
    print(f"  ⚠️ Qualité moyenne (70-79): {validation['stats']['medium_quality']}")
    print(f"  ❌ Basse qualité (<70): {validation['stats']['low_quality']}")
    print(f"  🔄 Doublons détectés: {validation['stats']['duplicates']}")
    
    # Détails doublons
    if validation['duplicates']:
        print("\n🔍 DÉTAILS DOUBLONS:")
        for dup in validation['duplicates']:
            idx1, idx2, similarity = dup
            print(f"  ⚠️ Similarité {similarity}/100:")
            print(f"     - [{idx1}] {activities_with_images[idx1]['title']}")
            print(f"     - [{idx2}] {activities_with_images[idx2]['title']}")
    
    # Détails basse qualité
    if validation['low_quality']:
        print("\n⚠️ IMAGES BASSE QUALITÉ:")
        for idx in validation['low_quality']:
            act = validation['validated'][idx]
            val = act['validation']
            print(f"  [{idx}] {act['title']}")
            print(f"     Score: {val['score']}/100")
            print(f"     Raison: {val['reason']}")
    
    # ÉTAPE 3: Auto-correction
    if validation['low_quality'] or validation['duplicates']:
        print("\n\n📍 ÉTAPE 3: AUTO-CORRECTION")
        print("="*60)
        
        from intelligent_image_service import search_best_image
        
        corrected = await auto_fix_low_quality_and_duplicates(
            activities_with_images,
            validation,
            search_best_image
        )
        
        print("\n✅ CORRECTION TERMINÉE")
        print("\n📊 Résultats finaux:")
        for i, act in enumerate(corrected):
            print(f"  {i+1}. {act['title']}")
            print(f"     {act.get('image_url', 'NO IMAGE')[:70]}...")
    else:
        print("\n✅ Aucune correction nécessaire - toutes les images sont de bonne qualité!")
    
    print("\n" + "="*60)
    print("✅ TEST TERMINÉ")


if __name__ == '__main__':
    asyncio.run(test_full_workflow())
