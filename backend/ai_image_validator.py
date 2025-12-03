"""
🤖 AI IMAGE VALIDATOR
Validation intelligente des images d'activités via Vision LLM

Fonctionnalités :
- Vérification pertinence photo vs description (Vision AI)
- Détection de doublons visuels (similarity check)
- Scoring de qualité (0-100)
- Remplacement automatique si score < 70
"""

import os
import asyncio
import aiohttp
from typing import List, Dict, Optional, Tuple
import hashlib
from urllib.parse import urlparse
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Configuration
EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', '')


async def validate_image_relevance(
    image_url: str,
    activity_title: str,
    activity_description: str,
    city: str,
    country: str
) -> Dict:
    """
    Valide la pertinence d'une image via Vision LLM
    
    Returns: {
        'is_relevant': bool,
        'score': int (0-100),
        'reason': str,
        'suggestions': List[str]
    }
    """
    print(f"\n🤖 Validation IA de l'image pour: {activity_title}")
    
    # Prompt pour le LLM avec vision
    prompt = f"""Tu es un expert en validation d'images pour des activités touristiques.

**ACTIVITÉ:**
- Titre: {activity_title}
- Description: {activity_description}
- Lieu: {city}, {country}

**IMAGE À ANALYSER:**
URL: {image_url}

**TA MISSION:**
1. Analyse l'image attentivement
2. Détermine si elle correspond bien à l'activité décrite
3. Score la pertinence de 0 à 100:
   - 90-100: Parfaite correspondance (lieu exact, contexte parfait)
   - 70-89: Bonne correspondance (thème cohérent, lieu similaire)
   - 50-69: Correspondance moyenne (thème OK mais contexte différent)
   - 30-49: Faible correspondance (vague lien thématique)
   - 0-29: Aucune correspondance (complètement hors sujet)

4. Si score < 70, explique pourquoi et suggère ce qu'il faudrait comme image

**RÉPONDS AU FORMAT JSON:**
{{
  "score": <0-100>,
  "is_relevant": <true si score >= 70>,
  "description_image": "<Description détaillée de ce que tu vois>",
  "correspondance": "<Explique si ça correspond à l'activité>",
  "reason": "<Raison du score>",
  "suggestions": ["<suggestion 1>", "<suggestion 2>"]
}}

Réponds UNIQUEMENT le JSON, rien d'autre."""

    try:
        # Utiliser Emergent LLM avec vision
        import uuid
        llm_chat = LlmChat(
            session_id=str(uuid.uuid4()),
            system_message="Tu es un expert en validation d'images pour activités touristiques.",
            api_key=EMERGENT_LLM_KEY
        )
        
        # Message avec image (format multimodal)
        message = UserMessage(
            content=[
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}}
            ]
        )
        
        # Envoyer avec modèle vision
        response = await llm_chat.send_message_async(
            message,
            model="gpt-4o",
            temperature=0.3
        )
        
        # Parser la réponse JSON
        import json
        import re
        
        # Extraire JSON de la réponse
        response_text = response.get('content', '')
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            
            print(f"  📊 Score: {result['score']}/100")
            print(f"  ✅ Pertinent: {result['is_relevant']}")
            print(f"  💬 Raison: {result['reason']}")
            
            return result
        else:
            print(f"  ❌ Erreur parsing JSON: {response_text}")
            return {
                'is_relevant': True,  # Par défaut on garde
                'score': 60,
                'reason': 'Erreur parsing réponse LLM',
                'suggestions': []
            }
    
    except Exception as e:
        print(f"  ❌ Erreur validation LLM: {e}")
        return {
            'is_relevant': True,  # Par défaut on garde
            'score': 60,
            'reason': f'Erreur technique: {str(e)}',
            'suggestions': []
        }


def compute_image_hash(image_url: str) -> str:
    """
    Compute un hash simple de l'URL pour détecter les doublons exacts
    """
    return hashlib.md5(image_url.encode()).hexdigest()


