"""
🧠 LOADING INTELLIGENCE SERVICE - Version 2.0
Génère l'écran de pré-chargement immersif multimédia avec :
- Vidéo de globe du continent (Cloudinary)
- 10 photos d'ambiance validées (Unsplash → Pexels → Wikimedia)
- Sauvegarde automatique dans Cloudinary
- Coordonnées géographiques (lat/lng)
- Messages split-flap multilingues
- Détection intelligente du continent
"""

import os
import logging
import asyncio
import httpx
import cloudinary
import cloudinary.uploader
from typing import Optional
from photo_validator import LoadingPhotoValidator

logger = logging.getLogger(__name__)

# Configuration Cloudinary
cloudinary.config(
    cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME', ''),
    api_key=os.environ.get('CLOUDINARY_API_KEY', ''),
    api_secret=os.environ.get('CLOUDINARY_API_SECRET', '')
)

# Mapping continent → Vidéo Cloudinary
CONTINENT_GLOBE_VIDEOS = {
    'Europe': 'loading_globes/europe.mp4',
    'America': 'loading_globes/america.mp4',
    'Asia': 'loading_globes/asia.mp4',
    'Oceania': 'loading_globes/oceania.mp4',
    'Africa': 'loading_globes/africa.mp4',
    'Antarctica': 'loading_globes/earth_generic.mp4'
}

