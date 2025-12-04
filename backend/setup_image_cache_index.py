"""
Création des index MongoDB pour le cache d'images
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')


async def setup_indexes():
    print("🔧 Configuration des index pour le cache d'images...")
    
    client = AsyncIOMotorClient(MONGO_URL)
    db = client.triptease
    
    try:
        # Index sur cache_key (recherche rapide)
        await db.image_cache.create_index('cache_key', unique=True)
        print("  ✅ Index 'cache_key' créé")
        
        # Index sur expires_at (nettoyage automatique)
        await db.image_cache.create_index('expires_at', expireAfterSeconds=0)
        print("  ✅ Index TTL 'expires_at' créé (auto-cleanup)")
        
        # Index sur city + country (pour statistiques)
        await db.image_cache.create_index([('city', 1), ('country', 1)])
        print("  ✅ Index 'city + country' créé")
        
        # Statistiques
        count = await db.image_cache.count_documents({})
        print(f"\n📊 Cache actuel: {count} entrées")
        
        print("\n✅ Configuration terminée!")
    
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    finally:
        client.close()


if __name__ == '__main__':
    asyncio.run(setup_indexes())