async def compare_images_similarity(
    image1_url: str,
    image2_url: str,
    title1: str,
    title2: str
) -> Dict:
    """
    Compare deux images visuellement via Vision LLM
    
    Returns: {
        'are_similar': bool,
        'similarity_score': int (0-100),
        'reason': str
    }
    """
    prompt = f"""Tu compares deux images d'activités touristiques.

**IMAGE 1:** {title1}
URL: {image1_url}

**IMAGE 2:** {title2}
URL: {image2_url}

**TA MISSION:**
Détermine si ces deux images sont visuellement similaires ou identiques.

**CRITÈRES:**
- 90-100: Identiques ou quasi-identiques (même photo, même angle, même lieu, même composition)
- 70-89: Très similaires (même lieu, angle proche, compositions similaires)
- 50-69: Moyennement similaires (même type de sujet, mais lieux/angles différents)
- 30-49: Peu similaires (thèmes proches mais visuels différents)
- 0-29: Complètement différentes

**RÉPONDS AU FORMAT JSON:**
{{
  "similarity_score": <0-100>,
  "are_similar": <true si score >= 70>,
  "description_image1": "<Ce que tu vois dans image 1>",
  "description_image2": "<Ce que tu vois dans image 2>",
  "reason": "<Pourquoi elles sont similaires ou différentes>"
}}

Réponds UNIQUEMENT le JSON."""

    try:
        import uuid
        llm_chat = LlmChat(
            session_id=str(uuid.uuid4()),
            system_message="Tu es un expert en analyse d'images.",
            api_key=EMERGENT_LLM_KEY
        )
        
        # Message avec les deux images
        message = UserMessage(
            content=[
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image1_url}},
                {"type": "image_url", "image_url": {"url": image2_url}}
            ]
        )
        
        response = await llm_chat.send_message_async(
            message,
            model="gpt-4o",
            temperature=0.3
        )
        
        # Parser JSON
        import json
        import re
        
        response_text = response.get('content', '')
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            return result
        else:
            return {
                'are_similar': False,
                'similarity_score': 0,
                'reason': 'Erreur parsing réponse LLM'
            }
    
    except Exception as e:
        print(f"    ❌ Erreur comparaison: {e}")
        return {
            'are_similar': False,
            'similarity_score': 0,
            'reason': f'Erreur: {str(e)}'
        }


async def detect_visual_duplicates(
    images: List[Dict[str, str]]
) -> List[Tuple[int, int, int]]:
    """
    Détecte les doublons visuels parmi une liste d'images
    Utilise URL hash + Vision LLM pour comparaison intelligente
    
    Args:
        images: [{'url': str, 'title': str}, ...]
    
    Returns:
        List of tuples (index1, index2, similarity_score) representing duplicate pairs
    """
    print(f"\n🔍 Détection de doublons parmi {len(images)} images...")
    
    duplicates = []
    
    # 1. Détection doublons exacts (même URL)
    seen_hashes = {}
    for i, img in enumerate(images):
        img_hash = compute_image_hash(img['url'])
        
        if img_hash in seen_hashes:
            duplicate_index = seen_hashes[img_hash]
            duplicates.append((duplicate_index, i, 100))
            print(f"  ⚠️ Doublon EXACT: '{images[duplicate_index]['title']}' = '{img['title']}'")
        else:
            seen_hashes[img_hash] = i
    
    # 2. Comparaison visuelle via LLM (pour détecter photos similaires)
    print(f"  🤖 Comparaison visuelle IA entre {len(images)} images...")
    
    # Comparer chaque paire d'images (optimisé : ne comparer que si pas déjà identifiées comme doublons exacts)
    compared_pairs = set()
    
    for i in range(len(images)):
        for j in range(i + 1, len(images)):
            # Skip si déjà identifié comme doublon exact
            if any((i == d[0] and j == d[1]) or (j == d[0] and i == d[1]) for d in duplicates):
                continue
            
            # Limiter le nombre de comparaisons (max 15 paires pour 6 images)
            if len(compared_pairs) >= 15:
                break
            
            compared_pairs.add((i, j))
            
            print(f"    🔬 Comparaison: '{images[i]['title']}' vs '{images[j]['title']}'")
            
            comparison = await compare_images_similarity(
                images[i]['url'],
                images[j]['url'],
                images[i]['title'],
                images[j]['title']
            )
            
            similarity = comparison.get('similarity_score', 0)
            
            if similarity >= 70:  # Seuil de similarité
                duplicates.append((i, j, similarity))
                print(f"      ⚠️ SIMILAIRE (score: {similarity}/100): {comparison.get('reason', '')}")
            else:
                print(f"      ✅ Différentes (score: {similarity}/100)")
    
    if not duplicates:
        print("  ✅ Aucun doublon détecté")
    else:
        print(f"  ⚠️ {len(duplicates)} doublon(s) trouvé(s)")
    
    return duplicates


async def validate_activity_images_batch(
    activities: List[Dict]
) -> Dict:
    """
    Valide un batch d'activités avec leurs images
    
    Args:
        activities: [{
            'title': str,
            'description': str,
            'city': str,
            'country': str,
            'image_url': str
        }, ...]
    
    Returns: {
        'validated': List[Dict],  # Activités avec validation
        'duplicates': List[Tuple[int, int]],
        'low_quality': List[int],  # Index des images score < 70
        'suggestions': Dict[int, List[str]]  # Suggestions par index
    }
    """
    print(f"\n🎯 Validation de {len(activities)} activités...")
    
    # 1. Détecter doublons
    images_for_duplicate_check = [
        {'url': act['image_url'], 'title': act['title']}
        for act in activities
    ]
    duplicates = await detect_visual_duplicates(images_for_duplicate_check)
    
    # 2. Valider chaque image
    validated = []
    low_quality = []
    suggestions = {}
    
    for i, activity in enumerate(activities):
        validation = await validate_image_relevance(
            image_url=activity['image_url'],
            activity_title=activity['title'],
            activity_description=activity.get('description', ''),
            city=activity.get('city', ''),
            country=activity.get('country', '')
        )
        
        activity_with_validation = {
            **activity,
            'validation': validation
        }
        validated.append(activity_with_validation)
        
        # Marquer les basses qualités
        if validation['score'] < 70:
            low_quality.append(i)
            suggestions[i] = validation.get('suggestions', [])
            print(f"  ⚠️ Image de faible qualité: {activity['title']} (score: {validation['score']})")
    
    return {
        'validated': validated,
        'duplicates': duplicates,
        'low_quality': low_quality,
        'suggestions': suggestions,
        'stats': {
            'total': len(activities),
            'high_quality': len([v for v in validated if v['validation']['score'] >= 80]),
            'medium_quality': len([v for v in validated if 70 <= v['validation']['score'] < 80]),
            'low_quality': len(low_quality),
            'duplicates': len(duplicates)
        }
    }


