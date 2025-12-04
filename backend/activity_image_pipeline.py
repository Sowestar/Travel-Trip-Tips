"""
🎯 ACTIVITY IMAGE PIPELINE
Pipeline complet pour la sélection d'images d'activités avec validation stricte

Flux :
1. Récupérer plusieurs images candidates (Unsplash + Pexels)
2. Validation stricte via Vision LLM (règles expert humain)
3. Détection anti-doublons
4. Remplacement automatique si score < 75

Ce module intègre :
- intelligent_image_service.py (recherche multi-sources)
- strict_image_validator.py (validation expert)
- batch_duplicate_detector.py (anti-doublons)
"""

import asyncio
from typing import List, Dict, Optional
import logging

from intelligent_image_service import search_best_image
from strict_image_validator import strict_validate_image, batch_strict_validate
from batch_duplicate_detector import detect_duplicates_in_batch


async def get_validated_activity_images(
    activities: List[Dict],
    max_retries: int = 2
) -> List[Dict]:
    """
    Pipeline complet pour obtenir des images validées pour un batch d'activités
    
    Args:
        activities: [{
            'title': str,
            'description': str,
            'city': str,
            'country': str,
            'category': str
        }, ...]
        max_retries: Nombre de tentatives de remplacement par activité
    
    Returns:
        List[Dict]: Activités avec images validées
    """
    logging.info(f"\n🎯 PIPELINE DE VALIDATION D'IMAGES: {len(activities)} activités")
    logging.info("="*70)
    
    # Phase 1: Rechercher des images candidates pour chaque activité
    logging.info("\n📸 PHASE 1: Recherche d'images candidates...")
    
    enriched_activities = []
    
    for i, activity in enumerate(activities):
        logging.info(f"\n🔍 [{i+1}/{len(activities)}] {activity['title']}")
        
        # Rechercher 3-5 images candidates
        candidates = []
        
        # Essayer différentes recherches avec des requêtes variées
        for attempt in range(3):
            result = await search_best_image(
                title=activity['title'],
                city=activity.get('city', ''),
                country=activity.get('country', ''),
                tags=[activity.get('category', 'general')],
                diversity_index=attempt
            )
            
            if result.get('bestImage'):
                candidates.append({
                    'url': result['bestImage'],
                    'description': result.get('metadata', {}).get('description', 'No description'),
                    'alt_description': result.get('metadata', {}).get('alt_description', ''),
                    'source': result.get('metadata', {}).get('api_used', 'unknown')
                })
        
        if not candidates:
            logging.warning(f"  ⚠️ Aucune image candidate trouvée pour: {activity['title']}")
            # Utiliser une image de fallback
            candidates = [{
                'url': f"https://source.unsplash.com/800x600/?{activity.get('category', 'travel')},{activity.get('city', '')}",
                'description': f"Generic {activity.get('category', 'travel')} image",
                'source': 'fallback'
            }]
        
        activity['candidate_images'] = candidates
        enriched_activities.append(activity)
        
        logging.info(f"  ✅ {len(candidates)} image(s) candidate(s) trouvée(s)")
    
    # Phase 2: Validation stricte de chaque activité
    logging.info(f"\n🎯 PHASE 2: Validation stricte avec règles expert...")
    
    validated_activities = await batch_strict_validate(enriched_activities)
    
    # Phase 3: Détection de doublons entre toutes les activités
    logging.info(f"\n🔍 PHASE 3: Détection de doublons inter-activités...")
    
    activities_for_duplicate_check = [
        {
            'title': act['title'],
            'image_url': act['image_url'],
            'image_score': act['image_score']
        }
        for act in validated_activities
    ]
    
    duplicate_result = await detect_duplicates_in_batch(activities_for_duplicate_check)
    
    # Phase 4: Remplacer les images avec score < 75 ou doublons
    logging.info(f"\n🔧 PHASE 4: Remplacement des images problématiques...")
    
    activities_to_fix = set()
    
    # Identifier images de faible qualité
    for act in validated_activities:
        if act['needs_replacement']:
            idx = validated_activities.index(act)
            activities_to_fix.add(idx)
            logging.info(f"  ⚠️ À remplacer (score < 75): {act['title']} (score: {act['image_score']})")
    
    # Ajouter les doublons
    for idx in duplicate_result['activities_to_replace']:
        activities_to_fix.add(idx)
        logging.info(f"  ⚠️ À remplacer (doublon): {validated_activities[idx]['title']}")
    
    # Remplacer les images problématiques
    if activities_to_fix:
        logging.info(f"\n🔄 Remplacement de {len(activities_to_fix)} image(s)...")
        
        used_urls = {act['image_url'] for act in validated_activities}
        
        for idx in activities_to_fix:
            activity = validated_activities[idx]
            
            logging.info(f"\n  🔄 Tentative de remplacement: {activity['title']}")
            
            # Essayer de trouver une meilleure image
            for retry in range(max_retries):
                logging.info(f"    Tentative {retry + 1}/{max_retries}...")
                
                result = await search_best_image(
                    title=activity['title'],
                    city=activity.get('city', ''),
                    country=activity.get('country', ''),
                    tags=[activity.get('category', 'general')],
                    exclude_urls=list(used_urls),
                    diversity_index=retry + 10  # Offset pour éviter les mêmes résultats
                )
                
                if result.get('bestImage') and result['bestImage'] not in used_urls:
                    # Valider cette nouvelle image
                    new_validation = await strict_validate_image(
                        activity_name=activity['title'],
                        city=activity.get('city', ''),
                        country=activity.get('country', ''),
                        candidate_images=[{
                            'url': result['bestImage'],
                            'description': result.get('metadata', {}).get('description', '')
                        }]
                    )
                    
                    if new_validation['score'] >= 75:
                        # Image valide trouvée !
                        activity['image_url'] = new_validation['selected_image_url']
                        activity['image_score'] = new_validation['score']
                        activity['needs_replacement'] = False
                        activity['strict_validation'] = new_validation
                        
                        used_urls.add(new_validation['selected_image_url'])
                        
                        logging.info(f"    ✅ Nouvelle image validée (score: {new_validation['score']})")
                        break
                    else:
                        logging.info(f"    ⚠️ Image trouvée mais score insuffisant: {new_validation['score']}")
                else:
                    logging.info(f"    ⚠️ Image déjà utilisée ou introuvable")
            else:
                # Après max_retries, on garde la meilleure qu'on a même si < 75
                logging.warning(f"    ⚠️ Impossible de trouver une meilleure image, conservation de l'actuelle")
    
    # Statistiques finales
    final_scores = [act['image_score'] for act in validated_activities]
    avg_score = sum(final_scores) / len(final_scores) if final_scores else 0
    high_quality = len([s for s in final_scores if s >= 85])
    medium_quality = len([s for s in final_scores if 75 <= s < 85])
    low_quality = len([s for s in final_scores if s < 75])
    
    logging.info(f"\n" + "="*70)
    logging.info(f"📊 STATISTIQUES FINALES DU PIPELINE:")
    logging.info(f"  Total activités: {len(validated_activities)}")
    logging.info(f"  Score moyen: {avg_score:.1f}/100")
    logging.info(f"  ✅ Haute qualité (≥85): {high_quality}")
    logging.info(f"  ✅ Qualité acceptable (75-84): {medium_quality}")
    logging.info(f"  ⚠️ Qualité faible (<75): {low_quality}")
    logging.info(f"  🔍 Doublons éliminés: {len(duplicate_result['activities_to_replace'])}")
    logging.info("="*70)
    
    return validated_activities


