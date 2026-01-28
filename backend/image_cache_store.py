"""
🗄️ IMAGE CACHE STORE - Système de cache 3 tiers pour les images
================================================================

Tier 1: Cache exact (MongoDB) - correspondance exacte par cacheKey
Tier 2: Cache fuzzy (MongoDB) - correspondance par city/category avec scoring
Tier 3: Providers externes (Unsplash/Pexels) puis persistance Cloudinary

Fonctionnalités:
- Réduction drastique des appels API externes
- Stockage permanent dans Cloudinary avec attribution
- Anti-répétition (évite de servir la même image trop souvent)
- Logs détaillés avec source_tier

Auteur: Emergent AI
Date: Décembre 2025
"""

import os
import re
import hashlib
import unicodedata
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, List, Tuple, Any
from motor.motor_asyncio import AsyncIOMotorClient
import cloudinary
import cloudinary.uploader
import cloudinary.api

# Configuration
from config import (
    MONGO_URL,
    CLOUDINARY_CLOUD_NAME,
    CLOUDINARY_API_KEY,
    CLOUDINARY_API_SECRET
)

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURATION
# ============================================================================

# Feature flag pour activer/désactiver le cache Cloudinary
ENABLE_CLOUDINARY_CACHE = os.getenv('ENABLE_CLOUDINARY_CACHE', 'true').lower() == 'true'

# Anti-repeat: éviter de servir la même image dans les N heures
ANTI_REPEAT_HOURS = int(os.getenv('IMAGE_ANTI_REPEAT_HOURS', '24'))

# Seuil minimum pour le fuzzy matching
FUZZY_SCORE_THRESHOLD = int(os.getenv('IMAGE_FUZZY_THRESHOLD', '5'))

# MongoDB connection
_mongo_client = None
_db = None

def get_db():
    """Get MongoDB database connection (lazy init)"""
    global _mongo_client, _db
    if _db is None:
        _mongo_client = AsyncIOMotorClient(MONGO_URL)
        _db = _mongo_client.triptease
    return _db

# ============================================================================
# SOURCE TIER ENUM
# ============================================================================

class SourceTier:
    """Enumération des sources d'images"""
    DB_EXACT = "DB_EXACT"       # Cache exact match
    DB_FUZZY = "DB_FUZZY"       # Cache fuzzy match
    CLOUDINARY = "CLOUDINARY"   # Cloudinary search (fallback Tier 2)
    UNSPLASH = "UNSPLASH"       # Provider externe
    PEXELS = "PEXELS"           # Provider externe
    GOLDEN_SET = "GOLDEN_SET"   # Fallback Golden Set
    FALLBACK = "FALLBACK"       # Fallback générique

# ============================================================================
# CACHE KEY GENERATION
# ============================================================================

def normalize_text(text: str) -> str:
    """
    Normalise un texte pour la génération de clé de cache.
    - Lowercase
    - Supprime les accents
    - Supprime la ponctuation (sauf tirets)
    - Collapse les espaces multiples
    - Trim
    """
    if not text:
        return ""
    
    # Lowercase
    text = text.lower().strip()
    
    # Remove accents (NFD decomposition + remove combining chars)
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    
    # Remove punctuation except hyphens
    text = re.sub(r'[^\w\s-]', '', text)
    
    # Collapse multiple spaces/hyphens
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'-+', '-', text)
    
    return text.strip()


def generate_cache_key(
    city: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None
) -> str:
    """
    Génère une clé de cache déterministe.
    
    Format: sha256(city|place_identifier|category|sorted_keywords)
    """
    # Normaliser tous les champs
    city_norm = normalize_text(city)
    category_norm = normalize_text(category)
    
    # Place identifier: préférer placeId sinon placeName
    place_identifier = ""
    if place_id:
        place_identifier = normalize_text(place_id)
    elif place_name:
        place_identifier = normalize_text(place_name)
    
    # Keywords triés et normalisés
    keywords_norm = []
    if keywords:
        keywords_norm = sorted([normalize_text(k) for k in keywords if k])
    
    # Construire la chaîne de base
    base_string = f"{city_norm}|{place_identifier}|{category_norm}|{','.join(keywords_norm)}"
    
    # Hash SHA256
    cache_key = hashlib.sha256(base_string.encode('utf-8')).hexdigest()
    
    logger.debug(f"CacheKey: {base_string[:60]}... -> {cache_key[:16]}")
    
    return cache_key


