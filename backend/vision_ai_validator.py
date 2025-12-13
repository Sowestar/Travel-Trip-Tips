"""
🔍 VISION AI VALIDATOR - Reconnaissance de monuments avec Groq Vision

Ce module utilise l'API Vision de Groq pour valider qu'une image
représente bien le monument/lieu attendu.

Principe : Télécharge l'image, l'envoie à Groq Vision AI, reçoit une
description détaillée, puis compare avec les attributs attendus du lieu.

Auteur: Emergent AI
Date: Décembre 2025
"""

# 🔥 IMPORTANT: Importer config EN PREMIER
from config import GROQ_API_KEY

import httpx
import base64
import json
import logging
from typing import Dict, List, Optional, Tuple
from io import BytesIO
from landmark_aliases import find_landmark_match, get_all_keywords_for_landmark

logger = logging.getLogger(__name__)

# Groq Vision API endpoint
GROQ_VISION_MODEL = "llama-3.2-90b-vision-preview"  # Modèle Vision de Groq


async def download_image_as_base64(image_url: str, max_size_mb: int = 5) -> Optional[str]:
    """
    Télécharge une image et la convertit en base64 pour l'API Vision
    
    Args:
        image_url: URL de l'image
        max_size_mb: Taille max en MB (défaut 5MB)
        
    Returns:
        Base64 string ou None si échec
    """
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(image_url, follow_redirects=True)
            
            if response.status_code != 200:
                logger.warning(f"Failed to download image: {response.status_code}")
                return None
            
            # Vérifier la taille
            content_length = len(response.content)
            if content_length > max_size_mb * 1024 * 1024:
                logger.warning(f"Image too large: {content_length / 1024 / 1024:.2f}MB")
                return None
            
            # Convertir en base64
            base64_image = base64.b64encode(response.content).decode('utf-8')
            return base64_image
            
    except Exception as e:
        logger.error(f"Error downloading image: {e}")
        return None


async def analyze_image_with_groq_vision(
    image_url: str,
    expected_landmark: str,
    expected_city: str,
    expected_country: str,
    expected_keywords: List[str]
) -> Dict:
    """
    Analyse une image avec Groq Vision AI pour vérifier qu'elle correspond au lieu attendu
    
    Args:
        image_url: URL de l'image à analyser
        expected_landmark: Nom du monument attendu (ex: "Sydney Opera House")
        expected_city: Ville attendue
        expected_country: Pays attendu
        expected_keywords: Liste de mots-clés qui doivent être présents
        
    Returns:
        {
            "detected_objects": [...],  # Objets détectés
            "architectural_features": [...],  # Caractéristiques architecturales
            "location_match": true/false,  # Le lieu correspond-il ?
            "confidence": 0-100,  # Score de confiance
            "match_score": 0-100,  # Score de correspondance avec les keywords
            "reason": "...",  # Raison détaillée
            "accept": true/false  # Décision finale
        }
    """
    if not GROQ_API_KEY:
        logger.warning("Groq API key not configured, skipping Vision AI validation")
        return {
            "accept": True,
            "confidence": 50,
            "reason": "Vision AI not configured, accepting by default"
        }
    
    logger.info(f"🔍 Analyzing image with Groq Vision AI for: {expected_landmark}")
    
    # Télécharger l'image en base64
    image_base64 = await download_image_as_base64(image_url)
    
    if not image_base64:
        return {
            "accept": True,
            "confidence": 50,
            "reason": "Could not download image for analysis, accepting by default"
        }
    
    # Construire le prompt pour Groq Vision
    keywords_str = ", ".join(expected_keywords[:10])  # Limiter à 10 keywords
    
    prompt = f"""Analyze this image and determine if it shows {expected_landmark} in {expected_city}, {expected_country}.

**WHAT TO LOOK FOR:**
1. Architectural features that match: {keywords_str}
2. Geographic context matching {expected_city}, {expected_country}
3. Iconic/recognizable view of the landmark
4. No generic or unrelated content

**RESPOND IN JSON FORMAT:**
{{
  "detected_objects": ["list", "of", "visible", "objects"],
  "architectural_features": ["specific", "architectural", "elements"],
  "location_clues": ["elements", "suggesting", "the", "location"],
  "location_match": true/false,
  "confidence_percent": 0-100,
  "matching_keywords": ["which", "keywords", "are", "visible"],
  "reason": "Detailed explanation of why this image matches or doesn't match"
}}

Be STRICT: Only accept if you're 80%+ sure this is the correct landmark."""

    try:
        # Appel à l'API Groq Vision
        from groq import Groq
        
        client = Groq(api_key=GROQ_API_KEY)
        
        completion = client.chat.completions.create(
            model=GROQ_VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.1,
            max_tokens=1000
        )
        
        response_text = completion.choices[0].message.content
        logger.info(f"📸 Groq Vision response: {response_text[:200]}...")
        
        # Parser la réponse JSON
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if not json_match:
            logger.warning("Could not parse Groq Vision response as JSON")
            return {
                "accept": True,
                "confidence": 50,
                "reason": "Vision AI response parsing failed"
            }
        
        result = json.loads(json_match.group())
        
        # Calculer le score de correspondance avec les keywords
        matching_keywords = result.get('matching_keywords', [])
        match_ratio = len(matching_keywords) / max(len(expected_keywords[:10]), 1)
        match_score = int(match_ratio * 100)
        
        # Décision finale
        location_match = result.get('location_match', False)
        confidence = result.get('confidence_percent', 0)
        
        # Accepter si :
        # - location_match = true ET confidence >= 80
        # - OU match_score >= 70 (beaucoup de keywords matchent)
        accept = (location_match and confidence >= 80) or match_score >= 70
        
        final_score = int((confidence + match_score) / 2)
        
        return {
            "detected_objects": result.get('detected_objects', []),
            "architectural_features": result.get('architectural_features', []),
            "location_match": location_match,
            "confidence": confidence,
            "match_score": match_score,
            "final_score": final_score,
            "reason": result.get('reason', 'No reason provided'),
            "accept": accept
        }
        
    except Exception as e:
        logger.error(f"Error calling Groq Vision API: {e}")
        return {
            "accept": True,
            "confidence": 50,
            "reason": f"Vision AI error: {str(e)}, accepting by default"
        }


