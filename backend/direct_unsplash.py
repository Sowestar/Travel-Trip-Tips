"""
🎯 DIRECT UNSPLASH - Recherche ultra-simple et directe
======================================================

PRINCIPE :
1. Prendre le titre de l'activité
2. Rechercher directement sur Unsplash
3. Prendre le PREMIER résultat pertinent
4. C'est tout.

PAS DE validation complexe, PAS DE scoring, JUSTE LA RECHERCHE.
"""

import httpx
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DirectUnsplash:
    """Recherche DIRECTE sur Unsplash sans complexité"""
    
    def __init__(self, access_key: str):
        self.access_key = access_key
        self.base_url = "https://api.unsplash.com"
    
    async def search(self, activity_title: str, city: str, diversity_index: int = 0) -> str:
        """
        Recherche DIRECTE sur Unsplash
        
        Args:
            activity_title: "Visite de la Tour Eiffel"
            city: "Paris, France"
            diversity_index: Pour diversité (0, 1, 2...)
        
        Returns:
            URL de l'image ou None
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"🔍 DIRECT UNSPLASH SEARCH")
        logger.info(f"   Title: {activity_title}")
        logger.info(f"   City: {city}")
        
        # Nettoyer le titre (enlever les mots génériques)
        clean_title = self._clean_title(activity_title)
        city_name = city.split(",")[0].strip()
        
        # Construire BEAUCOUP de requêtes pour maximiser les chances
        queries = [
            f"{clean_title} {city_name}",      # Ex: "Tour Eiffel Paris"
            f"{clean_title}",                   # Ex: "Tour Eiffel"
            f"{city_name} {clean_title}",      # Ex: "Paris Tour Eiffel"
            f"{clean_title} tourism",           # Ex: "Tour Eiffel tourism"
            f"{clean_title} travel",            # Ex: "Tour Eiffel travel"
            f"{city_name} attraction",          # Ex: "Paris attraction"
            f"{city_name} landmark",            # Ex: "Paris landmark"
            f"{city_name} tourism"              # Ex: "Paris tourism"
        ]
        
        logger.info(f"   Queries: {queries}")
        
        # Essayer chaque requête
        async with httpx.AsyncClient(timeout=httpx.Timeout(15.0)) as client:
            for i, query in enumerate(queries):
                try:
                    logger.info(f"   🔍 Try {i+1}: '{query}'")
                    
                    # Calculer la page basée sur diversity_index
                    page = (diversity_index % 3) + 1
                    
                    response = await client.get(
                        f"{self.base_url}/search/photos",
                        params={
                            "client_id": self.access_key,
                            "query": query,
                            "per_page": 30,  # Augmenté de 20 à 30 pour plus de choix
                            "page": page,
                            "orientation": "landscape",
                            "content_filter": "high",
                            "order_by": "relevance"
                        },
                        timeout=10.0
                    )
                    
                    if response.status_code != 200:
                        logger.warning(f"      ❌ HTTP {response.status_code}")
                        continue
                    
                    data = response.json()
                    results = data.get('results', [])
                    
                    if not results:
                        logger.warning(f"      ⚠️  No results")
                        continue
                    
                    # Prendre un résultat basé sur diversity_index
                    result_index = diversity_index % min(len(results), 5)  # Top 5 seulement
                    selected = results[result_index]
                    
                    image_url = f"{selected['urls']['regular']}?w=800&q=80&fm=jpg&fit=crop"
                    photo_id = selected.get('id', 'unknown')
                    
                    logger.info(f"      ✅ Found: {photo_id}")
                    return image_url
                
                except Exception as e:
                    logger.error(f"      ❌ Exception: {e}")
                    continue
        
        # Si les 3 requêtes échouent, essayer une requête TRÈS GÉNÉRIQUE mais qui retourne toujours quelque chose
        logger.warning(f"   ⚠️  Specific queries failed, trying generic fallback")
        
        try:
            # Requête ultra-générique qui retourne TOUJOURS des résultats
            generic_query = f"{city_name} tourism"
            logger.info(f"   🔍 GENERIC: '{generic_query}'")
            
            page = (diversity_index % 3) + 1
            
            response = await client.get(
                f"{self.base_url}/search/photos",
                params={
                    "client_id": self.access_key,
                    "query": generic_query,
                    "per_page": 20,
                    "page": page,
                    "orientation": "landscape",
                    "content_filter": "high",
                    "order_by": "relevance"
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                
                if results:
                    result_index = diversity_index % min(len(results), 10)
                    selected = results[result_index]
                    image_url = f"{selected['urls']['regular']}?w=800&q=80&fm=jpg&fit=crop"
                    photo_id = selected.get('id', 'unknown')
                    
                    logger.info(f"      ✅ Generic fallback: {photo_id}")
                    return image_url
        
        except Exception as e:
            logger.error(f"      ❌ Generic fallback failed: {e}")
        
        # DERNIER RECOURS : Retourner None seulement si VRAIMENT tout a échoué
        logger.error(f"   ❌ COMPLETE FAILURE - NO IMAGE FOUND")
        return None
    
    def _clean_title(self, title: str) -> str:
        """
        Nettoie le titre pour la recherche
        
        Ex: "Visite de la Tour Eiffel" → "Tour Eiffel"
        Ex: "Balade au Parc Grüneburg" → "Parc Grüneburg"
        """
        # Mots à enlever (génériques)
        remove_words = [
            'visite', 'visit', 'balade', 'walk', 'découverte', 'discovery',
            'dégustation', 'tasting', 'tour', 'guided', 'guidée',
            'de la', 'du', 'des', 'au', 'à', 'le', 'la', 'les',
            'of the', 'in', 'at', 'the'
        ]
        
        words = title.split()
        cleaned_words = []
        
        for word in words:
            word_lower = word.lower().strip(',;:.-')
            if word_lower not in remove_words and len(word) > 2:
                cleaned_words.append(word)
        
        result = ' '.join(cleaned_words)
        logger.info(f"      Clean: '{title}' → '{result}'")
        return result if result else title


# Fallback simple si Unsplash échoue
FALLBACK_IMAGES = {
    'default': 'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&q=80',  # Travel
    'museum': 'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80',  # Museum
    'park': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',  # Park
    'restaurant': 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80',  # Restaurant
    'cathedral': 'https://images.unsplash.com/photo-1519677100203-a0e668c92439?w=800&q=80',  # Cathedral
    'river': 'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',  # River
}

def get_fallback(title: str, diversity_index: int = 0) -> str:
    """Fallback simple si recherche échoue"""
    title_lower = title.lower()
    
    for key, url in FALLBACK_IMAGES.items():
        if key in title_lower:
            return f"{url}&v={diversity_index}"
    
    return f"{FALLBACK_IMAGES['default']}&v={diversity_index}"
