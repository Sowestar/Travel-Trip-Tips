"""
💾 IMAGE CACHE SERVICE
Cache intelligent pour les recherches d'images

Fonctionnalités :
- Cache en mémoire (TTL 1h)
- Cache MongoDB (TTL 7 jours)
- Évite les requêtes répétées vers Unsplash/Pexels
- Garantit la cohérence des images
"""

import os
import asyncio
import hashlib
from typing import Optional, Dict
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URL

# MongoDB connection - image cache lives in triptease DB
mongo_client = AsyncIOMotorClient(MONGO_URL)
db = mongo_client[os.getenv('DB_NAME', 'triptease')]

# Cache en mémoire (pour les requêtes fréquentes)
_memory_cache = {}
_cache_ttl_memory = 3600  # 1 heure

# TTL pour MongoDB
_cache_ttl_mongo = 7 * 24 * 3600  # 7 jours


def generate_cache_key(
    activity_title: str,
    city: str,
    country: str,
    tags: list
) -> str:
    """
    Génère une clé de cache unique pour une activité
    """
    # Normaliser les paramètres
    normalized = f"{activity_title.lower()}|{city.lower()}|{country.lower()}|{'|'.join(sorted(tags))}"
    return hashlib.md5(normalized.encode()).hexdigest()


async def get_cached_image(
    activity_title: str,
    city: str,
    country: str,
    tags: list
) -> Optional[Dict]:
    """
    Récupère une image depuis le cache (mémoire puis MongoDB)
    
    Returns: {
        'image_url': str,
        'metadata': Dict,
        'cached_at': datetime,
        'source': 'memory' | 'mongodb'
    } ou None
    """
    cache_key = generate_cache_key(activity_title, city, country, tags)
    
    # 1. Vérifier cache mémoire
    if cache_key in _memory_cache:
        cached = _memory_cache[cache_key]
        age = (datetime.utcnow() - cached['cached_at']).total_seconds()
        
        if age < _cache_ttl_memory:
            print(f"  💾 CACHE MEMORY HIT: {activity_title[:40]}... (age: {int(age)}s)")
            return {**cached, 'source': 'memory'}
        else:
            # Expir é
            del _memory_cache[cache_key]
    
    # 2. Vérifier cache MongoDB
    try:
        cached_doc = await db.image_cache.find_one({
            'cache_key': cache_key,
            'expires_at': {'$gt': datetime.utcnow()}
        })
        
        if cached_doc:
            age = (datetime.utcnow() - cached_doc['cached_at']).total_seconds()
            print(f"  💾 CACHE MONGODB HIT: {activity_title[:40]}... (age: {int(age/3600)}h)")
            
            result = {
                'image_url': cached_doc['image_url'],
                'metadata': cached_doc.get('metadata', {}),
                'cached_at': cached_doc['cached_at'],
                'source': 'mongodb'
            }
            
            # Remettre en mémoire pour accès rapide
            _memory_cache[cache_key] = result
            
            return result
    except Exception as e:
        print(f"  ⚠️ Erreur lecture cache MongoDB: {e}")
    
    return None


async def set_cached_image(
    activity_title: str,
    city: str,
    country: str,
    tags: list,
    image_url: str,
    metadata: Dict
) -> bool:
    """
    Sauvegarde une image dans le cache (mémoire + MongoDB)
    """
    cache_key = generate_cache_key(activity_title, city, country, tags)
    now = datetime.utcnow()
    
    cache_data = {
        'image_url': image_url,
        'metadata': metadata,
        'cached_at': now
    }
    
    # 1. Cache mémoire
    _memory_cache[cache_key] = cache_data
    
    # 2. Cache MongoDB
    try:
        await db.image_cache.update_one(
            {'cache_key': cache_key},
            {
                '$set': {
                    'cache_key': cache_key,
                    'activity_title': activity_title,
                    'city': city,
                    'country': country,
                    'tags': tags,
                    'image_url': image_url,
                    'metadata': metadata,
                    'cached_at': now,
                    'expires_at': now + timedelta(seconds=_cache_ttl_mongo)
                }
            },
            upsert=True
        )
        
        print(f"  💾 Image mise en cache: {activity_title[:40]}...")
        return True
    except Exception as e:
        print(f"  ⚠️ Erreur sauvegarde cache: {e}")
        return False


async def clear_cache(city: Optional[str] = None, country: Optional[str] = None):
    """
    Nettoie le cache (pour tests ou maintenance)
    """
    # Clear mémoire
    if city or country:
        # Clear partiel pas supporté en mémoire
        pass
    else:
        _memory_cache.clear()
        print("  🗑️ Cache mémoire vidé")
    
    # Clear MongoDB
    try:
        query = {}
        if city:
            query['city'] = city
        if country:
            query['country'] = country
        
        result = await db.image_cache.delete_many(query)
        print(f"  🗑️ {result.deleted_count} entrées supprimées du cache MongoDB")
    except Exception as e:
        print(f"  ⚠️ Erreur nettoyage cache: {e}")


async def get_cache_stats() -> Dict:
    """
    Statistiques du cache
    """
    try:
        mongo_count = await db.image_cache.count_documents({})
        memory_count = len(_memory_cache)
        
        # Entrées expirées
        expired_count = await db.image_cache.count_documents({
            'expires_at': {'$lt': datetime.utcnow()}
        })
        
        return {
            'memory_entries': memory_count,
            'mongodb_entries': mongo_count,
            'mongodb_expired': expired_count,
            'memory_ttl_seconds': _cache_ttl_memory,
            'mongodb_ttl_days': _cache_ttl_mongo / (24 * 3600)
        }
    except Exception as e:
        return {'error': str(e)}


# Test standalone
if __name__ == '__main__':
    async def test():
        # Test set
        await set_cached_image(
            "Café de la Poste - ambiance charmante",
            "Marrakech",
            "Morocco",
            ["café", "détente"],
            "https://example.com/image.jpg",
            {"score": 95, "source": "unsplash"}
        )
        
        # Test get
        cached = await get_cached_image(
            "Café de la Poste - ambiance charmante",
            "Marrakech",
            "Morocco",
            ["café", "détente"]
        )
        
        print("\n📊 Résultat:")
        print(cached)
        
        # Stats
        stats = await get_cache_stats()
        print("\n📈 Stats:")
        print(stats)
    
    asyncio.run(test())
