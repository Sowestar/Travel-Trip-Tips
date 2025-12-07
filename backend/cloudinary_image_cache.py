"""
☁️ CLOUDINARY IMAGE CACHE SERVICE
===================================

Système de cache intelligent pour images d'activités utilisant Cloudinary.

Objectifs :
1. Réduire les appels API vers Pexels/Unsplash (coût & rate limits)
2. Stocker des images de haute qualité pour monuments spécifiques
3. TTL intelligent basé sur la popularité
4. Anti-duplicate visuel

Architecture :
- MongoDB: métadonnées + mapping (activity → cloudinary_url)
- Cloudinary: stockage persistant des images
- Cache basé sur hash de requête pour retrouver images existantes

Author: Emergent AI
Date: December 2025
"""

import os
import hashlib
import cloudinary
import cloudinary.uploader
import cloudinary.api
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
import logging
import httpx

logger = logging.getLogger(__name__)

# Initialize Cloudinary
if os.getenv('CLOUDINARY_URL'):
    logger.info("🔧 Using CLOUDINARY_URL for configuration")
else:
    cloudinary.config(
        cloud_name=os.getenv('CLOUDINARY_CLOUD_NAME'),
        api_key=os.getenv('CLOUDINARY_API_KEY'),
        api_secret=os.getenv('CLOUDINARY_API_SECRET')
    )

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')

