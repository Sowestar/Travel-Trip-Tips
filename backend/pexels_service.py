"""
Service Pexels pour recherche d'images
Alternative à Unsplash avec limite plus généreuse (200 req/h, 20k/mois gratuit)
"""
import httpx
import logging
import asyncio

logger = logging.getLogger(__name__)

class PexelsService:
    """Service de recherche d'images via Pexels API"""
    
    BASE_URL = "https://api.pexels.com/v1"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {"Authorization": api_key}  # Pexels utilise directement la clé
        
    async def search_photo(self, query: str, orientation: str = "landscape") -> str:
        """
        Recherche une photo sur Pexels
        
        Args:
            query: Terme de recherche
            orientation: landscape, portrait ou square
            
        Returns:
            URL de l'image ou None
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    headers=self.headers,
                    params={
                        "query": query,
                        "per_page": 1,
                        "page": 1,
                        "orientation": orientation
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    photos = data.get('photos', [])
                    
                    if photos:
                        # Retourner l'URL medium quality
                        photo_url = photos[0]['src']['large']
                        logger.info(f"✅ Pexels: Found image for '{query[:40]}'")
                        return photo_url
                    else:
                        logger.warning(f"⚠️ Pexels: No results for '{query}'")
                        return None
                else:
                    logger.error(f"❌ Pexels API error: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"❌ Pexels search failed: {e}")
            return None
    
    async def search_activity_image(self, activity_title: str, city: str) -> str:
        """
        Recherche une image pour une activité spécifique
        
        Essaie plusieurs requêtes pour trouver une image pertinente
        
        Args:
            activity_title: Titre de l'activité
            city: Ville
            
        Returns:
            URL de l'image ou None
        """
        # Nettoyer le titre
        clean_title = activity_title.replace("Visite de ", "").replace("Visite du ", "")
        clean_title = clean_title.replace("Balade au ", "").replace("Promenade au ", "")
        clean_title = clean_title.split("-")[0].strip()
        
        # Extraire le nom de la ville
        city_name = city.split(",")[0].strip()
        
        # Essayer plusieurs requêtes
        queries = [
            f"{clean_title} {city_name}",
            f"{clean_title}",
            f"{city_name} tourism"
        ]
        
        for query in queries:
            result = await self.search_photo(query)
            if result:
                return result
            await asyncio.sleep(0.5)  # Petite pause entre les requêtes
        
        logger.warning(f"❌ Pexels: No image found for '{activity_title}'")
        return None
