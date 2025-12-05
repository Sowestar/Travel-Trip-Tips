"""
🔍 BATCH DUPLICATE DETECTOR
Détecte et élimine les doublons d'images dans un batch d'activités

Applique la règle anti-doublons :
- Détection via Perceptual Hashing (pHash) - Rapide et fiable
- Fallback : Vision LLM (comparaison 2 à 2) pour cas ambigus
- Garde l'image avec le meilleur score
- Élimine toutes les autres du groupe
"""

import asyncio
from typing import List, Dict, Tuple, Optional
from emergentintegrations.llm.chat import LlmChat, UserMessage
import os
import json
import re
import logging
from io import BytesIO

logger = logging.getLogger(__name__)

EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', '')

# Essayer d'importer les librairies de hashing
try:
    from PIL import Image
    import imagehash
    import requests
    PHASH_AVAILABLE = True
    logger.info("✅ Perceptual hashing available (PIL + imagehash)")
except ImportError:
    PHASH_AVAILABLE = False
    logger.warning("⚠️ Perceptual hashing not available - using LLM fallback only")


async def compute_phash(image_url: str, size: int = 8) -> Optional[str]:
    """
    Calcule le perceptual hash d'une image depuis une URL
    
    Args:
        image_url: URL de l'image
        size: Taille du hash (8 = 64 bits, 16 = 256 bits)
    
    Returns:
        str: Hash hexadécimal ou None si erreur
    """
    if not PHASH_AVAILABLE:
        return None
    
    try:
        # Télécharger l'image
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        # Ouvrir avec PIL
        img = Image.open(BytesIO(response.content))
        
        # Calculer le phash
        hash_value = imagehash.phash(img, hash_size=size)
        
        return str(hash_value)
    
    except Exception as e:
        logger.warning(f"⚠️ Erreur calcul phash pour {image_url[:50]}: {e}")
        return None


def hamming_distance(hash1: str, hash2: str) -> int:
    """
    Calcule la distance de Hamming entre deux hashes
    
    Args:
        hash1, hash2: Hashes hexadécimaux
    
    Returns:
        int: Nombre de bits différents
    """
    if not hash1 or not hash2 or len(hash1) != len(hash2):
        return 999  # Distance maximum si incomparable
    
    # Convertir hex en binaire et comparer
    distance = 0
    for char1, char2 in zip(hash1, hash2):
        # XOR des caractères hex
        xor = int(char1, 16) ^ int(char2, 16)
        # Compter les bits à 1
        distance += bin(xor).count('1')
    
    return distance


