"""
🎯 STRICT IMAGE VALIDATOR
Validation ultra-rigoureuse selon le cadre expert humain

Applique les règles d'un expert en sélection iconographique :
- Vérifications éliminatoires strictes
- Notation pondérée (activité 60%, géographie 25%, qualité 15%)
- Seuil minimal : 75/100
- Aucune spéculation, seulement des faits
"""

import asyncio
from typing import List, Dict, Optional
from emergentintegrations.llm.chat import LlmChat, UserMessage
import os
import json
import re

EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', '')


async def strict_validate_image(
    activity_name: str,
    city: str,
    country: str,
    candidate_images: List[Dict[str, str]]
) -> Dict:
    """
    Validation ultra-stricte d'images selon le cadre expert
    
    Args:
        activity_name: Nom de l'activité (ex: "Souks de Marrakech - labyrinthe vivant")
        city: Ville (ex: "Marrakech")
        country: Pays (ex: "Morocco")
        candidate_images: [{'url': str, 'description': str}, ...]
    
    Returns: {
        'selected_image_url': str,
        'score': float,
        'fallback': bool,
        'reason': str,
        'all_scores': List[Dict]  # Détails par image
    }
    """
    print(f"\n🎯 VALIDATION STRICTE: {activity_name}")
    print(f"📍 Lieu: {city}, {country}")
    print(f"🖼️ {len(candidate_images)} image(s) à évaluer")
    
    # Construire le prompt selon le cadre exact
    images_list = []
    for i, img in enumerate(candidate_images):
        images_list.append(f"""
Image {i+1}:
- URL: {img['url']}
- Description: {img.get('description', 'Aucune description')}
""")
    
    prompt = f"""Tu es un expert humain en sélection iconographique pour une application de voyage. 
Ta mission : choisir strictement l'image la plus pertinente et la plus réaliste pour représenter une activité donnée dans une ville précise.

RÈGLES DE SÉCURITÉ (OBLIGATOIRES) :
- Tu ne dois PAS inventer, deviner ou extrapoler des éléments qui ne sont pas fournis dans les images.
- Tu dois juger UNIQUEMENT selon la description reçue, jamais selon des suppositions.
- Si les descriptions sont ambiguës, tu appliques une pénalisation automatique.
- Aucune interprétation excessive n'est autorisée.
- Privilégie toujours le réalisme, la cohérence géographique et la précision thématique.

CONTEXTE DE L'ACTIVITÉ :
- Activité : « {activity_name} »
- Ville : {city}
- Pays : {country}

TU REÇOIS :
{''.join(images_list)}

Pour chaque image, tu dois procéder ainsi :

Étape 1 — Vérifications éliminatoires (stop immédiat) :
- Si l'image n'a aucun lien explicite avec l'activité → éliminée.
- Si l'image montre des éléments incompatibles avec la ville/pays → éliminée.
- Si la description n'indique aucun contexte géographique ou thématique clair → pénalisation sévère (-40 points).
- Si l'image semble générique, conceptuelle ou abstraite → éliminée.
- Si l'image contient des éléments impossibles (architecture incorrecte, paysage incohérent, objets anachroniques) → éliminée.

Étape 2 — Notation (0–100) selon 3 critères :
a. Pertinence activité (0–100) — pondération forte
   L'image reflète-t-elle de manière claire et réaliste l'activité « {activity_name} » ?
   Les éléments visuels sont-ils directement liés à l'expérience proposée ?

b. Pertinence géographique (0–100)
   L'ambiance, l'architecture, les textures, la lumière, les objets présents sont-ils compatibles avec {city}, {country} ?

c. Qualité visuelle et cohérence (0–100)
   Image claire, esthétique, réaliste, non étrange, non artificielle.

Étape 3 — Calcul :
NOTE_FINALE = 0.6 * Activité + 0.25 * Géographie + 0.15 * Qualité

Étape 4 — RÈGLE ANTI-DOUBLONS (OBLIGATOIRE) :
Avant la sélection finale, tu dois détecter toute image dupliquée ou quasi-dupliquée.
Deux images sont considérées comme doublons si l'une des conditions suivantes est remplie :

1. La description est identique ou quasi-identique (≥ 90 % de similarité).
2. La scène décrite est quasiment la même (même lieu, même sujet, même angle ou même composition).
3. Les images semblent visuellement interchangeables pour un utilisateur final.

PROCÉDURE :
- Pour chaque groupe de doublons détectés, tu conserves UNIQUEMENT l'image ayant la NOTE_FINALE la plus élevée.
- Toutes les images dupliquées restantes sont automatiquement éliminées avant la sélection finale.

Après élimination des doublons :
- Recalcule uniquement le classement final sur les images restantes.
- Sélectionne l'image conforme aux règles initiales (seuil ≥ 75 ou fallback).

Étape 5 — Sélection finale :
- Tu ne choisis QU'UNE SEULE image parmi celles non-éliminées et non-dupliquées.
- Elle doit obtenir NOTE_FINALE ≥ 75 pour être validée.
- Si aucune image n'atteint 75 → sélectionne la meilleure mais indique "fallback": true.

SORTIE OBLIGATOIRE (JSON STRICT) :

{{
  "evaluations": [
    {{
      "image_index": 1,
      "url": "<url>",
      "pertinence_activite": 0-100,
      "pertinence_geographique": 0-100,
      "qualite_visuelle": 0-100,
      "note_finale": 0-100,
      "elimine": true/false,
      "raison_elimination": "si éliminée",
      "is_duplicate": true/false,
      "duplicate_of": image_index (si doublon)
    }},
    ...
  ],
  "duplicates_detected": [
    {{
      "group": [image_index1, image_index2, ...],
      "kept": image_index,
      "eliminated": [image_index, ...]
    }}
  ],
  "selected_image_url": "<url de la meilleure>",
  "score": NOTE_FINALE,
  "fallback": true/false,
  "reason": "Explication factuelle et brève (max 3 phrases). Aucune spéculation."
}}

EXIGENCES FINALISÉES :
- Aucune narration.
- Aucune supposition.
- Aucune création de faits.
- Tu choisis la meilleure image uniquement selon les descriptions fournies.
- Tu reproduis la rigueur d'un expert humain en iconographie professionnelle.

Réponds UNIQUEMENT le JSON, rien d'autre."""

    try:
        import uuid
        llm_chat = LlmChat(
            session_id=str(uuid.uuid4()),
            system_message="Tu es un expert en validation d'images avec des critères ultra-stricts.",
            api_key=EMERGENT_LLM_KEY
        )
        
        # Message avec toutes les images (format multimodal)
        content_parts = [{"type": "text", "text": prompt}]
        
        # Ajouter chaque image candidate
        for img in candidate_images:
            content_parts.append({
                "type": "image_url",
                "image_url": {"url": img['url']}
            })
        
        # Créer UserMessage avec content comme liste
        message = UserMessage(content=content_parts)
        
        response = await llm_chat.send_message_async(
            message,
            model="gpt-4o",
            temperature=0.2  # Très bas pour cohérence
        )
        
        # Parser JSON
        response_text = response.get('content', '')
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            
            print(f"\n📊 RÉSULTAT VALIDATION:")
            print(f"  Image sélectionnée: {result['selected_image_url'][:60]}...")
            print(f"  Score: {result['score']}/100")
            print(f"  Fallback: {result['fallback']}")
            print(f"  Raison: {result['reason']}")
            
            # Afficher détails par image
            if 'evaluations' in result:
                print(f"\n📋 Détails par image:")
                for eval in result['evaluations']:
                    status = "❌ ÉLIMINÉE" if eval.get('elimine') else "✅ VALIDÉE"
                    print(f"  Image {eval['image_index']}: {status}")
                    if not eval.get('elimine'):
                        print(f"    - Activité: {eval['pertinence_activite']}/100")
                        print(f"    - Géographie: {eval['pertinence_geographique']}/100")
                        print(f"    - Qualité: {eval['qualite_visuelle']}/100")
                        print(f"    - FINAL: {eval['note_finale']}/100")
                    else:
                        print(f"    - Raison: {eval.get('raison_elimination', 'N/A')}")
            
            return result
        else:
            print(f"  ❌ Erreur parsing JSON: {response_text}")
            return {
                'selected_image_url': candidate_images[0]['url'] if candidate_images else None,
                'score': 0,
                'fallback': True,
                'reason': 'Erreur parsing réponse LLM',
                'all_scores': []
            }
    
    except Exception as e:
        print(f"  ❌ Erreur validation: {e}")
        return {
            'selected_image_url': candidate_images[0]['url'] if candidate_images else None,
            'score': 0,
            'fallback': True,
            'reason': f'Erreur technique: {str(e)}',
            'all_scores': []
        }


