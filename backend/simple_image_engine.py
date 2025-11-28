"""
🎯 SIMPLE IMAGE ENGINE - Recherche basée UNIQUEMENT sur titre + ville
====================================================================

PRINCIPE ULTRA-SIMPLE :
1. Extraire mots-clés du TITRE de l'activité
2. Combiner avec la VILLE
3. Requête Unsplash : "{mot-clé principal} {ville}"
4. Prendre le PREMIER résultat pertinent
5. ZÉRO validation complexe, ZÉRO scoring compliqué

Si échec → Fallback générique neutre
"""

import httpx
import logging
from typing import Optional
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleImageEngine:
    """Moteur d'images ULTRA-SIMPLE basé uniquement sur titre + ville"""
    
    def __init__(self, unsplash_access_key: str):
        self.access_key = unsplash_access_key
        self.base_url = "https://api.unsplash.com"
    
    async def search(
        self,
        activity_title: str,
        city: str,
        diversity_index: int = 0
    ) -> Optional[str]:
        """
        Recherche ULTRA-SIMPLE d'image
        
        Args:
            activity_title: "Visite au Zoo de Francfort"
            city: "Frankfurt, Germany"
            diversity_index: Index pour diversité
        
        Returns:
            URL de l'image ou None
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"🔍 SIMPLE IMAGE SEARCH")
        logger.info(f"   Title: {activity_title}")
        logger.info(f"   City: {city}")
        
        # Extraire le mot-clé principal du titre
        keyword = self._extract_main_keyword(activity_title)
        city_name = city.split(",")[0].strip()
        
        logger.info(f"   Keyword: {keyword}")
        logger.info(f"   City: {city_name}")
        
        # Construire LA requête (UNE SEULE, simple)
        query = f"{keyword} {city_name}"
        logger.info(f"   Query: '{query}'")
        
        # Rechercher sur Unsplash
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(15.0)) as client:
                page = (diversity_index % 3) + 1
                
                response = await client.get(
                    f"{self.base_url}/search/photos",
                    params={
                        "client_id": self.access_key,
                        "query": query,
                        "per_page": 10,
                        "page": page,
                        "orientation": "landscape",
                        "content_filter": "high",
                        "order_by": "relevance"
                    },
                    timeout=10.0
                )
                
                if response.status_code != 200:
                    logger.warning(f"   ❌ Unsplash error: {response.status_code}")
                    return None
                
                data = response.json()
                results = data.get('results', [])
                
                if not results:
                    logger.warning(f"   ⚠️  No results")
                    return None
                
                # Prendre le résultat basé sur diversity_index
                result_index = diversity_index % len(results)
                selected = results[result_index]
                
                image_url = f"{selected['urls']['regular']}?w=800&q=80&fm=jpg"
                photo_id = selected.get('id', 'unknown')
                
                logger.info(f"   ✅ Found image: {photo_id}")
                return image_url
                
        except Exception as e:
            logger.error(f"   ❌ Exception: {e}")
            return None
    
    def _extract_main_keyword(self, title: str) -> str:
        """
        Extrait LE mot-clé principal du titre de l'activité
        
        Exemples:
        - "Visite au Zoo de Francfort" → "zoo"
        - "Balade en bateau sur le Main" → "bateau"
        - "Visite de la Maison de Goethe" → "goethe house"
        - "Découverte du Parc Grüneburgpark" → "grüneburgpark"
        """
        title_lower = title.lower()
        
        # Dictionnaire de mots-clés reconnus
        keywords = {
            'zoo': 'zoo',
            'bateau': 'boat river',
            'rivière': 'river',
            'main': 'main river',  # Fleuve Main à Frankfurt
            'goethe': 'goethe house',
            'maison': 'historic house',
            'musée': 'museum',
            'museum': 'museum',
            'parc': 'park',
            'park': 'park',
            'jardin': 'garden',
            'garden': 'garden',
            'marché': 'market food',
            'market': 'market',
            'cathédrale': 'cathedral',
            'cathedral': 'cathedral',
            'église': 'church',
            'church': 'church',
            'tour': 'tower',
            'tower': 'tower',
            'château': 'castle',
            'castle': 'castle',
            'restaurant': 'restaurant',
            'café': 'cafe',
            'cafe': 'cafe'
        }
        
        # Chercher les mots-clés dans le titre
        for key, value in keywords.items():
            if key in title_lower:
                logger.info(f"      Found keyword '{key}' → '{value}'")
                return value
        
        # Si nom spécifique détecté (ex: "Grüneburgpark", "Kleinmarkthalle")
        # Extraire les noms propres en majuscule
        words = title.split()
        for word in words:
            if len(word) > 5 and (word[0].isupper() or 'ü' in word or 'ö' in word):
                # Nom propre probable
                logger.info(f"      Found proper name: '{word}'")
                return word.lower()
        
        # Fallback : prendre les 2 premiers mots significatifs
        significant_words = [w for w in words if len(w) > 3 and w.lower() not in ['visite', 'balade', 'découverte', 'dégustation']]
        if significant_words:
            result = ' '.join(significant_words[:2]).lower()
            logger.info(f"      Using significant words: '{result}'")
            return result
        
        # Dernier recours
        logger.warning(f"      No keyword found, using first word")
        return words[0].lower() if words else "city"


class SimpleFallbackProvider:
    """Fallbacks ULTRA-SIMPLES par type d'activité"""
    
    FALLBACKS = {
        'zoo': 'https://images.unsplash.com/photo-1564349683136-77e08dba1ef7?w=800&q=80',  # Animal
        'museum': 'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80',  # Museum interior
        'park': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',  # Park
        'restaurant': 'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80',  # Restaurant
        'market': 'https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=800&q=80',  # Market
        'boat': 'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',  # Boat
        'church': 'https://images.unsplash.com/photo-1519677100203-a0e668c92439?w=800&q=80',  # Church
        'default': 'https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&q=80'  # Travel
    }
    
    @classmethod
    def get(cls, keyword: str, diversity_index: int = 0) -> str:
        """Retourne un fallback simple basé sur le mot-clé"""
        keyword_lower = keyword.lower()
        
        # Trouver la catégorie
        for category, url in cls.FALLBACKS.items():
            if category in keyword_lower:
                logger.warning(f"   🔄 SIMPLE FALLBACK: {category}")
                return f"{url}&v={diversity_index}"
        
        logger.warning(f"   🔄 DEFAULT FALLBACK")
        return f"{cls.FALLBACKS['default']}&v={diversity_index}"