def extract_keywords_from_title(title: str) -> List[str]:
    """Extrait les mots-clés significatifs d'un titre d'activité"""
    if not title:
        return []
    
    # Normaliser
    title_norm = normalize_text(title)
    
    # Supprimer les mots communs (stopwords)
    stopwords = {'le', 'la', 'les', 'de', 'du', 'des', 'un', 'une', 'et', 'ou', 'a', 'au', 'aux',
                 'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'for', 'with', 'by'}
    
    words = title_norm.split()
    keywords = [w for w in words if w not in stopwords and len(w) > 2]
    
    return keywords[:5]  # Max 5 keywords


# ============================================================================
# TIER 1: EXACT CACHE LOOKUP
# ============================================================================

async def resolve_from_cache_exact(
    city: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    anti_repeat_hours: int = ANTI_REPEAT_HOURS
) -> Optional[Dict]:
    """
    Tier 1: Recherche exacte par cacheKey.
    
    Returns:
        Dict with image data if found and not in anti-repeat window, None otherwise
    """
    if not ENABLE_CLOUDINARY_CACHE:
        return None
    
    cache_key = generate_cache_key(city, category, place_id, place_name, keywords)
    
    try:
        db = get_db()
        doc = await db.image_cache_v2.find_one({'cacheKey': cache_key})
        
        if doc:
            # Anti-repeat check
            last_used = doc.get('usage', {}).get('lastUsedAt')
            if last_used and anti_repeat_hours > 0:
                # Handle timezone-naive dates from MongoDB
                if last_used.tzinfo is None:
                    last_used = last_used.replace(tzinfo=timezone.utc)
                threshold = datetime.now(timezone.utc) - timedelta(hours=anti_repeat_hours)
                if last_used > threshold:
                    logger.info(f"  ⏳ ANTI-REPEAT: Image used {(datetime.now(timezone.utc) - last_used).seconds // 3600}h ago, skipping")
                    return None
            
            # Update usage stats
            await db.image_cache_v2.update_one(
                {'_id': doc['_id']},
                {
                    '$inc': {'usage.usedCount': 1},
                    '$set': {'usage.lastUsedAt': datetime.now(timezone.utc)}
                }
            )
            
            logger.info(f"  ✅ TIER 1 HIT (DB_EXACT): {doc.get('cloudinary', {}).get('url', '')[:60]}...")
            
            return {
                'url': doc['cloudinary']['url'],
                'source_tier': SourceTier.DB_EXACT,
                'metadata': {
                    'cloudinary_public_id': doc['cloudinary'].get('publicId'),
                    'original_provider': doc['source']['provider'],
                    'photographer': doc['source'].get('photographer'),
                    'source_url': doc['source'].get('sourceUrl'),
                    'llm_confidence': doc.get('quality', {}).get('llmConfidence'),
                    'cached_at': doc.get('usage', {}).get('firstSeenAt'),
                    'used_count': doc.get('usage', {}).get('usedCount', 0) + 1
                }
            }
        
        logger.debug(f"  ❌ TIER 1 MISS: No exact match for cacheKey {cache_key[:16]}")
        return None
        
    except Exception as e:
        logger.error(f"  ❌ TIER 1 ERROR: {e}")
        return None


# ============================================================================
# TIER 2: FUZZY CACHE LOOKUP
# ============================================================================

def compute_fuzzy_score(
    candidate: Dict,
    target_place_id: Optional[str],
    target_place_name: Optional[str],
    target_keywords: List[str],
    anti_repeat_hours: int
) -> int:
    """
    Calcule un score de similarité pour un candidat.
    
    Scoring:
    +5: placeId match
    +3: placeName token overlap (par mot)
    +1: keyword overlap (max +5)
    -2: si utilisé récemment (anti-repeat)
    """
    score = 0
    
    # Place ID match
    if target_place_id and candidate.get('placeId') == target_place_id:
        score += 5
    
    # Place name token overlap
    if target_place_name:
        target_tokens = set(normalize_text(target_place_name).split())
        candidate_tokens = set(normalize_text(candidate.get('placeName', '')).split())
        overlap = len(target_tokens & candidate_tokens)
        score += min(overlap * 3, 9)  # Max +9
    
    # Keyword overlap
    if target_keywords:
        target_kw_set = set([normalize_text(k) for k in target_keywords])
        candidate_kw_set = set([normalize_text(k) for k in candidate.get('keywords', [])])
        kw_overlap = len(target_kw_set & candidate_kw_set)
        score += min(kw_overlap, 5)  # Max +5
    
    # Anti-repeat penalty
    last_used = candidate.get('usage', {}).get('lastUsedAt')
    if last_used and anti_repeat_hours > 0:
        # Handle timezone-naive dates from MongoDB
        if last_used.tzinfo is None:
            last_used = last_used.replace(tzinfo=timezone.utc)
        threshold = datetime.now(timezone.utc) - timedelta(hours=anti_repeat_hours)
        if last_used > threshold:
            score -= 2
    
    return score


async def resolve_from_cache_fuzzy(
    city: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    limit: int = 30,
    anti_repeat_hours: int = ANTI_REPEAT_HOURS,
    score_threshold: int = FUZZY_SCORE_THRESHOLD
) -> Optional[Dict]:
    """
    Tier 2: Recherche fuzzy par city/category avec scoring.
    
    Returns:
        Dict with best matching image if score >= threshold, None otherwise
    """
    if not ENABLE_CLOUDINARY_CACHE:
        return None
    
    try:
        db = get_db()
        
        # Query candidates by city and category
        city_norm = normalize_text(city)
        category_norm = normalize_text(category)
        
        cursor = db.image_cache_v2.find({
            'city': {'$regex': f'^{re.escape(city_norm)}', '$options': 'i'},
            'category': {'$regex': f'^{re.escape(category_norm)}', '$options': 'i'}
        }).limit(limit)
        
        candidates = await cursor.to_list(length=limit)
        
        if not candidates:
            logger.debug(f"  ❌ TIER 2 MISS: No candidates for {city}/{category}")
            return None
        
        # Score each candidate
        scored_candidates = []
        for candidate in candidates:
            score = compute_fuzzy_score(
                candidate,
                place_id,
                place_name,
                keywords or [],
                anti_repeat_hours
            )
            scored_candidates.append((score, candidate))
        
        # Sort by score descending
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        
        best_score, best_candidate = scored_candidates[0]
        
        if best_score >= score_threshold:
            # Update usage stats
            await db.image_cache_v2.update_one(
                {'_id': best_candidate['_id']},
                {
                    '$inc': {'usage.usedCount': 1},
                    '$set': {'usage.lastUsedAt': datetime.now(timezone.utc)}
                }
            )
            
            logger.info(f"  ✅ TIER 2 HIT (DB_FUZZY): score={best_score}, {best_candidate.get('cloudinary', {}).get('url', '')[:50]}...")
            
            return {
                'url': best_candidate['cloudinary']['url'],
                'source_tier': SourceTier.DB_FUZZY,
                'fuzzy_score': best_score,
                'metadata': {
                    'cloudinary_public_id': best_candidate['cloudinary'].get('publicId'),
                    'original_provider': best_candidate['source']['provider'],
                    'photographer': best_candidate['source'].get('photographer'),
                    'source_url': best_candidate['source'].get('sourceUrl'),
                    'llm_confidence': best_candidate.get('quality', {}).get('llmConfidence'),
                    'cached_at': best_candidate.get('usage', {}).get('firstSeenAt'),
                    'used_count': best_candidate.get('usage', {}).get('usedCount', 0) + 1,
                    'matched_place': best_candidate.get('placeName')
                }
            }
        
        logger.debug(f"  ❌ TIER 2 MISS: Best score {best_score} < threshold {score_threshold}")
        return None
        
    except Exception as e:
        logger.error(f"  ❌ TIER 2 ERROR: {e}")
        return None


# ============================================================================
# TIER 3: PERSIST TO CLOUDINARY + MONGO
# ============================================================================

def configure_cloudinary():
    """Configure Cloudinary with environment variables"""
    if CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET
        )
        return True
    return False


