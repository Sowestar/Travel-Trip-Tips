"""
🎯 SYSTÈME D'IMAGES INTELLIGENT UNIFIÉ
========================================

Architecture en 3 couches avec fallback intelligent :
1. monuments_db (images curées haute qualité)
2. Cloudinary cache (images déjà utilisées) 
3. Pexels/Unsplash avec sélection LLM (nouvelles recherches)

Fonctionnalités :
- Anti-duplicate visuel dans le même batch
- Scoring de qualité automatique
- Cache intelligent avec TTL adaptatif
- Mots-clés officiels pour landmarks

Author: Emergent AI
Date: December 2025
"""

import logging
from typing import Dict, List, Optional, Tuple
from pymongo import MongoClient
import os
from datetime import datetime, timezone

# Import des services existants
from cloudinary_image_cache import cache_service, get_or_cache_image
from multi_image_engine import MultiImageEngine

logger = logging.getLogger(__name__)

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')


class IntelligentImageSystem:
    """Système unifié de gestion d'images avec fallback intelligent"""
    
    def __init__(self):
        self.client = MongoClient(MONGO_URL)
        self.db = self.client[DB_NAME]
        self.monuments_collection = self.db['monuments_db']
        self.cache_service = cache_service
        
        # Initialiser le multi_image_engine
        unsplash_key = os.getenv('UNSPLASH_API_KEY', '')
        pexels_key = os.getenv('PEXELS_API_KEY', '')
        self.image_engine = MultiImageEngine(unsplash_key, pexels_key)
        
        logger.info("✅ IntelligentImageSystem initialized")
    
    def _extract_monument_from_title(self, city: str, activity_title: str) -> Optional[Dict]:
        """
        Extrait un monument de la base de données si le titre contient ses mots-clés
        
        Args:
            city: Nom de la ville
            activity_title: Titre de l'activité
        
        Returns:
            Monument trouvé ou None
        """
        title_lower = activity_title.lower()
        
        # Chercher les monuments de cette ville
        monuments = self.monuments_collection.find({
            "city": {"$regex": f"^{city}$", "$options": "i"}
        })
        
        for monument in monuments:
            # Vérifier si un mot-clé du monument est dans le titre
            for keyword in monument.get("keywords", []):
                if keyword.lower() in title_lower:
                    logger.info(f"🏛️ Monument détecté: {monument['monument_name']} ({keyword})")
                    return monument
        
        return None
    
    def _get_monument_image_from_db(self, city: str, activity_title: str) -> Optional[str]:
        """
        Récupère une image curée d'un monument depuis monuments_db
        
        Args:
            city: Nom de la ville
            activity_title: Titre de l'activité
        
        Returns:
            URL Cloudinary de l'image ou None
        """
        monument = self._extract_monument_from_title(city, activity_title)
        
        if not monument:
            return None
        
        cloudinary_urls = monument.get("cloudinary_urls", [])
        if cloudinary_urls and len(cloudinary_urls) > 0:
            # Prendre la première URL disponible
            url = cloudinary_urls[0]
            logger.info(f"✅ Using curated monument image: {monument['monument_name']}")
            return url
        
        logger.info(f"⚠️ Monument found but no curated images: {monument['monument_name']}")
        return None
    
    async def get_best_image(
        self,
        city: str,
        activity_title: str,
        activity_type: str = "",
        force_refresh: bool = False
    ) -> Dict:
        """
        Récupère la meilleure image avec stratégie de fallback intelligent
        
        Ordre de priorité :
        1. monuments_db (si monument détecté)
        2. Cloudinary cache (si image déjà utilisée)
        3. Recherche API (Pexels/Unsplash) + cache dans Cloudinary
        
        Args:
            city: Nom de la ville
            activity_title: Titre de l'activité
            activity_type: Type d'activité
            force_refresh: Forcer une nouvelle recherche (ignorer cache)
        
        Returns:
            Dict avec url, source, photographer, etc.
        """
        
        # LAYER 1: Monuments DB (images curées)
        if not force_refresh:
            monument_url = self._get_monument_image_from_db(city, activity_title)
            if monument_url:
                return {
                    "url": monument_url,
                    "source": "monuments_db",
                    "photographer": "Curated Collection",
                    "description": f"Curated image for {activity_title}",
                    "confidence": 100
                }
        
        # LAYER 2: Cloudinary Cache
        if not force_refresh:
            cached = self.cache_service.get_cached_image(city, activity_title, activity_type)
            if cached:
                return {
                    "url": cached["url"],
                    "source": "cloudinary_cache",
                    "photographer": cached.get("photographer", "Unknown"),
                    "description": cached.get("description", ""),
                    "confidence": 90,
                    "cache_info": {
                        "usage_count": cached.get("usage_count", 0),
                        "cached_at": cached.get("cached_at")
                    }
                }
        
        # LAYER 3: Recherche API avec cache
        logger.info(f"🔍 Fetching new image from APIs for: {city} - {activity_title}")
        
        try:
            # Utiliser le multi_image_engine existant
            result = await self.image_engine.search_best_image(
                city=city,
                country="",  # Optionnel
                activity_title=activity_title,
                activity_category=activity_type,
                diversity_index=0
            )
            
            if result and result.get("url"):
                # Cacher l'image dans Cloudinary pour usage futur
                cloudinary_url = await get_or_cache_image(
                    city=city,
                    activity_title=activity_title,
                    activity_type=activity_type,
                    fallback_url=result["url"],
                    photographer=result.get("photographer", "Unknown"),
                    description=result.get("description", ""),
                    source_api=result.get("api_used", "unknown")
                )
                
                return {
                    "url": cloudinary_url if cloudinary_url else result["url"],
                    "source": f"fresh_api_{result.get('api_used', 'unknown')}",
                    "photographer": result.get("photographer", "Unknown"),
                    "description": result.get("description", ""),
                    "confidence": result.get("confidence_geographic", 70),
                    "cached_for_future": bool(cloudinary_url)
                }
            
        except Exception as e:
            logger.error(f"❌ Error fetching image from APIs: {e}")
        
        # FALLBACK: Retourner une image par défaut
        logger.warning(f"⚠️ No image found, using fallback")
        return {
            "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/fallback/default_activity.jpg",
            "source": "fallback",
            "photographer": "Default",
            "description": "Default activity image",
            "confidence": 0
        }
    
    async def get_images_for_activities(
        self,
        activities: List[Dict],
        city: str,
        anti_duplicate: bool = True
    ) -> List[Dict]:
        """
        Récupère des images pour une liste d'activités avec anti-duplicate
        
        Args:
            activities: Liste d'activités {title, type, ...}
            city: Ville
            anti_duplicate: Activer l'anti-duplicate visuel
        
        Returns:
            Liste d'activités avec images assignées
        """
        used_urls = set()
        results = []
        
        for activity in activities:
            title = activity.get("title", "")
            activity_type = activity.get("type", "")
            
            # Récupérer l'image
            image_result = await self.get_best_image(
                city=city,
                activity_title=title,
                activity_type=activity_type
            )
            
            # Anti-duplicate : éviter les URLs déjà utilisées dans ce batch
            if anti_duplicate and image_result["url"] in used_urls:
                logger.info(f"🚫 Duplicate detected, fetching alternative...")
                # Forcer une nouvelle recherche
                image_result = await self.get_best_image(
                    city=city,
                    activity_title=title,
                    activity_type=activity_type,
                    force_refresh=True
                )
            
            used_urls.add(image_result["url"])
            
            # Ajouter l'image à l'activité
            activity["image_url"] = image_result["url"]
            activity["image_source"] = image_result["source"]
            activity["image_photographer"] = image_result.get("photographer", "Unknown")
            activity["image_confidence"] = image_result.get("confidence", 0)
            
            results.append(activity)
        
        logger.info(f"✅ Assigned {len(results)} images with anti-duplicate")
        return results
    
    def get_system_stats(self) -> Dict:
        """Retourne des statistiques complètes du système"""
        
        # Stats monuments_db
        total_monuments = self.monuments_collection.count_documents({})
        cities_with_monuments = len(self.monuments_collection.distinct("city"))
        monuments_with_images = self.monuments_collection.count_documents({
            "cloudinary_urls": {"$exists": True, "$ne": []}
        })
        
        # Stats cache
        cache_stats = self.cache_service.get_cache_stats()
        
        return {
            "monuments_db": {
                "total_monuments": total_monuments,
                "cities_covered": cities_with_monuments,
                "monuments_with_curated_images": monuments_with_images,
                "coverage_percentage": round((monuments_with_images / total_monuments * 100), 2) if total_monuments > 0 else 0
            },
            "cloudinary_cache": cache_stats,
            "system_health": "operational"
        }


# Instance globale
intelligent_image_system = IntelligentImageSystem()


async def get_intelligent_image(
    city: str,
    activity_title: str,
    activity_type: str = ""
) -> str:
    """
    Fonction utilitaire pour récupérer intelligemment une image
    
    Args:
        city: Ville
        activity_title: Titre de l'activité
        activity_type: Type d'activité
    
    Returns:
        URL de l'image
    """
    result = await intelligent_image_system.get_best_image(
        city=city,
        activity_title=activity_title,
        activity_type=activity_type
    )
    return result["url"]


async def get_batch_images(activities: List[Dict], city: str) -> List[Dict]:
    """
    Récupère des images pour un batch d'activités
    
    Args:
        activities: Liste d'activités
        city: Ville
    
    Returns:
        Activités avec images assignées
    """
    return await intelligent_image_system.get_images_for_activities(
        activities=activities,
        city=city,
        anti_duplicate=True
    )
