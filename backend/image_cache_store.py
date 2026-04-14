"""
🗄️ IMAGE CACHE STORE V2 - Système de cache 3 tiers pour les images
===================================================================

Tier 1: Cache exact (MongoDB) - correspondance exacte par cacheKey
Tier 2: Cache fuzzy (MongoDB) - correspondance par city/category avec scoring
Tier 3: Providers externes (Unsplash/Pexels) puis persistance Cloudinary

IMPORTANT: 
- Aucun appel Cloudinary API dans Tier 1/2 (lecture MongoDB uniquement)
- Cloudinary utilisé UNIQUEMENT pour persistance (Tier 3)
- Anti-repeat = soft penalty (pas hard reject)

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

# Anti-repeat: pénalité de score (soft, pas hard reject)
ANTI_REPEAT_HOURS = int(os.getenv('IMAGE_ANTI_REPEAT_HOURS', '24'))
ANTI_REPEAT_PENALTY = int(os.getenv('IMAGE_ANTI_REPEAT_PENALTY', '5'))  # Points de pénalité

# Seuil minimum pour le fuzzy matching
FUZZY_SCORE_THRESHOLD = int(os.getenv('IMAGE_FUZZY_THRESHOLD', '5'))

# Cloudinary limits
CLOUDINARY_MAX_WIDTH = int(os.getenv('CLOUDINARY_MAX_WIDTH', '1200'))
CLOUDINARY_MAX_HEIGHT = int(os.getenv('CLOUDINARY_MAX_HEIGHT', '800'))

# Tokens rares qui augmentent la confiance du fuzzy matching
RARE_TOKENS = {
    'sagrada', 'colosseum', 'coliseum', 'eiffel', 'louvre', 'vatican',
    'pyramids', 'sphinx', 'acropolis', 'parthenon', 'machu', 'picchu',
    'taj', 'mahal', 'angkor', 'petra', 'kremlin', 'buckingham',
    'guggenheim', 'prado', 'uffizi', 'sistine', 'michelangelo'
}

# MongoDB connection
_mongo_client = None
_db = None

# Upload counter for observability
_upload_count_today = 0
_upload_bytes_today = 0
_last_reset_date = None

def get_db():
    """Get MongoDB database connection (lazy init) - uses triptease DB for image cache"""
    global _mongo_client, _db
    if _db is None:
        _mongo_client = AsyncIOMotorClient(MONGO_URL)
        _db = _mongo_client[os.getenv('DB_NAME', 'triptease')]
    return _db


def reset_daily_counters():
    """Reset upload counters daily"""
    global _upload_count_today, _upload_bytes_today, _last_reset_date
    today = datetime.now(timezone.utc).date()
    if _last_reset_date != today:
        _upload_count_today = 0
        _upload_bytes_today = 0
        _last_reset_date = today


# ============================================================================
# SOURCE TIER ENUM
# ============================================================================

class SourceTier:
    """Enumération des sources d'images"""
    DB_EXACT = "DB_EXACT"       # Cache exact match (MongoDB only, NO Cloudinary API)
    DB_FUZZY = "DB_FUZZY"       # Cache fuzzy match (MongoDB only, NO Cloudinary API)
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


def has_rare_token(text: str) -> bool:
    """Vérifie si le texte contient un token rare (landmark connu)"""
    text_norm = normalize_text(text)
    return any(token in text_norm for token in RARE_TOKENS)


# ============================================================================
# TIER 1: EXACT CACHE LOOKUP (MongoDB ONLY - NO Cloudinary API)
# ============================================================================