async def batch_strict_validate(
    activities: List[Dict]
) -> List[Dict]:
    """
    Valide un batch d'activités avec validation stricte
    
    Args:
        activities: [{
            'title': str,
            'city': str,
            'country': str,
            'candidate_images': [{'url': str, 'description': str}, ...]
        }, ...]
    
    Returns:
        List[Dict]: Activités avec validation ajoutée
    """
    print(f"\n🎯 VALIDATION STRICTE BATCH: {len(activities)} activité(s)\n")
    print("="*70)
    
    results = []
    
    for i, activity in enumerate(activities):
        print(f"\n📍 Activité {i+1}/{len(activities)}: {activity['title']}")
        print("-"*70)
        
        validation = await strict_validate_image(
            activity_name=activity['title'],
            city=activity.get('city', ''),
            country=activity.get('country', ''),
            candidate_images=activity.get('candidate_images', [])
        )
        
        activity['strict_validation'] = validation
        activity['image_url'] = validation['selected_image_url']
        activity['image_score'] = validation['score']
        activity['needs_replacement'] = validation['fallback'] or validation['score'] < 75
        
        results.append(activity)
    
    # Stats finales
    valid_count = len([a for a in results if not a['needs_replacement']])
    fallback_count = len([a for a in results if a['needs_replacement']])
    
    print(f"\n" + "="*70)
    print(f"📊 STATISTIQUES FINALES:")
    print(f"  ✅ Images valides (≥75): {valid_count}/{len(activities)}")
    print(f"  ⚠️ Images à remplacer (<75): {fallback_count}/{len(activities)}")
    print(f"  📈 Taux de qualité: {(valid_count/len(activities)*100):.1f}%")
    
    return results