async def persist_chosen_image_to_cloudinary_and_cache(
    image_url: str,
    city: str,
    country: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    source_provider: str = "unknown",
    photo_id: Optional[str] = None,
    photographer: Optional[str] = None,
    source_url: Optional[str] = None,
    llm_confidence: Optional[int] = None,
    llm_justification: Optional[str] = None,
    validation_score: Optional[int] = None
) -> Optional[Dict]:
    """
    Persiste une image choisie vers Cloudinary et MongoDB.
    
    1. Upload vers Cloudinary avec métadonnées
    2. Stocke dans MongoDB avec index pour recherche future
    
    Returns:
        Dict with cloudinary URL and metadata, or None on failure
    """
    if not ENABLE_CLOUDINARY_CACHE:
        logger.info("  ⏭️ Cloudinary cache disabled, skipping persist")
        return None
    
    if not configure_cloudinary():
        logger.warning("  ⚠️ Cloudinary not configured, skipping persist")
        return None
    
    cache_key = generate_cache_key(city, category, place_id, place_name, keywords)
    city_norm = normalize_text(city)
    category_norm = normalize_text(category)
    
    try:
        # 1. Upload to Cloudinary
        folder = f"ttt-cache/{city_norm}/{category_norm}"
        public_id = f"{folder}/{cache_key[:16]}"
        
        # Tags for Cloudinary search
        tags = [
            f"city:{city_norm}",
            f"category:{category_norm}",
            f"provider:{source_provider}"
        ]
        if keywords:
            tags.extend([f"kw:{normalize_text(k)}" for k in keywords[:3]])
        
        # Context for attribution
        context = {
            'photographer': photographer or 'Unknown',
            'source_provider': source_provider,
            'source_url': source_url or image_url,
            'cached_at': datetime.now(timezone.utc).isoformat()
        }
        
        logger.info(f"  ☁️ Uploading to Cloudinary: {public_id}")
        
        result = cloudinary.uploader.upload(
            image_url,
            public_id=public_id,
            overwrite=True,
            invalidate=True,
            folder=folder,
            tags=tags,
            context=context,
            transformation=[
                {'width': 1200, 'height': 800, 'crop': 'fill', 'gravity': 'auto'},
                {'quality': 'auto:good', 'fetch_format': 'auto'}
            ]
        )
        
        cloudinary_url = result.get('secure_url')
        cloudinary_public_id = result.get('public_id')
        
        logger.info(f"  ✅ Cloudinary upload success: {cloudinary_url[:60]}...")
        
        # 2. Store in MongoDB
        db = get_db()
        now = datetime.now(timezone.utc)
        
        doc = {
            'cacheKey': cache_key,
            'city': city_norm,
            'country': normalize_text(country) if country else None,
            'category': category_norm,
            'placeId': place_id,
            'placeName': place_name,
            'keywords': keywords or [],
            'cloudinary': {
                'publicId': cloudinary_public_id,
                'url': cloudinary_url,
                'width': result.get('width'),
                'height': result.get('height'),
                'format': result.get('format')
            },
            'source': {
                'provider': source_provider,
                'photoId': photo_id,
                'sourceUrl': source_url or image_url,
                'photographer': photographer,
                'license': 'standard'  # Unsplash/Pexels license
            },
            'quality': {
                'llmConfidence': llm_confidence,
                'llmJustification': llm_justification,
                'validationScore': validation_score
            },
            'usage': {
                'usedCount': 1,
                'lastUsedAt': now,
                'firstSeenAt': now
            }
        }
        
        await db.image_cache_v2.update_one(
            {'cacheKey': cache_key},
            {'$set': doc},
            upsert=True
        )
        
        logger.info(f"  💾 Cached in MongoDB: cacheKey={cache_key[:16]}...")
        
        return {
            'cloudinary_url': cloudinary_url,
            'cloudinary_public_id': cloudinary_public_id,
            'cache_key': cache_key
        }
        
    except Exception as e:
        logger.error(f"  ❌ PERSIST ERROR: {e}")
        return None