async def resolve_from_cache_exact(
    city: str,
    category: str,
    place_id: Optional[str] = None,
    place_name: Optional[str] = None,
    keywords: Optional[List[str]] = None
) -> Optional[Dict]:
    """
    Tier 1: Recherche exacte par cacheKey.
    
    IMPORTANT: Lecture MongoDB uniquement, AUCUN appel Cloudinary API.
    Anti-repeat: soft penalty dans le scoring, pas de hard reject.
    
    Returns:
        Dict with image data if found, None otherwise
    """
    if not ENABLE_CLOUDINARY_CACHE:
        return None
    
    cache_key = generate_cache_key(city, category, place_id, place_name, keywords)
    
    try:
        db = get_db()
        doc = await db.image_cache_v2.find_one({'cacheKey': cache_key})
        
        if doc and doc.get('cloudinary', {}).get('url'):
            # Update usage stats (pas de hard reject pour anti-repeat)
            await db.image_cache_v2.update_one(
                {'_id': doc['_id']},
                {
                    '$inc': {'usage.usedCount': 1},
                    '$set': {'usage.lastUsedAt': datetime.now(timezone.utc)}
                }
            )
            
            logger.info(f"  ✅ TIER 1 HIT (DB_EXACT): {doc['cloudinary']['url'][:60]}...")
            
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
# TIER 2: FUZZY CACHE LOOKUP (MongoDB ONLY - NO Cloudinary API)
# ============================================================================