async def detect_duplicates_in_batch(
    activities: List[Dict],
    use_phash: bool = True,
    phash_threshold: int = 10,
    llm_fallback: bool = False
) -> Dict:
    """
    Détecte les doublons d'images dans un batch d'activités
    
    Args:
        activities: [{
            'title': str,
            'image_url': str,
            'image_score': float (optionnel)
        }, ...]
        use_phash: bool - Utiliser perceptual hashing (rapide)
        phash_threshold: int - Seuil de distance Hamming (0-64, défaut: 10)
        llm_fallback: bool - Utiliser LLM si pHash échoue
    
    Returns: {
        'duplicate_groups': [
            {
                'indices': [0, 2, 5],  # Indices des doublons
                'kept_index': 0,        # Celui avec le meilleur score
                'eliminated': [2, 5],   # À remplacer
                'method': 'phash'       # Méthode utilisée
            }
        ],
        'activities_to_replace': [2, 5, ...],
        'stats': {...}
    }
    """
    logger.info(f"\n🔍 DÉTECTION DOUBLONS BATCH: {len(activities)} activités")
    logger.info("="*70)
    
    duplicate_groups = []
    checked_pairs = set()
    
    # 1️⃣ MÉTHODE PERCEPTUAL HASHING (Rapide et fiable)
    if use_phash and PHASH_AVAILABLE:
        logger.info("🚀 Utilisation de Perceptual Hashing (pHash)")
        
        # Calculer les hashes pour toutes les images en parallèle
        hash_tasks = []
        for i, activity in enumerate(activities):
            hash_tasks.append(compute_phash(activity['image_url']))
        
        image_hashes = await asyncio.gather(*hash_tasks)
        
        # Stocker les hashes
        for i, hash_value in enumerate(image_hashes):
            activities[i]['phash'] = hash_value
            if hash_value:
                logger.info(f"  [{i+1}] {activities[i]['title'][:40]}... → {hash_value[:12]}...")
            else:
                logger.warning(f"  [{i+1}] {activities[i]['title'][:40]}... → ❌ Hash failed")
        
        # Comparer toutes les paires via Hamming distance
        for i in range(len(activities)):
            for j in range(i + 1, len(activities)):
                pair_key = (i, j)
                
                if pair_key in checked_pairs:
                    continue
                
                checked_pairs.add(pair_key)
                
                hash1 = activities[i].get('phash')
                hash2 = activities[j].get('phash')
                
                if not hash1 or not hash2:
                    logger.info(f"\n🔬 Paire {i+1} vs {j+1}: ⚠️ Hash manquant, skip")
                    continue
                
                # Calculer distance de Hamming
                distance = hamming_distance(hash1, hash2)
                
                # Distance faible = images similaires
                # Seuil typique: 0-5 = identiques, 6-10 = très similaires, 11-15 = similaires
                if distance <= phash_threshold:
                    similarity_percent = max(0, 100 - (distance * 10))  # Approximation
                    
                    logger.info(f"\n🔬 Paire {i+1} vs {j+1}:")
                    logger.info(f"  - {activities[i]['title'][:40]}...")
                    logger.info(f"  - {activities[j]['title'][:40]}...")
                    logger.info(f"  ⚠️ DOUBLON DÉTECTÉ (Hamming distance: {distance}, ~{similarity_percent}%)")
                    
                    # Trouver si déjà dans un groupe
                    found_group = None
                    for group in duplicate_groups:
                        if i in group['indices'] or j in group['indices']:
                            found_group = group
                            break
                    
                    if found_group:
                        # Ajouter au groupe existant
                        if i not in found_group['indices']:
                            found_group['indices'].append(i)
                        if j not in found_group['indices']:
                            found_group['indices'].append(j)
                    else:
                        # Créer nouveau groupe
                        duplicate_groups.append({
                            'indices': [i, j],
                            'hamming_distance': distance,
                            'similarity': similarity_percent,
                            'method': 'phash'
                        })
                else:
                    logger.debug(f"  Paire {i+1} vs {j+1}: Distance={distance} (différentes)")
    
    # 2️⃣ FALLBACK LLM (Si pHash désactivé ou échoué)
    elif llm_fallback:
        logger.info("🤖 Utilisation de Vision LLM (fallback)")
        
        for i in range(len(activities)):
            for j in range(i + 1, len(activities)):
                pair_key = (i, j)
                
                if pair_key in checked_pairs:
                    continue
                
                checked_pairs.add(pair_key)
                
                activity1 = activities[i]
                activity2 = activities[j]
                
                logger.info(f"\n🔬 Comparaison {i+1} vs {j+1}:")
                logger.info(f"  - {activity1['title'][:50]}...")
                logger.info(f"  - {activity2['title'][:50]}...")
                
                # Comparer via Vision LLM
                similarity = await compare_images_for_duplicates(
                    activity1['image_url'],
                    activity2['image_url'],
                    activity1['title'],
                    activity2['title']
                )
                
                if similarity >= 90:  # Seuil strict pour doublons
                    logger.info(f"  ⚠️ DOUBLON DÉTECTÉ (similarité: {similarity}%)")
                    
                    # Trouver si déjà dans un groupe
                    found_group = None
                    for group in duplicate_groups:
                        if i in group['indices'] or j in group['indices']:
                            found_group = group
                            break
                    
                    if found_group:
                        # Ajouter au groupe existant
                        if i not in found_group['indices']:
                            found_group['indices'].append(i)
                        if j not in found_group['indices']:
                            found_group['indices'].append(j)
                    else:
                        # Créer nouveau groupe
                        duplicate_groups.append({
                            'indices': [i, j],
                            'similarity': similarity,
                            'method': 'llm'
                        })
                else:
                    logger.info(f"  ✅ Images différentes (similarité: {similarity}%)")
    else:
        logger.warning("⚠️ Aucune méthode de détection disponible")
    
    # Pour chaque groupe, déterminer laquelle garder
    activities_to_replace = []
    
    for group in duplicate_groups:
        indices = group['indices']
        
        # Trier par score (si disponible)
        indices_with_scores = [
            (idx, activities[idx].get('image_score', 50))
            for idx in indices
        ]
        indices_with_scores.sort(key=lambda x: x[1], reverse=True)
        
        kept_index = indices_with_scores[0][0]
        eliminated = [idx for idx, _ in indices_with_scores[1:]]
        
        group['kept_index'] = kept_index
        group['eliminated'] = eliminated
        
        activities_to_replace.extend(eliminated)
        
        print(f"\n📋 Groupe de doublons:")
        for idx in indices:
            status = "✅ CONSERVÉE" if idx == kept_index else "❌ À REMPLACER"
            score = activities[idx].get('image_score', 'N/A')
            print(f"  [{idx+1}] {activities[idx]['title'][:40]}... (score: {score}) {status}")
    
    stats = {
        'total_activities': len(activities),
        'duplicate_groups': len(duplicate_groups),
        'total_duplicates': sum(len(g['eliminated']) for g in duplicate_groups),
        'unique_images': len(activities) - len(activities_to_replace),
        'method': 'phash' if (use_phash and PHASH_AVAILABLE) else ('llm' if llm_fallback else 'none'),
        'phash_available': PHASH_AVAILABLE
    }
    
    logger.info(f"\n" + "="*70)
    logger.info(f"📊 STATISTIQUES:")
    logger.info(f"  Total activités: {stats['total_activities']}")
    logger.info(f"  Groupes de doublons: {stats['duplicate_groups']}")
    logger.info(f"  Images dupliquées: {stats['total_duplicates']}")
    logger.info(f"  Images uniques: {stats['unique_images']}")
    logger.info(f"  Méthode: {stats['method']}")
    
    return {
        'duplicate_groups': duplicate_groups,
        'activities_to_replace': sorted(set(activities_to_replace)),
        'stats': stats
    }


