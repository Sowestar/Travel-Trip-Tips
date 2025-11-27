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
import cloudinary.api
import cloudinary.uploader
from typing import Optional
from photo_validator import LoadingPhotoValidator
from city_photos_cache import get_cached_photos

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
    
    def detect_continent(self, city_name: str, coordinates: Optional[dict] = None) -> str:
        """
        Détecte le continent d'une ville basé sur le nom ou les coordonnées
        
        Args:
            city_name: Nom de la ville (peut inclure le pays)
            coordinates: Dict avec lat/lng (optionnel)
            
        Returns:
            str: Nom du continent (Europe, America, Asia, Oceania, Africa, Antarctica)
        """
        city_lower = city_name.lower()
        
        # Mapping pays → continent
        # Format: pays clé → continent
        country_to_continent = {
            # Europe
            'france': 'Europe', 'paris': 'Europe', 'lyon': 'Europe', 'marseille': 'Europe',
            'germany': 'Europe', 'berlin': 'Europe', 'munich': 'Europe', 'frankfurt': 'Europe',
            'italy': 'Europe', 'rome': 'Europe', 'milan': 'Europe', 'venice': 'Europe',
            'spain': 'Europe', 'madrid': 'Europe', 'barcelona': 'Europe', 'sevilla': 'Europe',
            'uk': 'Europe', 'london': 'Europe', 'manchester': 'Europe', 'edinburgh': 'Europe',
            'portugal': 'Europe', 'lisbon': 'Europe', 'porto': 'Europe',
            'greece': 'Europe', 'athens': 'Europe', 'santorini': 'Europe',
            'netherlands': 'Europe', 'amsterdam': 'Europe', 'rotterdam': 'Europe',
            'belgium': 'Europe', 'brussels': 'Europe', 'bruges': 'Europe',
            'switzerland': 'Europe', 'zurich': 'Europe', 'geneva': 'Europe',
            'austria': 'Europe', 'vienna': 'Europe', 'salzburg': 'Europe',
            'poland': 'Europe', 'warsaw': 'Europe', 'krakow': 'Europe',
            'czech': 'Europe', 'prague': 'Europe',
            'russia': 'Europe', 'moscow': 'Europe', 'st petersburg': 'Europe',
            'sweden': 'Europe', 'stockholm': 'Europe',
            'norway': 'Europe', 'oslo': 'Europe',
            'denmark': 'Europe', 'copenhagen': 'Europe',
            'finland': 'Europe', 'helsinki': 'Europe',
            'ireland': 'Europe', 'dublin': 'Europe',
            'croatia': 'Europe', 'zagreb': 'Europe', 'dubrovnik': 'Europe',
            'hungary': 'Europe', 'budapest': 'Europe',
            'romania': 'Europe', 'bucharest': 'Europe',
            
            # America (North + South)
            'usa': 'America', 'new york': 'America', 'los angeles': 'America', 'chicago': 'America',
            'san francisco': 'America', 'miami': 'America', 'boston': 'America', 'washington': 'America',
            'canada': 'America', 'toronto': 'America', 'vancouver': 'America', 'montreal': 'America',
            'mexico': 'America', 'mexico city': 'America', 'cancun': 'America',
            'brazil': 'America', 'rio': 'America', 'sao paulo': 'America',
            'argentina': 'America', 'buenos aires': 'America',
            'chile': 'America', 'santiago': 'America',
            'peru': 'America', 'lima': 'America', 'cusco': 'America',
            'colombia': 'America', 'bogota': 'America', 'medellin': 'America',
            'venezuela': 'America', 'caracas': 'America',
            
            # Asia
            'china': 'Asia', 'beijing': 'Asia', 'shanghai': 'Asia', 'hong kong': 'Asia',
            'japan': 'Asia', 'tokyo': 'Asia', 'kyoto': 'Asia', 'osaka': 'Asia',
            'korea': 'Asia', 'seoul': 'Asia', 'busan': 'Asia',
            'india': 'Asia', 'delhi': 'Asia', 'mumbai': 'Asia', 'bangalore': 'Asia',
            'thailand': 'Asia', 'bangkok': 'Asia', 'phuket': 'Asia', 'chiang mai': 'Asia',
            'vietnam': 'Asia', 'hanoi': 'Asia', 'ho chi minh': 'Asia', 'saigon': 'Asia',
            'singapore': 'Asia',
            'malaysia': 'Asia', 'kuala lumpur': 'Asia',
            'indonesia': 'Asia', 'jakarta': 'Asia', 'bali': 'Asia',
            'philippines': 'Asia', 'manila': 'Asia',
            'taiwan': 'Asia', 'taipei': 'Asia',
            'uae': 'Asia', 'dubai': 'Asia', 'abu dhabi': 'Asia',
            'israel': 'Asia', 'tel aviv': 'Asia', 'jerusalem': 'Asia',
            'turkey': 'Asia', 'istanbul': 'Asia', 'ankara': 'Asia',
            'saudi': 'Asia', 'riyadh': 'Asia',
            
            # Oceania
            'australia': 'Oceania', 'sydney': 'Oceania', 'melbourne': 'Oceania', 'brisbane': 'Oceania',
            'new zealand': 'Oceania', 'auckland': 'Oceania', 'wellington': 'Oceania',
            'fiji': 'Oceania',
            
            # Africa
            'egypt': 'Africa', 'cairo': 'Africa',
            'morocco': 'Africa', 'marrakech': 'Africa', 'casablanca': 'Africa',
            'south africa': 'Africa', 'cape town': 'Africa', 'johannesburg': 'Africa',
            'kenya': 'Africa', 'nairobi': 'Africa',
            'tanzania': 'Africa',
            'tunisia': 'Africa', 'tunis': 'Africa',
            'algeria': 'Africa', 'algiers': 'Africa',
        }
        
        # Recherche par nom de ville/pays
        for keyword, continent in country_to_continent.items():
            if keyword in city_lower:
                logger.info(f"🌍 Detected continent: {continent} (from '{keyword}' in '{city_name}')")
                return continent
        
        # Si coordonnées disponibles, détecter par lat/lng
        if coordinates:
            lat = coordinates.get('lat', 0)
            lng = coordinates.get('lng', 0)
            
            # Règles approximatives par coordonnées
            if -35 <= lat <= 72:
                if -25 <= lng <= 45:
                    return 'Europe'
                elif 45 <= lng <= 180:
                    return 'Asia'
                elif -180 <= lng <= -35:
                    return 'America'
            elif -50 <= lat <= -10:
                if 110 <= lng <= 180:
                    return 'Oceania'
                elif -25 <= lng <= 60:
                    return 'Africa'
                else:
                    return 'America'
            elif lat < -60:
                return 'Antarctica'
        
        # Fallback : Europe par défaut (TTT est un site FR)
        logger.warning(f"⚠️  Could not detect continent for '{city_name}', defaulting to Europe")
        return 'Europe'
    
    def get_globe_video_url(self, continent: str) -> str:
        """
        Retourne l'URL Cloudinary de la vidéo du globe correspondant au continent
        
        Args:
            continent: Nom du continent
            
        Returns:
            str: URL Cloudinary de la vidéo
        """
        video_path = CONTINENT_GLOBE_VIDEOS.get(continent, CONTINENT_GLOBE_VIDEOS['Europe'])
        
        if self.cloudinary_enabled:
            # Construire l'URL Cloudinary pour les vidéos
            cloud_name = cloudinary.config().cloud_name
            video_url = f"https://res.cloudinary.com/{cloud_name}/video/upload/{video_path}"
            
            logger.info(f"🎬 Using continent-specific video: {video_url}")
            return video_url
        else:
            # Fallback vers une vidéo générique si Cloudinary désactivé
            logger.warning("⚠️ Cloudinary not enabled, using fallback video")
            return "https://res.cloudinary.com/demo/video/upload/v1690476958/samples/sea-turtle.mp4"
    
    async def _check_cloudinary_cache(self, city_name: str) -> list:
        """Vérifie si des photos pour cette ville sont déjà en cache dans Cloudinary"""
        if not self.cloudinary_enabled:
            return []
        
        try:
            # Normaliser le nom de ville pour le chemin
            city_slug = city_name.lower().replace(' ', '_').replace(',', '')
            folder_path = f"cache/city_photos/{city_slug}"
            
            result = cloudinary.api.resources(
                type="upload",
                resource_type="image",
                prefix=folder_path,
                max_results=10
            )
            
            if result.get('resources'):
                logger.info(f"💾 Found {len(result['resources'])} cached photos for {city_name}")
                return [
                    {
                        "url": res['secure_url'],
                        "thumb": res['secure_url'],
                        "description": f"{city_name} - Cached",
                        "source": "cloudinary_cache",
                        "score": 100
                    }
                    for res in result['resources']
                ]
            else:
                logger.info(f"📭 No cached photos found for {city_name}")
                return []
        except Exception as e:
            logger.error(f"Error checking Cloudinary cache: {e}")
            return []
    
    async def _save_to_cloudinary_cache(self, city_name: str, photos: list) -> None:
        """Sauvegarde les photos dans le cache Cloudinary"""
        if not self.cloudinary_enabled:
            return
        
        try:
            # Normaliser le nom de ville pour le chemin
            city_slug = city_name.lower().replace(' ', '_').replace(',', '')
            folder_path = f"cache/city_photos/{city_slug}"
            
            logger.info(f"💾 Saving {len(photos)} photos to Cloudinary cache...")
            
            for i, photo in enumerate(photos[:10]):  # Max 10 photos
                try:
                    # Upload depuis l'URL externe
                    result = cloudinary.uploader.upload(
                        photo['url'],
                        folder=folder_path,
                        public_id=f"photo_{i+1}",
                        overwrite=True,
                        resource_type="image"
                    )
                    logger.info(f"  ✅ Cached photo {i+1}/10: {result['secure_url'][:60]}...")
                except Exception as upload_error:
                    logger.warning(f"  ⚠️  Failed to cache photo {i+1}: {upload_error}")
                    continue
            
            logger.info(f"💾 Successfully cached photos for {city_name}")
        except Exception as e:
            logger.error(f"Error saving to Cloudinary cache: {e}")
    
    async def fetch_loading_photos(self, city_name: str, count: int = 10) -> list:
        """
        Récupère photos d'ambiance validées pour l'écran de chargement
        OPTIMISÉ: Utilise UNIQUEMENT le cache pré-configuré (pas d'APIs externes)
        
        Args:
            city_name: Nom de la ville
            count: Nombre de photos à récupérer (défaut: 10)
            
        Returns:
            list: Liste de dictionnaires avec {url, description, source}
        """
        # UNIQUEMENT: Vérifier les photos pré-cachées pour grandes villes
        precached_photos = get_cached_photos(city_name)
        if precached_photos:
            logger.info(f"🎉 Using {len(precached_photos)} pre-cached photos for {city_name}!")
            return precached_photos[:count]
        
        # Si ville pas dans le cache, retourner liste vide (pas de photos aléatoires)
        logger.warning(f"⚠️ No pre-cached photos for {city_name}, returning empty list")
        return []
        
        # Étape 1: Vérifier le cache Cloudinary
        cached_photos = await self._check_cloudinary_cache(city_name)
        if len(cached_photos) >= count:
            logger.info(f"🎉 Using {len(cached_photos)} photos from Cloudinary cache!")
            return cached_photos[:count]
        
        # Commencer avec les photos pré-cachées ou en cache
        validated_photos = precached_photos[:count] if precached_photos else cached_photos
        queries = LoadingPhotoValidator.build_loading_query(city_name)
        
        logger.info(f"🎨 Fetching {count} loading photos for '{city_name}'")
        
        # Essayer Unsplash d'abord (limite de temps pour éviter timeout)
        if self.unsplash_key and len(validated_photos) < count:
            for query in queries[:3]:  # Réduire à 3 queries principales pour performance
                if len(validated_photos) >= count:
                    break
                    
                photos = await self._fetch_unsplash_photos(query, per_page=3)
                for photo in photos:
                    if len(validated_photos) >= count:
                        break
                    
                    # Valider la photo avec le nom de ville
                    validation = LoadingPhotoValidator.validate_loading_photo(
                        photo.get('description', ''),
                        photo.get('alt_description', ''),
                        city_name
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
            logger.info(f"📸 Trying Pexels to get {remaining} more photos...")
            for query in queries[5:]:  # Queries restantes
                if len(validated_photos) >= count:
                    break
                    
                photos = await self._fetch_pexels_photos(query, per_page=3)
                for photo in photos:
                    if len(validated_photos) >= count:
                        break
                    
                    # Valider la photo avec le nom de ville
                    validation = LoadingPhotoValidator.validate_loading_photo(
                        photo.get('alt', ''),
                        '',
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
        
        # Compléter avec Wikimedia Commons en dernier recours
        if len(validated_photos) < count:
            remaining = count - len(validated_photos)
            logger.info(f"📸 Trying Wikimedia Commons to get {remaining} more photos...")
            for query in queries:
                if len(validated_photos) >= count:
                    break
                    
                photos = await self._fetch_wikimedia_photos(query, per_page=3)
                for photo in photos:
                    if len(validated_photos) >= count:
                        break
                    
                    # Valider la photo avec le nom de ville
                    validation = LoadingPhotoValidator.validate_loading_photo(
                        photo.get('description', ''),
                        photo.get('title', ''),
                        city_name
                    )
                    
                    if validation['valid']:
                        validated_photos.append({
                            "url": photo['url'],
                            "thumb": photo.get('thumb', photo['url']),
                            "description": photo.get('title', city_name),
                            "source": "wikimedia",
                            "score": validation['score']
                        })
                        logger.info(f"✅ Validated Wikimedia photo {len(validated_photos)}/{count}")
        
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
        
        # Sauvegarder dans le cache Cloudinary pour la prochaine fois (async, non-bloquant)
        if len(validated_photos) >= count and len(cached_photos) == 0:
            asyncio.create_task(self._save_to_cloudinary_cache(city_name, validated_photos))
        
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
    
    async def _fetch_wikimedia_photos(self, query: str, per_page: int = 10) -> list:
        """Récupère des photos depuis Wikimedia Commons"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Wikimedia Commons API (via Wikimedia REST API)
                response = await client.get(
                    "https://commons.wikimedia.org/w/api.php",
                    params={
                        "action": "query",
                        "format": "json",
                        "generator": "search",
                        "gsrnamespace": "6",  # File namespace
                        "gsrsearch": query,
                        "gsrlimit": per_page,
                        "prop": "imageinfo",
                        "iiprop": "url|extmetadata",
                        "iiurlwidth": 1200
                    },
                    headers={"User-Agent": "TravelTripNTips/1.0"}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    pages = data.get('query', {}).get('pages', {})
                    
                    photos = []
                    for page_id, page_data in pages.items():
                        if 'imageinfo' in page_data and page_data['imageinfo']:
                            imageinfo = page_data['imageinfo'][0]
                            
                            # Filtrer les images non-photo (SVG, etc.)
                            if imageinfo.get('url', '').endswith(('.svg', '.SVG')):
                                continue
                            
                            photos.append({
                                "url": imageinfo.get('url', ''),
                                "thumb": imageinfo.get('thumburl', ''),
                                "title": page_data.get('title', '').replace('File:', ''),
                                "description": imageinfo.get('extmetadata', {}).get('ImageDescription', {}).get('value', '')
                            })
                    
                    return photos
                else:
                    logger.warning(f"Wikimedia API error: {response.status_code}")
                    return []
        except Exception as e:
            logger.error(f"Error fetching Wikimedia photos: {e}")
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
    
    def _get_fallback_photos(self) -> list:
        """
        Retourne des photos de fallback statiques (RAPIDE - pas d'API externe)
        Photos génériques de haute qualité depuis Unsplash avec URLs statiques
        """
        fallback_photos = [
            {
                "url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80",
                "description": "Beautiful mountain landscape",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=400&q=80",
                "description": "City skyline at sunset",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1506197603052-3cc9c3a201bd?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1506197603052-3cc9c3a201bd?w=400&q=80",
                "description": "Ocean waves and beach",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=400&q=80",
                "description": "Forest path in nature",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=400&q=80",
                "description": "City architecture",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&q=80",
                "description": "Travel destination",
                "source": "fallback_static",
                "score": 80
            },
            {
                "url": "https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=1200&q=80",
                "thumb": "https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=400&q=80",
                "description": "Beautiful landscape view",
                "source": "fallback_static",
                "score": 80
            }
        ]
        
        logger.info(f"🖼️  Using {len(fallback_photos)} static fallback photos (INSTANT)")
        return fallback_photos
    
    async def get_city_data(self, city_name: str, language: str = 'en') -> dict:
        """
        Récupère toutes les données pour l'écran de chargement
        OPTIMISÉ: Retourne immédiatement vidéo + continent + photos du cache si disponible
        
        Args:
            city_name: Nom de la ville
            language: Code langue (fr, en, es, de)
            
        Returns:
            dict: Données complètes (photos, vidéo, messages, continent)
        """
        continent = self.detect_continent(city_name)
        video_url = self.get_globe_video_url(continent)
        
        # PRIORITÉ 1: Vérifier si des photos pré-cachées existent pour cette ville
        precached_photos = get_cached_photos(city_name)
        if precached_photos:
            logger.info(f"🎉 Using {len(precached_photos)} pre-cached photos for {city_name} (INSTANT)")
            photos = precached_photos
        else:
            # Fallback: utiliser des photos génériques si ville pas en cache
            logger.info(f"📸 No pre-cached photos for {city_name}, using generic fallback")
            photos = self._get_fallback_photos()
        
        # Coordonnées par défaut (Paris) - pas de requête API pour la vitesse
        coordinates = {"lat": 48.8566, "lng": 2.3522, "display_name": city_name}
        
        # Générer messages split-flap
        split_flap_messages = self._generate_split_flap_messages(
            city_name, 
            coordinates,
            language
        )
        
        return {
            "city_name": city_name,
            "continent": continent,
            "globe_video_url": video_url,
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