# ============================================================================
# UNIFIED RESOLUTION FUNCTION
# ============================================================================

async def resolve_image_from_cache(
    city: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None,
    try_fuzzy: bool = True
) -> Optional[Dict]:
    """
    Fonction unifiée de résolution d'image depuis le cache.
    
    Essaie Tier 1 (exact) puis Tier 2 (fuzzy) si activé.
    
    Returns:
        Dict with 'url', 'source_tier', 'metadata' or None
    """
    # Tier 1: Exact match
    result = await resolve_from_cache_exact(
        city=city,
        category=category,
        place_id=place_id,
        place_name=place_name,
        keywords=keywords
    )
    
    if result:
        return result
    
    # Tier 2: Fuzzy match
    if try_fuzzy:
        result = await resolve_from_cache_fuzzy(
            city=city,
            category=category,
            place_id=place_id,
            place_name=place_name,
            keywords=keywords
        )
        
        if result:
            return result
    
    return None


# ============================================================================
# INDEX CREATION (Migration)
# ============================================================================

async def ensure_indexes():
    """
    Crée les index MongoDB pour la collection image_cache_v2.
    À appeler au démarrage de l'application.
    """
    try:
        db = get_db()
        collection = db.image_cache_v2
        
        # Unique index on cacheKey
        await collection.create_index('cacheKey', unique=True, background=True)
        
        # Compound index for fuzzy search
        await collection.create_index(
            [('city', 1), ('category', 1)],
            background=True
        )
        
        # Index for place lookup
        await collection.create_index('placeId', background=True, sparse=True)
        
        # Text index for place name and keywords
        await collection.create_index(
            [('placeName', 'text'), ('keywords', 'text')],
            background=True
        )
        
        # Index for anti-repeat queries
        await collection.create_index(
            'usage.lastUsedAt',
            background=True
        )
        
        logger.info("✅ MongoDB indexes created for image_cache_v2")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create indexes: {e}")
        return False