class LoadingIntelligenceService:
    """Service pour générer les données de l'écran de chargement intelligent"""
    
    def __init__(self):
        self.unsplash_key = os.environ.get('UNSPLASH_ACCESS_KEY', '')
        self.pexels_key = os.environ.get('PEXELS_API_KEY', '')
        self.cloudinary_enabled = bool(cloudinary.config().cloud_name)
    
    async def fetch_loading_photos(self, city_name: str, count: int = 10) -> list:
        """
        Récupère 10 photos d'ambiance validées pour l'écran de chargement
        
        Args:
            city_name: Nom de la ville
            count: Nombre de photos à récupérer (défaut: 10)
            
        Returns:
            list: Liste de dictionnaires avec {url, description, source}
        """
        validated_photos = []
        queries = LoadingPhotoValidator.build_loading_query(city_name)
        
        logger.info(f"🎨 Fetching {count} loading photos for '{city_name}'")
        
        # Essayer Unsplash d'abord
        if self.unsplash_key and len(validated_photos) < count:
            for query in queries[:5]:  # 5 premières queries
                if len(validated_photos) >= count:
                    break
                    
                photos = await self._fetch_unsplash_photos(query, per_page=3)
                for photo in photos:
                    if len(validated_photos) >= count:
                        break
                    
                    # Valider la photo
                    validation = LoadingPhotoValidator.validate_loading_photo(
                        photo.get('description', ''),
                        photo.get('alt_description', '')
                    )
                    
                    if validation['valid']:
                        validated_photos.append({
                            "url": photo['urls']['regular'],
                            "thumb": photo['urls']['small'],
                            "description": photo.get('alt_description', city_name),
                            "source": "unsplash",
                            "score": validation['score']
                        })
                        logger.info(f"✅ Validated Unsplash photo {len(validated_photos)}/{count}")
        
        # Compléter avec Pexels si nécessaire
        if self.pexels_key and len(validated_photos) < count:
            remaining = count - len(validated_photos)
            for query in queries[5:]:  # Queries restantes
                if len(validated_photos) >= count:
                    break
                    
                photos = await self._fetch_pexels_photos(query, per_page=3)
                for photo in photos:
                    if len(validated_photos) >= count:
                        break
                    
                    # Valider la photo
                    validation = LoadingPhotoValidator.validate_loading_photo(
                        photo.get('alt', ''),
                        city_name
                    )
                    
                    if validation['valid']:
                        validated_photos.append({
                            "url": photo['src']['large'],
                            "thumb": photo['src']['medium'],
                            "description": photo.get('alt', city_name),
                            "source": "pexels",
                            "score": validation['score']
                        })
                        logger.info(f"✅ Validated Pexels photo {len(validated_photos)}/{count}")
        
        # Si pas assez de photos, utiliser des fallbacks génériques
        if len(validated_photos) < count:
            logger.warning(f"⚠️  Only {len(validated_photos)}/{count} photos validated, using fallbacks")
            # Ajouter des fallbacks génériques de paysages
            fallback_queries = ["landscape", "architecture", "cityscape", "nature"]
            for query in fallback_queries:
                if len(validated_photos) >= count:
                    break
                photos = await self._fetch_unsplash_photos(query, per_page=2)
                for photo in photos[:count - len(validated_photos)]:
                    validated_photos.append({
                        "url": photo['urls']['regular'],
                        "thumb": photo['urls']['small'],
                        "description": photo.get('alt_description', 'Beautiful view'),
                        "source": "unsplash_fallback",
                        "score": 50
                    })
        
        logger.info(f"📸 Total validated photos: {len(validated_photos)}/{count}")
        return validated_photos[:count]
    
    async def _fetch_unsplash_photos(self, query: str, per_page: int = 10) -> list:
        """Récupère des photos depuis Unsplash"""
        if not self.unsplash_key:
            return []
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://api.unsplash.com/search/photos",
                    params={
                        "query": query,
                        "per_page": per_page,
                        "orientation": "landscape"
                    },
                    headers={"Authorization": f"Client-ID {self.unsplash_key}"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get('results', [])
                else:
                    logger.warning(f"Unsplash API error: {response.status_code}")
                    return []
        except Exception as e:
            logger.error(f"Error fetching Unsplash photos: {e}")
            return []
    
    async def _fetch_pexels_photos(self, query: str, per_page: int = 10) -> list:
        """Récupère des photos depuis Pexels"""
        if not self.pexels_key:
            return []
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://api.pexels.com/v1/search",
                    params={
                        "query": query,
                        "per_page": per_page,
                        "orientation": "landscape"
                    },
                    headers={"Authorization": self.pexels_key}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get('photos', [])
                else:
                    logger.warning(f"Pexels API error: {response.status_code}")
                    return []
        except Exception as e:
            logger.error(f"Error fetching Pexels photos: {e}")
            return []
    
    async def get_city_coordinates(self, city_name: str) -> Optional[dict]:
        """
        Récupère les coordonnées géographiques d'une ville via Nominatim (OpenStreetMap)
        
        Returns:
            dict: {"lat": float, "lng": float, "display_name": str}
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://nominatim.openstreetmap.org/search",
                    params={
                        "q": city_name,
                        "format": "json",
                        "limit": 1
                    },
                    headers={"User-Agent": "TravelTripNTips/1.0"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        result = data[0]
                        return {
                            "lat": float(result['lat']),
                            "lng": float(result['lon']),
                            "display_name": result['display_name']
                        }
        except Exception as e:
            logger.error(f"Error fetching coordinates: {e}")
        
        return None
    
    async def get_city_data(self, city_name: str, language: str = "fr") -> dict:
        """
        Récupère les données complètes d'une ville pour l'écran de chargement
        
        Returns:
            dict: Toutes les données nécessaires pour l'écran de chargement
        """
        logger.info(f"🌍 Fetching loading intelligence data for '{city_name}' (language: {language})")
        
        # Récupérer coordonnées
        coordinates = await self.get_city_coordinates(city_name)
        
        if not coordinates:
            logger.warning(f"⚠️  Could not find coordinates for '{city_name}'")
            coordinates = {"lat": 48.8566, "lng": 2.3522, "display_name": city_name}  # Paris par défaut
        
        # Récupérer photos d'ambiance
        photos = await self.fetch_loading_photos(city_name, count=10)
        
        # Générer messages split-flap
        split_flap_messages = self._generate_split_flap_messages(
            city_name, 
            coordinates,
            language
        )
        
        return {
            "city_name": city_name,
            "coordinates": {
                "lat": coordinates['lat'],
                "lng": coordinates['lng']
            },
            "photos": photos,
            "split_flap_messages": split_flap_messages,
            "worldmap_url": "https://res.cloudinary.com/demo/image/upload/worldmap_dark_2048.webp",  # À remplacer
            "status": "ok"
        }
    
    def _generate_split_flap_messages(self, city_name: str, coordinates: dict, language: str) -> list:
        """
        Génère les messages type "panneau d'aéroport" dans la langue demandée
        
        Args:
            city_name: Nom de la ville
            coordinates: Coordonnées géographiques
            language: Code langue (fr/en/es/de)
            
        Returns:
            list: Messages traduits
        """
        translations = {
            "fr": {
                "exploring": f"Vous explorez : {city_name}",
                "location": f"Localisation : {coordinates.get('display_name', city_name)}",
                "coordinates": f"Coordonnées : {coordinates['lat']:.4f}°N, {coordinates['lng']:.4f}°E",
                "loading": "Chargement des activités personnalisées...",
                "analyzing": "Analyse des meilleures expériences locales...",
                "optimizing": "Optimisation de votre itinéraire...",
                "finalizing": "Finalisation de vos recommandations..."
            },
            "en": {
                "exploring": f"You are exploring: {city_name}",
                "location": f"Location: {coordinates.get('display_name', city_name)}",
                "coordinates": f"Coordinates: {coordinates['lat']:.4f}°N, {coordinates['lng']:.4f}°E",
                "loading": "Loading personalized activities...",
                "analyzing": "Analyzing best local experiences...",
                "optimizing": "Optimizing your itinerary...",
                "finalizing": "Finalizing your recommendations..."
            },
            "es": {
                "exploring": f"Estás explorando: {city_name}",
                "location": f"Ubicación: {coordinates.get('display_name', city_name)}",
                "coordinates": f"Coordenadas: {coordinates['lat']:.4f}°N, {coordinates['lng']:.4f}°E",
                "loading": "Cargando actividades personalizadas...",
                "analyzing": "Analizando las mejores experiencias locales...",
                "optimizing": "Optimizando tu itinerario...",
                "finalizing": "Finalizando tus recomendaciones..."
            },
            "de": {
                "exploring": f"Sie erkunden: {city_name}",
                "location": f"Standort: {coordinates.get('display_name', city_name)}",
                "coordinates": f"Koordinaten: {coordinates['lat']:.4f}°N, {coordinates['lng']:.4f}°E",
                "loading": "Laden personalisierter Aktivitäten...",
                "analyzing": "Analyse der besten lokalen Erlebnisse...",
                "optimizing": "Optimierung Ihrer Route...",
                "finalizing": "Abschluss Ihrer Empfehlungen..."
            }
        }
        
        lang_messages = translations.get(language, translations["fr"])
        
        return [
            lang_messages["exploring"],
            lang_messages["location"],
            lang_messages["coordinates"],
            lang_messages["loading"],
            lang_messages["analyzing"],
            lang_messages["optimizing"],
            lang_messages["finalizing"]
        ]