class CloudinaryImageCache:
    """Service de cache d'images avec Cloudinary"""
    
    def __init__(self):
        self.client = MongoClient(MONGO_URL)
        self.db = self.client[DB_NAME]
        self.cache_collection = self.db['image_cache']
        self.upload_folder = 'activity_images'
        
        # Créer les index pour recherche rapide (skip si existent déjà)
        try:
            self.cache_collection.create_index([("query_hash", 1)], background=True)
            self.cache_collection.create_index([("city", 1), ("activity_type", 1)], background=True)
            self.cache_collection.create_index([("expires_at", 1)], background=True)
            self.cache_collection.create_index([("usage_count", -1)], background=True)
        except Exception as e:
            logger.warning(f"⚠️ Index creation skipped (may already exist): {e}")
        
        logger.info("✅ CloudinaryImageCache initialized")
    
    def _generate_query_hash(self, city: str, activity_title: str, activity_type: str = "") -> str:
        """
        Génère un hash unique pour identifier une requête d'image
        
        Args:
            city: Nom de la ville
            activity_title: Titre de l'activité
            activity_type: Type d'activité (optionnel)
        
        Returns:
            Hash MD5 de la requête
        """
        # Normaliser les inputs
        city_norm = city.lower().strip()
        title_norm = activity_title.lower().strip()
        type_norm = activity_type.lower().strip() if activity_type else ""
        
        # Créer une clé unique
        query_key = f"{city_norm}|{title_norm}|{type_norm}"
        return hashlib.md5(query_key.encode()).hexdigest()
    
    def get_cached_image(self, city: str, activity_title: str, activity_type: str = "") -> Optional[Dict]:
        """
        Récupère une image du cache si elle existe
        
        Args:
            city: Nom de la ville
            activity_title: Titre de l'activité
            activity_type: Type d'activité
        
        Returns:
            Dict avec url et métadonnées si trouvé, None sinon
        """
        query_hash = self._generate_query_hash(city, activity_title, activity_type)
        
        # Chercher dans le cache
        cached = self.cache_collection.find_one({
            "query_hash": query_hash,
            "expires_at": {"$gt": datetime.now(timezone.utc)}
        })
        
        if cached:
            # Incrémenter le compteur d'utilisation
            self.cache_collection.update_one(
                {"_id": cached["_id"]},
                {
                    "$inc": {"usage_count": 1},
                    "$set": {"last_used_at": datetime.now(timezone.utc)}
                }
            )
            
            logger.info(f"✅ Cache HIT: {city} - {activity_title[:50]}")
            return {
                "url": cached["cloudinary_url"],
                "source": "cloudinary_cache",
                "photographer": cached.get("photographer", "Unknown"),
                "description": cached.get("description", ""),
                "cached_at": cached.get("created_at"),
                "usage_count": cached.get("usage_count", 0) + 1
            }
        
        logger.info(f"❌ Cache MISS: {city} - {activity_title[:50]}")
        return None
    
    async def upload_and_cache_image(
        self,
        image_url: str,
        city: str,
        activity_title: str,
        activity_type: str = "",
        photographer: str = "Unknown",
        description: str = "",
        source_api: str = "pexels",
        ttl_days: int = 90
    ) -> Optional[str]:
        """
        Télécharge une image depuis une URL externe et la cache dans Cloudinary
        
        Args:
            image_url: URL source de l'image
            city: Ville
            activity_title: Titre de l'activité
            activity_type: Type d'activité
            photographer: Nom du photographe
            description: Description de l'image
            source_api: API source (pexels, unsplash, etc.)
            ttl_days: Durée de validité du cache en jours
        
        Returns:
            URL Cloudinary si succès, None sinon
        """
        try:
            query_hash = self._generate_query_hash(city, activity_title, activity_type)
            
            # Vérifier si déjà en cache
            existing = self.cache_collection.find_one({"query_hash": query_hash})
            if existing and existing.get("cloudinary_url"):
                logger.info(f"📦 Image already cached: {query_hash}")
                return existing["cloudinary_url"]
            
            # Télécharger l'image depuis l'URL
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(image_url)
                if response.status_code != 200:
                    logger.error(f"❌ Failed to download image: {response.status_code}")
                    return None
                
                image_data = response.content
            
            # Upload vers Cloudinary
            city_slug = city.lower().replace(" ", "_")
            public_id = f"{city_slug}_{query_hash[:12]}"
            
            result = cloudinary.uploader.upload(
                image_data,
                folder=f"{self.upload_folder}/{city_slug}",
                public_id=public_id,
                resource_type='image',
                quality='auto:good',
                transformation=[
                    {'width': 1200, 'height': 800, 'crop': 'fill', 'gravity': 'auto'},
                    {'quality': 'auto:good'},
                    {'fetch_format': 'auto'}
                ],
                overwrite=False  # Ne pas écraser si existe déjà
            )
            
            cloudinary_url = result.get('secure_url')
            
            if not cloudinary_url:
                logger.error("❌ Cloudinary upload failed: no URL returned")
                return None
            
            # Sauvegarder dans MongoDB
            expires_at = datetime.now(timezone.utc) + timedelta(days=ttl_days)
            
            cache_doc = {
                "query_hash": query_hash,
                "city": city,
                "activity_title": activity_title,
                "activity_type": activity_type,
                "cloudinary_url": cloudinary_url,
                "cloudinary_public_id": result.get('public_id'),
                "original_url": image_url,
                "source_api": source_api,
                "photographer": photographer,
                "description": description,
                "usage_count": 0,
                "created_at": datetime.now(timezone.utc),
                "last_used_at": datetime.now(timezone.utc),
                "expires_at": expires_at,
                "width": result.get('width'),
                "height": result.get('height'),
                "format": result.get('format'),
                "bytes": result.get('bytes')
            }
            
            self.cache_collection.update_one(
                {"query_hash": query_hash},
                {"$set": cache_doc},
                upsert=True
            )
            
            logger.info(f"✅ Image cached successfully: {cloudinary_url}")
            logger.info(f"📊 Cache expires in {ttl_days} days")
            
            return cloudinary_url
            
        except Exception as e:
            logger.error(f"❌ Error caching image: {e}")
            return None
    
    def get_similar_images(
        self,
        city: str,
        activity_type: str = "",
        limit: int = 5
    ) -> List[Dict]:
        """
        Récupère des images similaires pour une ville/type d'activité
        
        Args:
            city: Nom de la ville
            activity_type: Type d'activité
            limit: Nombre max d'images à retourner
        
        Returns:
            Liste d'images similaires
        """
        query = {
            "city": {"$regex": city, "$options": "i"},
            "expires_at": {"$gt": datetime.now(timezone.utc)}
        }
        
        if activity_type:
            query["activity_type"] = {"$regex": activity_type, "$options": "i"}
        
        results = self.cache_collection.find(query).sort("usage_count", -1).limit(limit)
        
        images = []
        for doc in results:
            images.append({
                "url": doc["cloudinary_url"],
                "city": doc["city"],
                "activity_title": doc["activity_title"],
                "usage_count": doc.get("usage_count", 0),
                "photographer": doc.get("photographer", "Unknown")
            })
        
        return images
    
    def get_cache_stats(self) -> Dict:
        """Retourne des statistiques sur le cache"""
        total_cached = self.cache_collection.count_documents({})
        valid_cached = self.cache_collection.count_documents({
            "expires_at": {"$gt": datetime.now(timezone.utc)}
        })
        expired_cached = total_cached - valid_cached
        
        # Top 5 villes
        top_cities = list(self.cache_collection.aggregate([
            {"$group": {"_id": "$city", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 5}
        ]))
        
        # Images les plus utilisées
        top_used = list(self.cache_collection.find(
            {},
            {"_id": 0, "city": 1, "activity_title": 1, "usage_count": 1}
        ).sort("usage_count", -1).limit(5))
        
        return {
            "total_images": total_cached,
            "valid_images": valid_cached,
            "expired_images": expired_cached,
            "top_cities": top_cities,
            "most_used_images": top_used
        }
    
    def cleanup_expired(self) -> int:
        """
        Nettoie les entrées expirées du cache
        
        Returns:
            Nombre d'entrées supprimées
        """
        expired = self.cache_collection.find({
            "expires_at": {"$lt": datetime.now(timezone.utc)}
        })
        
        deleted_count = 0
        for doc in expired:
            try:
                # Supprimer de Cloudinary
                cloudinary_public_id = doc.get("cloudinary_public_id")
                if cloudinary_public_id:
                    cloudinary.uploader.destroy(cloudinary_public_id)
                
                # Supprimer de MongoDB
                self.cache_collection.delete_one({"_id": doc["_id"]})
                deleted_count += 1
                
            except Exception as e:
                logger.error(f"❌ Error deleting expired image: {e}")
        
        logger.info(f"🧹 Cleaned up {deleted_count} expired images")
        return deleted_count


# Instance globale
cache_service = CloudinaryImageCache()


async def get_or_cache_image(
    city: str,
    activity_title: str,
    activity_type: str = "",
    fallback_url: str = None,
    photographer: str = "Unknown",
    description: str = "",
    source_api: str = "pexels"
) -> Optional[str]:
    """
    Fonction utilitaire pour récupérer une image du cache ou la cacher
    
    Args:
        city: Ville
        activity_title: Titre de l'activité
        activity_type: Type d'activité
        fallback_url: URL de fallback si pas en cache
        photographer: Photographe
        description: Description
        source_api: API source
    
    Returns:
        URL de l'image (cache ou fallback)
    """
    # Essayer de récupérer du cache
    cached = cache_service.get_cached_image(city, activity_title, activity_type)
    if cached:
        return cached["url"]
    
    # Si pas en cache et fallback fourni, cacher l'image
    if fallback_url:
        cloudinary_url = await cache_service.upload_and_cache_image(
            image_url=fallback_url,
            city=city,
            activity_title=activity_title,
            activity_type=activity_type,
            photographer=photographer,
            description=description,
            source_api=source_api
        )
        return cloudinary_url if cloudinary_url else fallback_url
    
    return None
