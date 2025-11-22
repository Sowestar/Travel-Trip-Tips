"""
🗄️ IMAGE CACHE - Système de cache pour images Unsplash
=======================================================

Stocke les URLs d'images en MongoDB pour réutilisation.
Réduit drastiquement les appels API Unsplash.
"""

import hashlib
import logging
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient

logger = logging.getLogger(__name__)


class ImageCache:
    """Cache d'images Unsplash en MongoDB"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db['image_cache']
        logger.info("ImageCache initialized")
    
    @staticmethod
    def _generate_key(activity_title: str, city: str) -> str:
        """
        Génère une clé unique pour chaque combinaison activité+ville
        
        Ex: "Tour Eiffel" + "Paris" → "md5_hash"
        """
        # Normaliser (lowercase, strip)
        normalized = f"{activity_title.lower().strip()}_{city.lower().strip()}"
        # Hash MD5 pour clé courte
        return hashlib.md5(normalized.encode()).hexdigest()
    
    async def get(self, activity_title: str, city: str) -> str:
        """
        Récupère une image du cache
        
        Returns:
            URL de l'image ou None si pas en cache
        """
        cache_key = self._generate_key(activity_title, city)
        
        try:
            cached = await self.collection.find_one({"_id": cache_key})
            
            if cached:
                image_url = cached.get('image_url')
                hits = cached.get('hits', 0) + 1
                
                # Mettre à jour le compteur
                await self.collection.update_one(
                    {"_id": cache_key},
                    {
                        "$set": {"last_used": datetime.now(timezone.utc)},
                        "$inc": {"hits": 1}
                    }
                )
                
                logger.info(f"✅ CACHE HIT: {activity_title[:30]} (hits: {hits})")
                return image_url
            else:
                logger.info(f"❌ CACHE MISS: {activity_title[:30]}")
                return None
        
        except Exception as e:
            logger.error(f"Cache GET error: {e}")
            return None
    
    async def set(self, activity_title: str, city: str, image_url: str):
        """
        Stocke une image dans le cache
        """
        cache_key = self._generate_key(activity_title, city)
        
        try:
            await self.collection.update_one(
                {"_id": cache_key},
                {
                    "$set": {
                        "activity_title": activity_title,
                        "city": city,
                        "image_url": image_url,
                        "created_at": datetime.now(timezone.utc),
                        "last_used": datetime.now(timezone.utc),
                        "hits": 0
                    }
                },
                upsert=True
            )
            
            logger.info(f"💾 CACHE SET: {activity_title[:30]}")
        
        except Exception as e:
            logger.error(f"Cache SET error: {e}")
    
    async def get_stats(self) -> dict:
        """Statistiques du cache"""
        try:
            total = await self.collection.count_documents({})
            
            # Top 10 images les plus utilisées
            top_used = await self.collection.find().sort("hits", -1).limit(10).to_list(10)
            
            return {
                "total_cached": total,
                "top_used": [
                    {
                        "title": doc.get("activity_title"),
                        "hits": doc.get("hits", 0)
                    }
                    for doc in top_used
                ]
            }
        except Exception as e:
            logger.error(f"Cache STATS error: {e}")
            return {"total_cached": 0, "top_used": []}