async def auto_fix_low_quality_and_duplicates(
    activities: List[Dict],
    validation_result: Dict,
    search_best_image_func
) -> List[Dict]:
    """
    Remplace automatiquement les images de faible qualité ET les doublons
    
    Args:
        activities: Liste des activités
        validation_result: Résultat de validate_activity_images_batch
        search_best_image_func: Fonction de recherche d'images (intelligent_image_service)
    
    Returns:
        List[Dict]: Activités avec images corrigées
    """
    print(f"\n🔧 Auto-correction images...")
    print(f"  - {len(validation_result['low_quality'])} images de faible qualité")
    print(f"  - {len(validation_result['duplicates'])} doublons détectés")
    
    fixed_activities = activities.copy()
    used_urls = [act['image_url'] for act in fixed_activities]
    
    # 1. Corriger les images de faible qualité
    for idx in validation_result['low_quality']:
        activity = fixed_activities[idx]
        
        print(f"\n  🔄 Remplacement image faible qualité: {activity['title']}")
        
        # Exclure toutes les URLs déjà utilisées
        exclude = [url for i, url in enumerate(used_urls) if i != idx]
        
        # Rechercher nouvelle image
        new_image_result = await search_best_image_func(
            title=activity['title'],
            city=activity.get('city', ''),
            country=activity.get('country', ''),
            tags=activity.get('tags', []),
            exclude_urls=exclude
        )
        
        if new_image_result.get('bestImage'):
            old_url = activity['image_url']
            new_url = new_image_result['bestImage']
            
            fixed_activities[idx]['image_url'] = new_url
            fixed_activities[idx]['image_metadata'] = new_image_result.get('metadata', {})
            used_urls[idx] = new_url
            
            print(f"    ✅ Nouvelle image: {new_url[:60]}...")
            print(f"    📊 Score: {new_image_result['metadata'].get('score', 'N/A')}")
        else:
            print(f"    ⚠️ Aucune alternative trouvée")
    
    # 2. Corriger les doublons (garder le premier, remplacer les suivants)
    for dup in validation_result['duplicates']:
        idx1, idx2, similarity = dup
        
        # Remplacer l'image du 2ème (idx2)
        activity = fixed_activities[idx2]
        
        print(f"\n  🔄 Remplacement doublon: {activity['title']} (similarité: {similarity}/100)")
        
        # Exclure toutes les URLs utilisées
        exclude = [url for i, url in enumerate(used_urls) if i != idx2]
        
        new_image_result = await search_best_image_func(
            title=activity['title'],
            city=activity.get('city', ''),
            country=activity.get('country', ''),
            tags=activity.get('tags', []),
            exclude_urls=exclude
        )
        
        if new_image_result.get('bestImage'):
            new_url = new_image_result['bestImage']
            
            fixed_activities[idx2]['image_url'] = new_url
            fixed_activities[idx2]['image_metadata'] = new_image_result.get('metadata', {})
            used_urls[idx2] = new_url
            
            print(f"    ✅ Nouvelle image: {new_url[:60]}...")
        else:
            print(f"    ⚠️ Aucune alternative trouvée")
    
    return fixed_activities


# Test standalone
if __name__ == '__main__':
    async def test():
        # Test avec une activité
        activities = [
            {
                'title': 'Central Park - oasis urbaine',
                'description': 'Profitez d\'une pause nature en plein cœur de Manhattan',
                'city': 'New York',
                'country': 'USA',
                'image_url': 'https://images.unsplash.com/photo-1520483601560-905d60d8c36c'  # Grand Central Terminal
            },
            {
                'title': 'High Line - parc surélevé',
                'description': 'Promenade dans un parc urbain unique construit sur une ancienne voie ferrée',
                'city': 'New York',
                'country': 'USA',
                'image_url': 'https://images.unsplash.com/photo-1568515387631-8b650bbcdb90'
            }
        ]
        
        result = await validate_activity_images_batch(activities)
        
        print("\n📊 RÉSULTAT FINAL:")
        print(f"  Total: {result['stats']['total']}")
        print(f"  Haute qualité: {result['stats']['high_quality']}")
        print(f"  Qualité moyenne: {result['stats']['medium_quality']}")
        print(f"  Basse qualité: {result['stats']['low_quality']}")
        print(f"  Doublons: {result['stats']['duplicates']}")
    
    asyncio.run(test())