async def compare_images_for_duplicates(
    image1_url: str,
    image2_url: str,
    title1: str,
    title2: str
) -> int:
    """
    Compare deux images pour détecter les doublons
    
    Returns: int (0-100) - Score de similarité
    """
    prompt = f"""Tu es un expert en détection de doublons d'images.

CONTEXTE :
- Image 1 : "{title1}"
- Image 2 : "{title2}"

RÈGLE ANTI-DOUBLONS :
Deux images sont considérées comme doublons si :
1. La description est identique ou quasi-identique (≥ 90% de similarité)
2. La scène est quasiment la même (même lieu, même sujet, même angle, même composition)
3. Les images semblent visuellement interchangeables pour un utilisateur final

TA MISSION :
Analyse les deux images et détermine si elles sont des doublons.

CRITÈRES DE NOTATION (0-100) :
- 90-100 : Doublons évidents (même scène, même composition, interchangeables)
- 70-89 : Très similaires (même lieu mais angles/moments différents)
- 50-69 : Similaires (même thème mais compositions distinctes)
- 30-49 : Peu similaires (thèmes proches mais visuels différents)
- 0-29 : Complètement différentes

RÉPONDS AU FORMAT JSON :
{{
  "similarity_score": 0-100,
  "are_duplicates": true/false (true si ≥ 90),
  "reason": "Explication brève et factuelle (max 2 phrases)"
}}

Réponds UNIQUEMENT le JSON."""

    try:
        import uuid
        llm_chat = LlmChat(
            session_id=str(uuid.uuid4()),
            system_message="Tu es un expert en détection de doublons.",
            api_key=EMERGENT_LLM_KEY
        )
        
        # Message avec les deux images
        content_parts = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": image1_url}},
            {"type": "image_url", "image_url": {"url": image2_url}}
        ]
        
        message = UserMessage(content=content_parts)
        
        response = await llm_chat.send_message_async(
            message,
            model="gpt-4o",
            temperature=0.2
        )
        
        # Parser JSON
        response_text = response.get('content', '')
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            return result.get('similarity_score', 0)
        else:
            return 0
    
    except Exception as e:
        print(f"    ❌ Erreur comparaison: {e}")
        return 0


# Test standalone
if __name__ == '__main__':
    async def test():
        # Simuler les 6 activités du Caire avec doublons
        activities = [
            {
                'title': 'Souk Khan el-Khalili - Marché Animé',
                'image_url': 'https://images.unsplash.com/photo-1539768942893-daf53e448371',
                'image_score': 85
            },
            {
                'title': 'Quartier Copte - Églises Historiques',
                'image_url': 'https://images.unsplash.com/photo-1568322445389-f64ac2515020',  # Pyramides
                'image_score': 60
            },
            {
                'title': 'Maison de la Culture - Espaces d\'Art',
                'image_url': 'https://images.unsplash.com/photo-1503177119275-0aa32b3a9368',
                'image_score': 75
            },
            {
                'title': 'Parc Al-Azhar - Évasion Verte',
                'image_url': 'https://images.unsplash.com/photo-1551801841-ecad875a5142',
                'image_score': 80
            },
            {
                'title': 'Balade au bord du Nil - Vues Panoramiques',
                'image_url': 'https://images.unsplash.com/photo-1568322445389-f64ac2515020',  # Même pyramides
                'image_score': 65
            },
            {
                'title': 'Musée d\'Art Égyptien - Culture et Histoire',
                'image_url': 'https://images.unsplash.com/photo-1568322445389-f64ac2515020',  # Même pyramides
                'image_score': 55
            }
        ]
        
        result = await detect_duplicates_in_batch(activities)
        
        print("\n\n📄 RÉSUMÉ:")
        print(f"  Activités à remplacer: {result['activities_to_replace']}")
        for group in result['duplicate_groups']:
            print(f"\n  Groupe doublon:")
            print(f"    - Indices: {group['indices']}")
            print(f"    - Conservé: {group['kept_index']}")
            print(f"    - Éliminés: {group['eliminated']}")
    
    asyncio.run(test())