def compute_fuzzy_score(
    candidate: Dict,
    target_place_id: Optional[str],
    target_place_name: Optional[str],
    target_keywords: List[str],
    anti_repeat_hours: int
) -> Tuple[int, str]:
    """
    Calcule un score de similarité pour un candidat.
    
    Scoring:
    +10: placeId exact match (très fiable)
    +6:  rare token match (sagrada, colosseum, etc.)
    +3:  placeName token overlap (par mot commun)
    +1:  keyword overlap (max +5)
    -PENALTY: si utilisé récemment (anti-repeat SOFT)
    
    Garde-fou: Sans placeId, exige au moins 2 overlaps OU un rare token
    
    Returns:
        (score, reason)
    """
    score = 0
    reasons = []
    
    candidate_place_name = candidate.get('placeName', '')
    
    # Place ID match (très fiable)
    if target_place_id and candidate.get('placeId') == target_place_id:
        score += 10
        reasons.append("placeId_match")
    
    # Rare token match (landmarks connus)
    target_has_rare = has_rare_token(target_place_name or '')
    candidate_has_rare = has_rare_token(candidate_place_name)
    
    if target_has_rare and candidate_has_rare:
        # Vérifier si c'est le MÊME rare token
        target_norm = normalize_text(target_place_name or '')
        candidate_norm = normalize_text(candidate_place_name)
        for token in RARE_TOKENS:
            if token in target_norm and token in candidate_norm:
                score += 6
                reasons.append(f"rare_token:{token}")
                break
    
    # Place name token overlap
    overlap_count = 0
    if target_place_name:
        target_tokens = set(normalize_text(target_place_name).split())
        candidate_tokens = set(normalize_text(candidate_place_name).split())
        # Exclure les tokens génériques
        generic_tokens = {'the', 'of', 'de', 'la', 'el', 'cathedral', 'church', 'museum', 'park', 'old', 'town', 'square'}
        meaningful_overlap = (target_tokens & candidate_tokens) - generic_tokens
        overlap_count = len(meaningful_overlap)
        score += min(overlap_count * 3, 9)  # Max +9
        if meaningful_overlap:
            reasons.append(f"name_overlap:{','.join(list(meaningful_overlap)[:3])}")
    
    # Keyword overlap
    kw_overlap_count = 0
    if target_keywords:
        target_kw_set = set([normalize_text(k) for k in target_keywords])
        candidate_kw_set = set([normalize_text(k) for k in candidate.get('keywords', [])])
        kw_overlap = target_kw_set & candidate_kw_set
        kw_overlap_count = len(kw_overlap)
        score += min(kw_overlap_count, 5)  # Max +5
        if kw_overlap:
            reasons.append(f"kw_overlap:{','.join(list(kw_overlap)[:2])}")
    
    # Anti-repeat SOFT penalty (pas hard reject)
    last_used = candidate.get('usage', {}).get('lastUsedAt')
    if last_used and anti_repeat_hours > 0:
        # Handle timezone-naive dates from MongoDB
        if last_used.tzinfo is None:
            last_used = last_used.replace(tzinfo=timezone.utc)
        threshold = datetime.now(timezone.utc) - timedelta(hours=anti_repeat_hours)
        if last_used > threshold:
            score -= ANTI_REPEAT_PENALTY
            reasons.append("anti_repeat_penalty")
    
    # GARDE-FOU: Sans placeId, exiger un minimum de confiance
    if not target_place_id:
        has_rare_match = any('rare_token' in r for r in reasons)
        total_overlaps = overlap_count + kw_overlap_count
        
        if not has_rare_match and total_overlaps < 2:
            # Pas assez de confiance pour un fuzzy match
            return (0, "insufficient_overlap")
    
    return (score, '+'.join(reasons) if reasons else 'base_match')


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
    
    IMPORTANT: Lecture MongoDB uniquement, AUCUN appel Cloudinary API.
    Retourne le meilleur candidat si score >= threshold.
    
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
            if not candidate.get('cloudinary', {}).get('url'):
                continue  # Skip candidates without valid Cloudinary URL
                
            score, reason = compute_fuzzy_score(
                candidate,
                place_id,
                place_name,
                keywords or [],
                anti_repeat_hours
            )
            if score > 0:  # Only consider positive scores
                scored_candidates.append((score, reason, candidate))
        
        if not scored_candidates:
            logger.debug(f"  ❌ TIER 2 MISS: No valid candidates after scoring")
            return None
        
        # Sort by score descending
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        
        best_score, best_reason, best_candidate = scored_candidates[0]
        
        if best_score >= score_threshold:
            # Update usage stats
            await db.image_cache_v2.update_one(
                {'_id': best_candidate['_id']},
                {
                    '$inc': {'usage.usedCount': 1},
                    '$set': {'usage.lastUsedAt': datetime.now(timezone.utc)}
                }
            )
            
            logger.info(f"  ✅ TIER 2 HIT (DB_FUZZY): score={best_score} ({best_reason})")
            logger.info(f"     URL: {best_candidate['cloudinary']['url'][:50]}...")
            
            return {
                'url': best_candidate['cloudinary']['url'],
                'source_tier': SourceTier.DB_FUZZY,
                'fuzzy_score': best_score,
                'fuzzy_reason': best_reason,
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
    
    1. Vérifie si déjà présent (dedup par provider+photoId)
    2. Upload vers Cloudinary avec métadonnées
    3. Stocke dans MongoDB avec index pour recherche future
    
    Returns:
        Dict with cloudinary URL and metadata, or None on failure
    """
    global _upload_count_today, _upload_bytes_today
    
    if not ENABLE_CLOUDINARY_CACHE:
        logger.info("  ⏭️ Cloudinary cache disabled, skipping persist")
        return None
    
    if not configure_cloudinary():
        logger.warning("  ⚠️ Cloudinary not configured, skipping persist")
        return None
    
    reset_daily_counters()
    
    cache_key = generate_cache_key(city, category, place_id, place_name, keywords)
    city_norm = normalize_text(city)
    category_norm = normalize_text(category)
    
    try:
        db = get_db()
        
        # ============================================================
        # DEDUP CHECK: Vérifier si déjà présent par provider+photoId
        # ============================================================
        if source_provider and photo_id:
            existing = await db.image_cache_v2.find_one({
                'source.provider': source_provider,
                'source.photoId': photo_id
            })
            if existing:
                logger.info(f"  ⏭️ DEDUP: Image déjà en cache (provider={source_provider}, photoId={photo_id})")
                # Mettre à jour les alias (cacheKey différent mais même image)
                if existing['cacheKey'] != cache_key:
                    await db.image_cache_v2.update_one(
                        {'_id': existing['_id']},
                        {'$addToSet': {'aliasKeys': cache_key}}
                    )
                return {
                    'cloudinary_url': existing['cloudinary']['url'],
                    'cloudinary_public_id': existing['cloudinary']['publicId'],
                    'cache_key': existing['cacheKey'],
                    'was_duplicate': True
                }
        
        # ============================================================
        # CLOUDINARY UPLOAD
        # ============================================================
        folder = f"ttt-cache/{city_norm}/{category_norm}"
        public_id = f"{folder}/{cache_key[:16]}"
        
        # Tags for potential future search
        tags = [
            f"city:{city_norm}",
            f"category:{category_norm}",
            f"provider:{source_provider}"
        ]
        if keywords:
            tags.extend([f"kw:{normalize_text(k)}" for k in keywords[:3]])
        
        # Context for attribution (stored in Cloudinary metadata)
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
                {'width': CLOUDINARY_MAX_WIDTH, 'height': CLOUDINARY_MAX_HEIGHT, 'crop': 'fill', 'gravity': 'auto'},
                {'quality': 'auto:good', 'fetch_format': 'auto'}
            ]
        )
        
        cloudinary_url = result.get('secure_url')
        cloudinary_public_id = result.get('public_id')
        upload_bytes = result.get('bytes', 0)
        
        # Update counters for observability
        _upload_count_today += 1
        _upload_bytes_today += upload_bytes
        
        logger.info(f"  ✅ Cloudinary upload: {cloudinary_url[:60]}... ({upload_bytes} bytes)")
        logger.info(f"  📊 Daily uploads: {_upload_count_today}, bytes: {_upload_bytes_today}")
        
        # ============================================================
        # MONGODB STORE
        # ============================================================
        now = datetime.now(timezone.utc)
        
        doc = {
            'cacheKey': cache_key,
            'aliasKeys': [],  # Pour les variantes de cacheKey pointant vers la même image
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
                'format': result.get('format'),
                'bytes': upload_bytes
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
            'cache_key': cache_key,
            'bytes': upload_bytes,
            'was_duplicate': False
        }
        
    except Exception as e:
        logger.error(f"  ❌ PERSIST ERROR: {e}")
        # Ne pas bloquer le flux principal si Cloudinary échoue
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
    AUCUN appel Cloudinary API - lecture MongoDB uniquement.
    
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
        
        # DEDUP INDEX: provider + photoId (évite les doublons Cloudinary)
        # Note: partialFilterExpression remplace sparse pour les index uniques conditionnels
        await collection.create_index(
            [('source.provider', 1), ('source.photoId', 1)],
            background=True,
            unique=True,
            partialFilterExpression={
                'source.photoId': {'$exists': True, '$type': 'string'}
            }
        )
        
        # Index for anti-repeat queries
        await collection.create_index(
            'usage.lastUsedAt',
            background=True
        )
        
        # Index for alias keys lookup
        await collection.create_index('aliasKeys', background=True, sparse=True)
        
        logger.info("✅ MongoDB indexes created for image_cache_v2")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create indexes: {e}")
        return False


# ============================================================================
# CACHE STATS & OBSERVABILITY
# ============================================================================

async def get_cache_stats() -> Dict:
    """Retourne les statistiques du cache avec métriques détaillées"""
    try:
        db = get_db()
        
        total_count = await db.image_cache_v2.count_documents({})
        
        # By provider
        pipeline = [
            {'$group': {'_id': '$source.provider', 'count': {'$sum': 1}}}
        ]
        by_provider = {doc['_id']: doc['count'] async for doc in db.image_cache_v2.aggregate(pipeline)}
        
        # By category (top 10)
        pipeline = [
            {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 10}
        ]
        by_category = {doc['_id']: doc['count'] async for doc in db.image_cache_v2.aggregate(pipeline)}
        
        # By city (top 10)
        pipeline = [
            {'$group': {'_id': '$city', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 10}
        ]
        by_city = {doc['_id']: doc['count'] async for doc in db.image_cache_v2.aggregate(pipeline)}
        
        # Total usage
        pipeline = [
            {'$group': {'_id': None, 'total_uses': {'$sum': '$usage.usedCount'}}}
        ]
        usage_doc = await db.image_cache_v2.aggregate(pipeline).to_list(1)
        total_uses = usage_doc[0]['total_uses'] if usage_doc else 0
        
        # Total Cloudinary bytes
        pipeline = [
            {'$group': {'_id': None, 'total_bytes': {'$sum': '$cloudinary.bytes'}}}
        ]
        bytes_doc = await db.image_cache_v2.aggregate(pipeline).to_list(1)
        total_bytes = bytes_doc[0]['total_bytes'] if bytes_doc else 0
        
        # Estimated savings (each cache hit = 1 provider call avoided)
        provider_calls_avoided = max(0, total_uses - total_count)
        
        return {
            'total_cached_images': total_count,
            'total_cache_uses': total_uses,
            'provider_calls_avoided': provider_calls_avoided,
            'cloudinary_storage_bytes': total_bytes,
            'cloudinary_storage_mb': round(total_bytes / (1024 * 1024), 2),
            'by_provider': by_provider,
            'by_category': by_category,
            'by_city': by_city,
            'config': {
                'enabled': ENABLE_CLOUDINARY_CACHE,
                'anti_repeat_hours': ANTI_REPEAT_HOURS,
                'anti_repeat_penalty': ANTI_REPEAT_PENALTY,
                'fuzzy_threshold': FUZZY_SCORE_THRESHOLD,
                'max_width': CLOUDINARY_MAX_WIDTH,
                'max_height': CLOUDINARY_MAX_HEIGHT
            },
            'today': {
                'uploads': _upload_count_today,
                'bytes': _upload_bytes_today
            }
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
    """Unit tests for fuzzy scoring with guard rails"""
    # Test with rare token (should match)
    candidate_sagrada = {
        'placeId': None,
        'placeName': 'La Sagrada Familia Barcelona',
        'keywords': ['monument', 'architecture'],
        'usage': {'lastUsedAt': None}
    }
    
    score1, reason1 = compute_fuzzy_score(
        candidate_sagrada,
        target_place_id=None,
        target_place_name='Sagrada Familia Church',
        target_keywords=['monument'],
        anti_repeat_hours=0
    )
    assert score1 >= 6, f"Rare token should give high score, got {score1}"
    assert 'rare_token:sagrada' in reason1, f"Should match rare token, got {reason1}"
    
    # Test false positive prevention (generic tokens only)
    candidate_notre_dame = {
        'placeId': None,
        'placeName': 'Notre Dame Cathedral Paris',
        'keywords': ['church', 'historic'],
        'usage': {'lastUsedAt': None}
    }
    
    score2, reason2 = compute_fuzzy_score(
        candidate_notre_dame,
        target_place_id=None,
        target_place_name='Sagrada Familia',  # Different landmark
        target_keywords=['church'],
        anti_repeat_hours=0
    )
    # Should NOT match because no common rare token or significant overlap
    assert score2 < 5, f"Should not match different landmarks, got {score2} ({reason2})"
    
    # Test with placeId (should bypass guard rails)
    candidate_with_id = {
        'placeId': 'place123',
        'placeName': 'Some Generic Place',
        'keywords': [],
        'usage': {'lastUsedAt': None}
    }
    
    score3, reason3 = compute_fuzzy_score(
        candidate_with_id,
        target_place_id='place123',
        target_place_name='Different Name',
        target_keywords=[],
        anti_repeat_hours=0
    )
    assert score3 >= 10, f"PlaceId match should give high score, got {score3}"
    
    print("✅ fuzzy_scoring tests passed (with guard rails)")


def test_rare_tokens():
    """Test rare token detection"""
    assert has_rare_token("Sagrada Familia") == True
    assert has_rare_token("Colosseum Rome") == True
    assert has_rare_token("Generic Park") == False
    assert has_rare_token("Old Town Square") == False
    print("✅ rare_token tests passed")


if __name__ == '__main__':
    # Run unit tests
    test_normalize_text()
    test_cache_key_generation()
    test_fuzzy_scoring()
    test_rare_tokens()
    print("\n🎉 All unit tests passed!")
