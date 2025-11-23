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
        
    async def search_photo(self, query: str, orientation: str = "landscape", per_page: int = 1) -> str:
        """
        Recherche une photo sur Pexels
        
        Args:
            query: Terme de recherche
            orientation: landscape, portrait ou square
            per_page: Nombre de résultats (1 par défaut, peut aller jusqu'à 80)
            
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
                        "per_page": per_page,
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
    
    async def search_multiple_photos(self, query: str, count: int = 12, orientation: str = "landscape") -> list:
        """
        Recherche plusieurs photos sur Pexels pour un carrousel
        
        Args:
            query: Terme de recherche
            count: Nombre d'images à récupérer (max 80)
            orientation: landscape, portrait ou square
            
        Returns:
            Liste d'URLs d'images
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    headers=self.headers,
                    params={
                        "query": query,
                        "per_page": min(count, 80),
                        "page": 1,
                        "orientation": orientation
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    photos = data.get('photos', [])
                    
                    if photos:
                        photo_urls = [
                            {
                                "url": photo['src']['large'],
                                "photographer": photo.get('photographer', 'Unknown'),
                                "id": photo.get('id', 'unknown')
                            }
                            for photo in photos
                        ]
                        logger.info(f"✅ Pexels: Found {len(photo_urls)} images for '{query[:40]}'")
                        return photo_urls
                    else:
                        logger.warning(f"⚠️ Pexels: No results for '{query}'")
                        return []
                else:
                    logger.error(f"❌ Pexels API error: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Pexels search failed: {e}")
            return []
    
    async def search_activity_image(self, activity_title: str, city: str) -> str:
        """
        Recherche une image pour une activité spécifique
        
        STRATÉGIE AMÉLIORÉE pour la pertinence :
        1. Toujours inclure la ville dans les 2 premières requêtes
        2. Extraire les mots-clés principaux de l'activité
        3. Fallback sur des images génériques de la ville seulement
        
        Args:
            activity_title: Titre de l'activité
            city: Ville
            
        Returns:
            URL de l'image ou None
        """
        # Nettoyer le titre
        clean_title = activity_title.replace("Visite de ", "").replace("Visite du ", "")
        clean_title = clean_title.replace("Visite de l'", "").replace("Visite de la ", "")
        clean_title = clean_title.replace("Balade au ", "").replace("Promenade au ", "")
        clean_title = clean_title.replace("Balade à ", "").replace("Promenade à ", "")
        clean_title = clean_title.replace("Découverte de ", "").replace("Découverte du ", "")
        clean_title = clean_title.replace("Exploration de ", "").replace("Exploration du ", "")
        clean_title = clean_title.replace("Dégustation ", "").replace("Initiation ", "")
        
        # Extraire le premier segment (avant le tiret)
        clean_title = clean_title.split("-")[0].strip()
        
        # Extraire le nom de la ville seul (sans pays)
        city_name = city.split(",")[0].strip()
        
        # Détecter le type d'activité pour des mots-clés génériques
        activity_type = "tourism"
        title_lower = activity_title.lower()
        
        if any(word in title_lower for word in ["parc", "jardin", "nature", "forêt"]):
            activity_type = "park nature"
        elif any(word in title_lower for word in ["église", "cathédrale", "basilique", "chapelle"]):
            activity_type = "church architecture"
        elif any(word in title_lower for word in ["musée", "exposition", "galerie", "art"]):
            activity_type = "museum art"
        elif any(word in title_lower for word in ["restaurant", "café", "pâtisserie", "chocolaterie"]):
            activity_type = "food restaurant"
        elif any(word in title_lower for word in ["château", "palais", "monument"]):
            activity_type = "monument architecture"
        elif any(word in title_lower for word in ["marché", "boutique", "shopping"]):
            activity_type = "market shopping"
        
        # STRATÉGIE DE REQUÊTES AMÉLIORÉE
        # Priorité 1 : Lieu spécifique + Ville
        # Priorité 2 : Type d'activité + Ville
        # Priorité 3 : Ville + tourisme (fallback)
        queries = [
            f"{clean_title} {city_name}",          # Ex: "Parc des Beaumonts Romainville"
            f"{activity_type} {city_name}",        # Ex: "park nature Romainville"
            f"{city_name} {activity_type}",        # Ex: "Romainville park"
            f"{city_name} landmark tourism"        # Ex: "Romainville landmark" (fallback général)
        ]
        
        logger.info(f"🎨 Pexels search strategies for '{activity_title[:40]}' in {city_name}")
        
        for i, query in enumerate(queries, 1):
            logger.info(f"   Try {i}/4: '{query}'")
            result = await self.search_photo(query)
            if result:
                logger.info(f"   ✅ Found with query: '{query}'")
                return result
            await asyncio.sleep(0.3)  # Petite pause entre les requêtes
        
        logger.warning(f"❌ Pexels: No image found for '{activity_title}' after 4 attempts")
        return None
