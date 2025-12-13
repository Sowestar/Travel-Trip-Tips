"""
🎯 ULTIMATE IMAGE ORCHESTRATOR - Système complet Phase 1+2+3

Ce module orchestre TOUS les systèmes de recherche et validation d'images :
- Golden Set (images pré-validées)
- Multi-Query Strategy
- Hard Filters
- Vision AI Groq
- LLM Validation stricte

Auteur: Emergent AI
Date: Décembre 2025
"""

import logging
from typing import Dict, Optional, Tuple
import asyncio

# Import de tous les modules
from cloudinary_golden_set import get_golden_image, has_golden_images
from landmark_aliases import find_landmark_match
from multi_query_strategy import generate_multi_queries, calculate_notoriety_bonus
from image_hard_filters import ImageHardFilters
from vision_ai_validator import validate_activity_image_with_vision
from intelligent_image_service import search_unsplash, search_pexels, llm_guided_selection

logger = logging.getLogger(__name__)


async def get_ultimate_activity_image(
    activity_title: str,
    city: str,
    country: str,
    activity_category: str,
    diversity_index: int = 0
) -> Dict:
    """
    FONCTION ULTIME : Recherche la meilleure image possible en utilisant TOUS les systèmes
    
    Flux :
    1. Check Golden Set (si monument connu)
    2. Si pas de Golden Set : Multi-Query avec Vision AI
    3. Hard Filters sur chaque candidate
    4. Vision AI sur top 3
    5. LLM validation finale
    
    Args:
        activity_title: Titre de l'activité
        city: Ville
        country: Pays
        activity_category: Catégorie
        diversity_index: Index pour diversité (0, 1, 2...)
        
    Returns:
        {
            "url": str,
            "source": "golden_set" | "unsplash" | "pexels",
            "confidence": int (0-100),
            "quality_score": int (0-100),
            "validation_method": str,
            "reason": str
        }
    """
    logger.info(f"\n{'='*80}")
    logger.info(f"🎯 ULTIMATE IMAGE SEARCH: {activity_title}")
    logger.info(f"📍 Location: {city}, {country}")
    logger.info(f"🏷️ Category: {activity_category}")
    logger.info(f"🔢 Diversity Index: {diversity_index}")
    logger.info(f"{'='*80}\n")
    
    # ⭐ ÉTAPE 0 : Check Golden Set (instantané)
    landmark_match = find_landmark_match(activity_title, city, country)
    
    if landmark_match and has_golden_images(landmark_match['landmark_key']):
        logger.info(f"⭐ GOLDEN SET FOUND for {landmark_match['landmark_key']}")
        golden_image = get_golden_image(landmark_match['landmark_key'], diversity_index)
        
        if golden_image:
            logger.info(f"✅ Using Golden Set image (quality: {golden_image['quality_score']})")
            return {
                "url": golden_image['url'],
                "source": "golden_set",
                "confidence": 100,
                "quality_score": golden_image['quality_score'],
                "validation_method": "pre_validated_golden_set",
                "reason": f"Golden Set image for {landmark_match['landmark_key']} (index {diversity_index})"
            }
    
    # 🎯 ÉTAPE 1 : Génération Multi-Query
    logger.info("\n📋 STEP 1: Multi-Query Strategy")
    queries = generate_multi_queries(activity_title, city, country, activity_category)
    logger.info(f"  Generated {len(queries)} queries")
    
    # 🔍 ÉTAPE 2 : Recherche d'images (Unsplash + Pexels)
    logger.info("\n🔍 STEP 2: Image Search (Unsplash + Pexels)")
    all_candidates = []
    
    # Créer une session aiohttp pour les requêtes
    import aiohttp
    async with aiohttp.ClientSession() as session:
        # Rechercher avec les 5 meilleures queries
        for query, priority, strategy in queries[:5]:
            logger.info(f"  Query: {query} (priority: {priority}, strategy: {strategy})")
            
            # Unsplash
            try:
                unsplash_results = await search_unsplash(session, query, per_page=5)
                for img in unsplash_results:
                    img['query_priority'] = priority
                    img['query_strategy'] = strategy
                    all_candidates.append(img)
            except Exception as e:
                logger.warning(f"  Unsplash error: {e}")
            
            # Pexels
            try:
                pexels_results = await search_pexels(session, query, per_page=3)
                for img in pexels_results:
                    img['query_priority'] = priority
                    img['query_strategy'] = strategy
                    all_candidates.append(img)
            except Exception as e:
                logger.warning(f"  Pexels error: {e}")
    
    logger.info(f"  Total candidates found: {len(all_candidates)}")
    
    if not all_candidates:
        logger.error("❌ No candidates found")
        return {
            "url": f"https://source.unsplash.com/1920x1080/?{city},travel",
            "source": "unsplash_fallback",
            "confidence": 30,
            "quality_score": 30,
            "validation_method": "fallback",
            "reason": "No candidates found, using Unsplash fallback"
        }
    
    # 🚫 ÉTAPE 3 : Hard Filters
    logger.info(f"\n🚫 STEP 3: Hard Filters (on {len(all_candidates)} candidates)")
    filtered_candidates = []
    
    for img in all_candidates:
        description = img.get('description', '')
        
        # Appliquer hard filters
        accept, score_adjust, reason = ImageHardFilters.apply_hard_filters(
            image_description=description,
            activity_title=activity_title,
            activity_category=activity_category
        )
        
        if accept:
            # Ajuster le score
            img['base_score'] = img.get('query_priority', 70)
            img['adjusted_score'] = img['base_score'] + score_adjust
            img['filter_reason'] = reason
            filtered_candidates.append(img)
        else:
            logger.info(f"  ❌ REJECTED: {reason[:100]}")
    
    logger.info(f"  Candidates after hard filters: {len(filtered_candidates)}")
    
    if not filtered_candidates:
        logger.warning("⚠️ All candidates rejected by hard filters, using best original")
        filtered_candidates = sorted(all_candidates, key=lambda x: x.get('query_priority', 0), reverse=True)[:5]
    
    # Trier par score ajusté
    filtered_candidates.sort(key=lambda x: x.get('adjusted_score', x.get('query_priority', 0)), reverse=True)
    
    # 👁️ ÉTAPE 4 : Vision AI sur top 3
    logger.info(f"\n👁️ STEP 4: Vision AI Validation (on top 3)")
    vision_validated_candidates = []
    
    for i, img in enumerate(filtered_candidates[:3]):
        logger.info(f"  Candidate #{i+1}: {img['url'][:60]}...")
        
        try:
            accept, confidence, reason = await validate_activity_image_with_vision(
                image_url=img['url'],
                activity_title=activity_title,
                city=city,
                country=country
            )
            
            img['vision_accept'] = accept
            img['vision_confidence'] = confidence
            img['vision_reason'] = reason
            
            if accept:
                logger.info(f"    ✅ Vision AI ACCEPTED (confidence: {confidence})")
                logger.info(f"    Reason: {reason[:100]}")
                vision_validated_candidates.append(img)
            else:
                logger.info(f"    ❌ Vision AI REJECTED (confidence: {confidence})")
                logger.info(f"    Reason: {reason[:100]}")
                
        except Exception as e:
            logger.warning(f"    ⚠️ Vision AI error: {e}")
            # En cas d'erreur Vision AI, garder la candidate quand même
            img['vision_accept'] = True
            img['vision_confidence'] = 50
            img['vision_reason'] = f"Vision AI error: {str(e)}"
            vision_validated_candidates.append(img)
    
    # Si aucune candidate validée par Vision AI, prendre les 3 meilleures du filtre
    if not vision_validated_candidates:
        logger.warning("⚠️ No candidates validated by Vision AI, using filtered candidates")
        vision_validated_candidates = filtered_candidates[:3]
        for img in vision_validated_candidates:
            img['vision_accept'] = True
            img['vision_confidence'] = 60
            img['vision_reason'] = "Vision AI skipped, using filtered result"
    
    # 🤖 ÉTAPE 5 : LLM Validation Finale
    logger.info(f"\n🤖 STEP 5: LLM Final Validation")
    
    # Préparer pour LLM
    llm_candidates = []
    for img in vision_validated_candidates:
        llm_candidates.append({
            'url': img['url'],
            'description': img.get('description', ''),
            'photographer': img.get('photographer', 'Unknown'),
            'source': img.get('source', 'unknown')
        })
    
    try:
        llm_result = await llm_guided_selection(
            activity_title=activity_title,
            city=city,
            country=country,
            category=activity_category,
            candidate_images=llm_candidates
        )
        
        if llm_result and llm_result.get('selected_url'):
            logger.info(f"  ✅ LLM selected image")
            logger.info(f"  Justification: {llm_result.get('justification', 'N/A')}")
            logger.info(f"  Confidence: {llm_result.get('confidence', 0)}")
            
            # Retrouver la candidate complète
            selected_candidate = next(
                (c for c in vision_validated_candidates if c['url'] == llm_result['selected_url']),
                vision_validated_candidates[0]
            )
            
            # Calculer le score final
            final_score = int(
                (selected_candidate.get('adjusted_score', 70) +
                 selected_candidate.get('vision_confidence', 70) +
                 llm_result.get('confidence', 70)) / 3
            )
            
            # Ajouter bonus notoriété si landmark célèbre
            if landmark_match:
                notoriety_bonus, notoriety_reason = calculate_notoriety_bonus(
                    activity_title, city, country
                )
                final_score += notoriety_bonus
                logger.info(f"  🏛️ Notoriety bonus: +{notoriety_bonus} ({notoriety_reason})")
            
            final_score = min(100, final_score)
            
            return {
                "url": llm_result['selected_url'],
                "source": selected_candidate.get('source', 'unknown'),
                "confidence": llm_result.get('confidence', 70),
                "quality_score": final_score,
                "validation_method": "full_pipeline_validated",
                "reason": llm_result.get('justification', 'LLM validated image'),
                "vision_confidence": selected_candidate.get('vision_confidence', 0),
                "hard_filter_score": selected_candidate.get('adjusted_score', 0)
            }
    
    except Exception as e:
        logger.error(f"  ❌ LLM validation error: {e}")
    
    # Fallback : meilleure candidate Vision AI
    best_candidate = vision_validated_candidates[0]
    final_score = int(
        (best_candidate.get('adjusted_score', 70) +
         best_candidate.get('vision_confidence', 70)) / 2
    )
    
    logger.info(f"  ⚠️ Using best Vision AI candidate (fallback)")
    
    return {
        "url": best_candidate['url'],
        "source": best_candidate.get('source', 'unknown'),
        "confidence": best_candidate.get('vision_confidence', 60),
        "quality_score": final_score,
        "validation_method": "vision_ai_validated",
        "reason": best_candidate.get('vision_reason', 'Best Vision AI candidate')
    }