# ============================================================================
# CACHE STATS
# ============================================================================

async def get_cache_stats() -> Dict:
    """Retourne les statistiques du cache"""
    try:
        db = get_db()
        
        total_count = await db.image_cache_v2.count_documents({})
        
        # By provider
        pipeline = [
            {'$group': {'_id': '$source.provider', 'count': {'$sum': 1}}}
        ]
        by_provider = {doc['_id']: doc['count'] async for doc in db.image_cache_v2.aggregate(pipeline)}
        
        # By category
        pipeline = [
            {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 10}
        ]
        by_category = {doc['_id']: doc['count'] async for doc in db.image_cache_v2.aggregate(pipeline)}
        
        # Total usage
        pipeline = [
            {'$group': {'_id': None, 'total_uses': {'$sum': '$usage.usedCount'}}}
        ]
        usage_doc = await db.image_cache_v2.aggregate(pipeline).to_list(1)
        total_uses = usage_doc[0]['total_uses'] if usage_doc else 0
        
        return {
            'total_cached_images': total_count,
            'total_cache_uses': total_uses,
            'by_provider': by_provider,
            'by_category': by_category,
            'cloudinary_cache_enabled': ENABLE_CLOUDINARY_CACHE,
            'anti_repeat_hours': ANTI_REPEAT_HOURS,
            'fuzzy_threshold': FUZZY_SCORE_THRESHOLD
        }
        
    except Exception as e:
        return {'error': str(e)}


# ============================================================================
# TESTS
# ============================================================================

def test_normalize_text():
    """Unit tests for normalize_text"""
    assert normalize_text("  Café de la Poste  ") == "cafe de la poste"
    assert normalize_text("Marché aux Puces!") == "marche aux puces"
    assert normalize_text("Tour Eiffel - Paris") == "tour eiffel - paris"
    assert normalize_text("Château d'été") == "chateau dete"
    assert normalize_text("") == ""
    assert normalize_text("   ") == ""
    print("✅ normalize_text tests passed")


def test_cache_key_generation():
    """Unit tests for cache key generation"""
    # Same inputs should give same key
    key1 = generate_cache_key("Paris", "monument", place_name="Tour Eiffel")
    key2 = generate_cache_key("paris", "Monument", place_name="tour eiffel")
    assert key1 == key2, "Keys should match for normalized inputs"
    
    # Different inputs should give different keys
    key3 = generate_cache_key("Paris", "restaurant", place_name="Tour Eiffel")
    assert key1 != key3, "Keys should differ for different categories"
    
    # Keywords order shouldn't matter
    key4 = generate_cache_key("Paris", "monument", keywords=["culture", "historic"])
    key5 = generate_cache_key("Paris", "monument", keywords=["historic", "culture"])
    assert key4 == key5, "Keys should match regardless of keyword order"
    
    print("✅ cache_key_generation tests passed")


def test_fuzzy_scoring():
    """Unit tests for fuzzy scoring"""
    candidate = {
        'placeId': 'place123',
        'placeName': 'Tour Eiffel Paris',
        'keywords': ['monument', 'culture', 'historic'],
        'usage': {'lastUsedAt': None}
    }
    
    # Perfect match
    score1 = compute_fuzzy_score(
        candidate,
        target_place_id='place123',
        target_place_name='Tour Eiffel',
        target_keywords=['monument', 'culture'],
        anti_repeat_hours=0
    )
    assert score1 >= 10, f"Expected high score, got {score1}"
    
    # Partial match
    score2 = compute_fuzzy_score(
        candidate,
        target_place_id=None,
        target_place_name='Musée du Louvre',
        target_keywords=['art'],
        anti_repeat_hours=0
    )
    assert score2 < score1, "Partial match should score lower"
    
    # Anti-repeat penalty
    candidate_recent = {
        **candidate,
        'usage': {'lastUsedAt': datetime.now(timezone.utc) - timedelta(hours=1)}
    }
    score3 = compute_fuzzy_score(
        candidate_recent,
        target_place_id='place123',
        target_place_name='Tour Eiffel',
        target_keywords=['monument'],
        anti_repeat_hours=24
    )
    assert score3 < score1, "Recent usage should reduce score"
    
    print("✅ fuzzy_scoring tests passed")


if __name__ == '__main__':
    # Run unit tests
    test_normalize_text()
    test_cache_key_generation()
    test_fuzzy_scoring()
    print("\n🎉 All unit tests passed!")
