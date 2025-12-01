"""
Cache de photos par pays pour les villes rares
Système auto-alimenté qui s'améliore avec l'usage
"""
import logging
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


class CountryPhotoCache:
    """
    Système de cache intelligent par pays
    - Niveau 1 : Photos génériques du pays (fallback rapide)
    - Niveau 2 : Photos spécifiques de la ville (auto-alimenté)
    """
    
    # Cache statique de photos par pays (fallback immédiat)
    COUNTRY_FALLBACK_PHOTOS = {
        "Kyrgyzstan": [
            "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=800&q=80",  # Issyk-Kul Lake
            "https://images.unsplash.com/photo-1612544409025-e4c19743a235?w=800&q=80",  # Mountains
            "https://images.unsplash.com/photo-1626285861696-834d0e43f19b?w=800&q=80",  # Bishkek
            "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=800&q=80",  # Nature
            "https://images.pexels.com/photos/2649403/pexels-photo-2649403.jpeg?w=800&q=80",  # Central Asia
            "https://images.pexels.com/photos/3566187/pexels-photo-3566187.jpeg?w=800&q=80",  # Mountains
        ],
        "Kazakhstan": [
            "https://images.unsplash.com/photo-1596422846543-75c6fc197f07?w=800&q=80",  # Almaty
            "https://images.unsplash.com/photo-1584738766473-61c083514bf4?w=800&q=80",  # Astana
            "https://images.unsplash.com/photo-1600968222688-1c0c8b8b7e0b?w=800&q=80",  # Landscape
        ],
        "Mongolia": [
            "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=800&q=80",  # Steppes
            "https://images.unsplash.com/photo-1589307357838-2b43c89d9c2f?w=800&q=80",  # Ulaanbaatar
        ],
        "Uzbekistan": [
            "https://images.unsplash.com/photo-1596422846543-75c6fc197f07?w=800&q=80",  # Samarkand
            "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=800&q=80",  # Bukhara
        ],
        # Ajouter d'autres pays au fur et à mesure
    }
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.city_photo_cache
    
    async def get_photos(self, city: str, country: str, count: int = 8) -> Dict:
        """
        Récupère les photos avec stratégie intelligente :
        1. Cache ville si existe → retourner
        2. Sinon, cache pays → retourner + lancer chargement ville en arrière-plan
        3. Sinon, photos génériques → retourner + lancer chargement pays
        """
        logger.info(f"🔍 Searching photos for {city}, {country}")
        
        # 1️⃣ Essayer le cache ville spécifique
        city_cache = await self.collection.find_one({"city": city, "country": country})
        if city_cache and city_cache.get("photos"):
            logger.info(f"✅ Found {len(city_cache['photos'])} photos in city cache")
            return {
                "photos": city_cache["photos"][:count],
                "source": "city_cache",
                "needs_refresh": False
            }
        
        # 2️⃣ Essayer le cache pays
        country_cache = await self.collection.find_one({"country": country, "city": None})
        if country_cache and country_cache.get("photos"):
            logger.info(f"✅ Found {len(country_cache['photos'])} photos in country cache")
            return {
                "photos": country_cache["photos"][:count],
                "source": "country_cache",
                "needs_refresh": True,  # Signal pour charger les photos de la ville
                "city_to_load": city
            }
        
        # 3️⃣ Fallback : photos génériques du pays
        if country in self.COUNTRY_FALLBACK_PHOTOS:
            photos = self.COUNTRY_FALLBACK_PHOTOS[country][:count]
            logger.info(f"✅ Using {len(photos)} fallback photos for {country}")
            return {
                "photos": [{"url": url, "alt": country, "source": "fallback"} for url in photos],
                "source": "fallback",
                "needs_refresh": True,
                "city_to_load": city
            }
        
        # 4️⃣ Aucun cache : retourner vide et déclencher chargement
        logger.warning(f"⚠️ No photos found for {city}, {country}")
        return {
            "photos": [],
            "source": "none",
            "needs_refresh": True,
            "city_to_load": city
        }
    
    async def save_city_photos(self, city: str, country: str, photos: List[Dict]):
        """
        Sauvegarde les photos d'une ville dans le cache
        Auto-alimentation du système
        """
        try:
            await self.collection.update_one(
                {"city": city, "country": country},
                {
                    "$set": {
                        "city": city,
                        "country": country,
                        "photos": photos,
                        "updated_at": None  # MongoDB $currentDate
                    }
                },
                upsert=True
            )
            logger.info(f"✅ Cached {len(photos)} photos for {city}, {country}")
        except Exception as e:
            logger.error(f"❌ Failed to cache photos: {e}")
    
    async def save_country_photos(self, country: str, photos: List[Dict]):
        """
        Sauvegarde les photos génériques d'un pays
        """
        try:
            await self.collection.update_one(
                {"country": country, "city": None},
                {
                    "$set": {
                        "country": country,
                        "city": None,
                        "photos": photos,
                        "updated_at": None
                    }
                },
                upsert=True
            )
            logger.info(f"✅ Cached {len(photos)} country photos for {country}")
        except Exception as e:
            logger.error(f"❌ Failed to cache country photos: {e}")
    
    def get_country_from_destination(self, destination: str) -> Optional[str]:
        """
        Extrait le pays d'une destination "Ville, Pays"
        """
        if "," in destination:
            return destination.split(",")[-1].strip()
        return None
    
    def get_city_from_destination(self, destination: str) -> str:
        """
        Extrait la ville d'une destination "Ville, Pays"
        """
        if "," in destination:
            return destination.split(",")[0].strip()
        return destination