# Test standalone
if __name__ == '__main__':
    async def test():
        # Test avec les activités problématiques de Marrakech
        activities = [
            {
                'title': 'Souks de Marrakech - labyrinthe vivant',
                'city': 'Marrakech',
                'country': 'Morocco',
                'candidate_images': [
                    {
                        'url': 'https://images.unsplash.com/photo-1578070181910-f1e514afdd08',
                        'description': 'Vintage radio on wooden table'
                    },
                    {
                        'url': 'https://images.unsplash.com/photo-1591825378853-07b8f0a5a2d6',
                        'description': 'Colorful spices in Moroccan market stalls'
                    }
                ]
            },
            {
                'title': 'Jardin Majorelle - oasis de couleurs',
                'city': 'Marrakech',
                'country': 'Morocco',
                'candidate_images': [
                    {
                        'url': 'https://images.unsplash.com/photo-1548013146-72479768bada',
                        'description': 'Vibrant blue building with yellow accents, tropical plants'
                    }
                ]
            }
        ]
        
        results = await batch_strict_validate(activities)
        
        print("\n\n📄 RÉSUMÉ FINAL:")
        for act in results:
            print(f"\n  {act['title']}:")
            print(f"    Score: {act['image_score']}/100")
            print(f"    À remplacer: {'OUI' if act['needs_replacement'] else 'NON'}")
            print(f"    Raison: {act['strict_validation']['reason']}")
    
    asyncio.run(test())
