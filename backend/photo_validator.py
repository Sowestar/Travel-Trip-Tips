"""
🔒 PHOTO VALIDATOR - Validation stricte pour écran de chargement
Bloque les visages humains identifiables et animaux domestiques
"""

import logging

logger = logging.getLogger(__name__)

class LoadingPhotoValidator:
    """Validateur ultra-strict pour photos d'ambiance de l'écran de chargement"""
    
    # Mots-clés INTERDITS (visages humains, animaux domestiques, images génériques)
    FORBIDDEN_KEYWORDS = [
        # Visages humains
        "portrait", "face", "person", "people", "human", "selfie", "woman", "man", 
        "child", "baby", "tourist", "traveler", "crowd close-up", "group photo",
        "headshot", "close-up person", "facial", "smile", "eyes", "looking at camera",
        
        # Animaux domestiques
        "dog", "cat", "pet", "puppy", "kitten", "domestic animal", "chien", "chat",
        "animal domestique", "perro", "gato", "hund", "katze",
        
        # Contenus non pertinents
        "food close-up", "dish", "plate", "restaurant interior", "shop window",
        "indoor selfie", "gym", "office",
        
        # Images trop génériques (ajout pour plus de spécificité)
        "coffee cup", "notebook", "desk", "laptop", "smartphone", "generic background",
        "stock photo", "business", "meeting", "indoor", "room interior"
    ]
    
    # Mots-clés AUTORISÉS (paysages, architecture, monuments)
    REQUIRED_KEYWORDS = [
        # Paysages
        "landscape", "cityscape", "skyline", "panorama", "aerial view", "vista",
        "mountain", "beach", "sea", "ocean", "river", "lake", "forest", "nature",
        "sunset", "sunrise", "night sky", "stars",
        
        # Architecture et monuments
        "architecture", "building", "monument", "landmark", "cathedral", "church",
        "temple", "palace", "castle", "bridge", "tower", "street", "square",
        "historic", "ancient", "modern building", "skyscraper",
        
        # Vues urbaines
        "city view", "town", "urban", "downtown", "neighborhood", "plaza",
        "alley", "promenade", "waterfront", "harbor", "port"
    ]
    
    @classmethod
    def validate_loading_photo(cls, image_description: str, image_alt: str = "", city_name: str = "") -> dict:
        """
        Valide une photo pour l'écran de chargement avec vérification de pertinence géographique
        
        Args:
            image_description: Description/tags de l'image
            image_alt: Texte alternatif de l'image
            city_name: Nom de la ville recherchée (pour vérifier la pertinence)
            
        Returns:
            dict: {"valid": bool, "reason": str, "score": int}
        """
        full_text = f"{image_description} {image_alt}".lower()
        city_lower = city_name.lower()
        
        # Vérifier les mots-clés interdits (priorité absolue)
        forbidden_found = []
        for keyword in cls.FORBIDDEN_KEYWORDS:
            if keyword.lower() in full_text:
                forbidden_found.append(keyword)
        
        if forbidden_found:
            logger.warning(f"❌ PHOTO REJECTED - Forbidden keywords: {', '.join(forbidden_found[:3])}")
            return {
                "valid": False,
                "reason": f"Contains forbidden content: {', '.join(forbidden_found[:3])}",
                "score": 0
            }
        
        # NOUVEAU: Vérifier la pertinence géographique
        # Rejeter si la photo mentionne explicitement une autre ville/pays
        irrelevant_locations = [
            'canada', 'montreal', 'toronto', 'vancouver',
            'usa', 'america', 'new york', 'los angeles',
            'uk', 'london', 'paris', 'rome', 'tokyo'
        ]
        
        # Retirer la ville recherchée de la liste
        city_parts = city_lower.split()
        irrelevant_locations = [loc for loc in irrelevant_locations if loc not in city_parts]
        
        for location in irrelevant_locations:
            if location in full_text and city_lower not in full_text:
                logger.warning(f"❌ PHOTO REJECTED - Wrong location: mentions '{location}' instead of '{city_name}'")
                return {
                    "valid": False,
                    "reason": f"Photo is from wrong location: {location}",
                    "score": 0
                }
        
        # Vérifier les mots-clés autorisés
        required_found = []
        for keyword in cls.REQUIRED_KEYWORDS:
            if keyword.lower() in full_text:
                required_found.append(keyword)
        
        # Au moins 1 mot-clé autorisé requis
        if len(required_found) == 0:
            logger.warning(f"⚠️  PHOTO REJECTED - No landscape/architecture keywords found")
            return {
                "valid": False,
                "reason": "No relevant landscape or architecture keywords",
                "score": 0
            }
        
        # Bonus de score si la ville est mentionnée dans la description
        score = min(100, len(required_found) * 20)
        if city_lower in full_text:
            score = min(100, score + 30)
            logger.info(f"✅ PHOTO VALID - Score: {score}% - City match + Keywords: {', '.join(required_found[:3])}")
        else:
            logger.info(f"✅ PHOTO VALID - Score: {score}% - Keywords: {', '.join(required_found[:3])}")
        
        return {
            "valid": True,
            "reason": f"Valid landscape/architecture photo - {len(required_found)} relevant keywords",
            "score": score
        }
    
    @classmethod
    def build_loading_query(cls, city_name: str) -> list:
        """
        Construit des requêtes optimisées pour Unsplash/Pexels
        pour l'écran de chargement - TRÈS spécifiques à la ville
        
        Args:
            city_name: Nom de la ville
            
        Returns:
            list: Liste de requêtes de recherche
        """
        # Nettoyer le nom de ville (enlever le pays si présent)
        city_clean = city_name.split(',')[0].strip()
        
        queries = [
            f"{city_clean} skyline iconic",
            f"{city_clean} famous landmark",
            f"{city_clean} cityscape downtown",
            f"{city_clean} architecture famous building",
            f"{city_clean} aerial view city",
            f"{city_clean} panorama iconic",
            f"{city_clean} famous monument",
            f"{city_clean} sunset skyline",
            f"{city_clean} night illuminated",
            f"{city_clean} city center"
        ]
        
        return queries