async def validate_activity_image_with_vision(
    image_url: str,
    activity_title: str,
    city: str,
    country: str
) -> Tuple[bool, int, str]:
    """
    Valide une image d'activité avec Vision AI
    
    Fonction simplifiée qui intègre automatiquement la détection de landmark
    et la validation Vision AI.
    
    Returns:
        (accept: bool, confidence: int, reason: str)
    """
    # Détecter si c'est un landmark connu
    landmark_match = find_landmark_match(activity_title, city, country)
    
    if landmark_match:
        logger.info(f"  🏛️ Landmark détecté: {landmark_match['landmark_key']}")
        
        # Utiliser tous les keywords disponibles pour la validation
        expected_keywords = landmark_match['keywords_exclusive']
        expected_landmark = landmark_match['landmark_key']
        
        # Validation Vision AI
        vision_result = await analyze_image_with_groq_vision(
            image_url=image_url,
            expected_landmark=expected_landmark,
            expected_city=city,
            expected_country=country,
            expected_keywords=expected_keywords
        )
        
        return (
            vision_result['accept'],
            vision_result.get('final_score', 50),
            vision_result['reason']
        )
    
    else:
        # Pas de landmark connu, validation plus souple
        logger.info(f"  ℹ️ Activité générale (pas de landmark): {activity_title}")
        
        # Utiliser des keywords génériques basés sur le titre
        generic_keywords = activity_title.lower().split()[:5]
        
        vision_result = await analyze_image_with_groq_vision(
            image_url=image_url,
            expected_landmark=activity_title,
            expected_city=city,
            expected_country=country,
            expected_keywords=generic_keywords
        )
        
        # Pour les activités génériques, être moins strict
        confidence = vision_result.get('confidence', 50)
        accept = confidence >= 60  # Seuil plus bas pour activités génériques
        
        return (
            accept,
            confidence,
            vision_result['reason']
        )


# Test unitaire (à exécuter manuellement)
async def test_vision_ai():
    """Test la Vision AI avec une image de Sydney Opera House"""
    test_image_url = "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9"
    
    result = await validate_activity_image_with_vision(
        image_url=test_image_url,
        activity_title="Sydney Opera House",
        city="Sydney",
        country="Australia"
    )
    
    print(f"\n✅ Vision AI Test Result:")
    print(f"  Accept: {result[0]}")
    print(f"  Confidence: {result[1]}")
    print(f"  Reason: {result[2]}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_vision_ai())