async def get_single_validated_image(
    activity_title: str,
    city: str,
    country: str,
    category: str = 'general',
    description: str = ''
) -> Dict:
    """
    Obtenir une image validée pour une seule activité
    
    Returns: {
        'image_url': str,
        'score': float,
        'is_validated': bool,
        'validation_details': Dict
    }
    """
    logging.info(f"\n🎯 Recherche image validée pour: {activity_title}")
    
    # Rechercher plusieurs candidates
    candidates = []
    
    for attempt in range(3):
        result = await search_best_image(
            title=activity_title,
            city=city,
            country=country,
            tags=[category],
            diversity_index=attempt
        )
        
        if result.get('bestImage'):
            candidates.append({
                'url': result['bestImage'],
                'description': result.get('metadata', {}).get('description', 'No description')
            })
    
    if not candidates:
        logging.warning(f"  ⚠️ Aucune image candidate trouvée")
        return {
            'image_url': f"https://source.unsplash.com/800x600/?{category},{city}",
            'score': 0,
            'is_validated': False,
            'validation_details': {'reason': 'No candidates found'}
        }
    
    # Validation stricte
    validation = await strict_validate_image(
        activity_name=activity_title,
        city=city,
        country=country,
        candidate_images=candidates
    )
    
    return {
        'image_url': validation['selected_image_url'],
        'score': validation['score'],
        'is_validated': validation['score'] >= 75 and not validation['fallback'],
        'validation_details': validation
    }


# Test standalone
if __name__ == '__main__':
    async def test():
        # Test avec les activités du Caire Shopping
        activities = [
            {
                'title': 'Souk Khan el-Khalili - Marché Animé',
                'description': 'Explorez ce marché historique avec ses étals de souvenirs',
                'city': 'Cairo',
                'country': 'Egypt',
                'category': 'shopping'
            },
            {
                'title': 'City Stars Mall - Shopping Moderne',
                'description': 'Centre commercial moderne avec boutiques internationales',
                'city': 'Cairo',
                'country': 'Egypt',
                'category': 'shopping'
            }
        ]
        
        results = await get_validated_activity_images(activities)
        
        print("\n\n📄 RÉSUMÉ FINAL:")
        for act in results:
            print(f"\n  {act['title']}:")
            print(f"    URL: {act['image_url'][:60]}...")
            print(f"    Score: {act['image_score']}/100")
            print(f"    Validée: {'✅' if not act['needs_replacement'] else '⚠️'}")
    
    asyncio.run(test())
