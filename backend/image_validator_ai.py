"""
Service de validation AI pour la pertinence des images d'activités
Utilise l'AI pour s'assurer que les images correspondent au titre et éviter les erreurs
"""
import logging
from typing import Optional, Dict
import re

class ImageValidatorAI:
    """Valide la pertinence des images par rapport aux titres d'activités avec AI"""
    
    # Bannir les URLs connues pour être problématiques
    BANNED_URLS = [
        "photo-1488646953014-85cb44e25828",  # Photo de colis/packages
        # Ajouter d'autres IDs problématiques ici
    ]
    
    # Mots-clés incompatibles (contexte traditionnel vs moderne)
    INCOMPATIBLE_PAIRS = {
        "souk": ["mall", "shopping center", "modern", "glass"],
        "souq": ["mall", "shopping center", "modern", "glass"],
        "bazaar": ["mall", "shopping center", "modern", "glass"],
        "marché traditionnel": ["mall", "shopping center", "modern"],
        "traditional market": ["mall", "shopping center", "modern"],
        "mosquée": ["church", "cathedral", "temple"],
        "mosque": ["church", "cathedral", "temple"],
        "temple": ["church", "mosque", "cathedral"],
    }
    
    @staticmethod
    def is_url_banned(image_url: str) -> bool:
        """Vérifie si l'URL est dans la liste noire"""
        for banned_id in ImageValidatorAI.BANNED_URLS:
            if banned_id in image_url:
                logging.warning(f"❌ BANNED URL detected: {image_url}")
                return True
        return False
    
    @staticmethod
    def check_basic_compatibility(activity_title: str, image_description: str = "") -> bool:
        """
        Vérification basique de compatibilité titre/description
        Retourne False si détecte une incompatibilité flagrante
        """
        title_lower = activity_title.lower()
        desc_lower = image_description.lower()
        
        for keyword, incompatible_words in ImageValidatorAI.INCOMPATIBLE_PAIRS.items():
            if keyword in title_lower:
                for incompatible in incompatible_words:
                    if incompatible in desc_lower:
                        logging.warning(f"❌ INCOMPATIBLE: '{keyword}' in title but '{incompatible}' in image description")
                        return False
        
        return True
    
    @staticmethod
    async def validate_image_with_ai(
        activity_title: str,
        activity_category: str,
        image_url: str,
        city: str,
        country: str,
        llm_chat = None
    ) -> Dict[str, any]:
        """
        Valide la pertinence de l'image avec l'AI
        
        Returns:
            {
                "is_valid": bool,
                "confidence": float (0-1),
                "reason": str,
                "alternative_keywords": List[str]  # Si non valide
            }
        """
        # Vérifications rapides d'abord
        if ImageValidatorAI.is_url_banned(image_url):
            return {
                "is_valid": False,
                "confidence": 0.0,
                "reason": "URL in banned list",
                "alternative_keywords": []
            }
        
        # Si pas de LLM disponible, validation basique uniquement
        if not llm_chat:
            return {
                "is_valid": True,
                "confidence": 0.5,
                "reason": "Basic validation only (no LLM)",
                "alternative_keywords": []
            }
        
        try:
            # Construire le prompt de validation
            validation_prompt = f"""Validate if this image is appropriate for this activity:

Activity Title: {activity_title}
Category: {activity_category}
Location: {city}, {country}
Image URL: {image_url}

Based on the title and category, is this image likely to be appropriate?

Consider:
- "Souk" or "Souq" = Traditional Middle Eastern market (NOT modern shopping mall)
- "Shopping center" or "Mall" = Modern shopping mall (NOT traditional market)
- "Mosquée" = Mosque (NOT church or other religious building)
- Traditional vs Modern context is critical

Respond ONLY with JSON:
{{
    "is_valid": true/false,
    "confidence": 0.0-1.0,
    "reason": "brief explanation",
    "expected_keywords": ["keyword1", "keyword2"]
}}
"""
            
            from emergentintegrations.llm_integration import UserMessage
            message = UserMessage(text=validation_prompt)
            response = await llm_chat.send_message(message)
            
            # Parser la réponse
            response_text = response.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:-3]
            elif response_text.startswith("```"):
                response_text = response_text[3:-3]
            
            import json
            validation_result = json.loads(response_text)
            
            logging.info(f"🔍 AI Validation: {activity_title[:40]} - Valid: {validation_result.get('is_valid')} (confidence: {validation_result.get('confidence')})")
            
            return validation_result
            
        except Exception as e:
            logging.error(f"❌ AI validation failed: {e}")
            # En cas d'erreur, on accepte l'image (fail-safe)
            return {
                "is_valid": True,
                "confidence": 0.3,
                "reason": f"Validation error: {str(e)}",
                "alternative_keywords": []
            }
    
    @staticmethod
    def extract_title_keywords(activity_title: str) -> list[str]:
        """Extrait les mots-clés importants du titre pour recherche d'image alternative"""
        # Séparer par tiret ou virgule
        parts = re.split(r'[-,]', activity_title)
        keywords = []
        
        for part in parts:
            part = part.strip()
            # Garder les mots de plus de 3 caractères
            words = [w for w in part.split() if len(w) > 3]
            keywords.extend(words)
        
        # Limiter à 3 mots-clés principaux
        return keywords[:3]
