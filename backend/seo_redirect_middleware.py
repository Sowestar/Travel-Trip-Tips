"""
🔒 SEO MIDDLEWARE V2 - Redirections 301/410 pour migration blog
================================================================

ASGI middleware qui intercepte les anciennes URLs du blog et :
- Redirige vers le nouveau blog Next.js (301)
- Retourne 410 Gone pour les contenus supprimés
- Jamais de redirection vers la homepage

Pattern:
  /blog/{uuid}     -> 301 -> https://blog.traveltripntips.com/blog/{slug}
  /blog/{old-slug} -> 301 -> https://blog.traveltripntips.com/blog/{new-slug}
  /blog/{gone}     -> 410 Gone

Architecture:
  - Site principal: traveltripntips.com (ce middleware)
  - Nouveau blog: blog.traveltripntips.com (Next.js)
"""

import re
import os
import logging
from typing import Optional, Tuple
from starlette.types import ASGIApp, Receive, Scope, Send
from pymongo import MongoClient

# Import du mapping centralisé
from seo_redirect_mapping import (
    get_redirect_for_legacy_url,
    RedirectAction,
    NEW_BLOG_BASE_URL
)

logger = logging.getLogger(__name__)

# UUID pattern (ancien système)
UUID_PATTERN = re.compile(
    r'^/blog/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(_([a-z]{2}))?$',
    re.IGNORECASE
)

# MongoDB ObjectId (24 chars hex)
HEX_ID_PATTERN = re.compile(
    r'^/blog/([0-9a-f]{24})(_([a-z]{2}))?$',
    re.IGNORECASE
)

# Slug pattern (nouveau format)
SLUG_PATTERN = re.compile(r'^/blog/([a-z0-9-]+)/?$', re.IGNORECASE)


class SEORedirectMiddleware:
    """
    ASGI Middleware pour redirections SEO 301/410.
    
    Gère:
    - UUID -> Slug (301)
    - Old slug -> New slug (301)
    - Contenus supprimés (410 Gone)
    
    Ne redirige JAMAIS vers la homepage.
    """
    
    def __init__(self, app: ASGIApp):
        self.app = app
        self._db = None
        self._db_initialized = False
        self._slug_cache = {}  # Cache UUID -> slug
        
    def _get_db(self):
        """Lazy load database connection"""
        if not self._db_initialized:
            try:
                MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
                # Blog posts live in the 'triptease' database
                client = MongoClient(
                    MONGO_URL,
                    serverSelectionTimeoutMS=2000,
                    connectTimeoutMS=2000,
                    socketTimeoutMS=2000
                )
                self._db = client['triptease']
                self._db_initialized = True
            except Exception as e:
                logger.error(f"SEO Middleware: MongoDB connection failed: {e}")
                return None
        return self._db
    
    def _generate_slug(self, title: str, fallback_id: str) -> str:
        """Generate SEO-friendly slug from title"""
        if not title:
            return fallback_id
        
        slug = title.lower()
        
        # Remove accents
        accent_map = {
            'à': 'a', 'â': 'a', 'ä': 'a', 'á': 'a', 'ã': 'a',
            'è': 'e', 'ê': 'e', 'ë': 'e', 'é': 'e',
            'ì': 'i', 'î': 'i', 'ï': 'i', 'í': 'i',
            'ò': 'o', 'ô': 'o', 'ö': 'o', 'ó': 'o', 'õ': 'o',
            'ù': 'u', 'û': 'u', 'ü': 'u', 'ú': 'u',
            'ç': 'c', 'ñ': 'n', 'ß': 'ss'
        }
        for accent, replacement in accent_map.items():
            slug = slug.replace(accent, replacement)
        
        # Replace non-alphanumeric with hyphens
        slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')
        
        # Limit length
        if len(slug) > 60:
            slug = slug[:60].rsplit('-', 1)[0]
        
        return slug or fallback_id
    
    def _lookup_slug_by_uuid(self, article_uuid: str) -> Optional[str]:
        """
        Look up the slug for a given UUID from the database.
        Uses cache to avoid repeated DB queries.
        """
        # Check cache first
        if article_uuid in self._slug_cache:
            return self._slug_cache[article_uuid]
        
        db = self._get_db()
        if db is None:
            return None
        
        try:
            # Try blog_posts collection
            article = db.blog_posts.find_one(
                {'id': article_uuid, 'status': 'published'},
                {'_id': 0, 'slug': 1, 'title': 1}
            )
            
            if not article:
                # Try articles collection (backup)
                article = db.articles.find_one(
                    {'id': article_uuid},
                    {'_id': 0, 'slug': 1, 'title': 1}
                )
            
            if not article:
                return None
            
            slug = article.get('slug')
            if not slug:
                slug = self._generate_slug(article.get('title', ''), article_uuid)
            
            # Cache the result
            self._slug_cache[article_uuid] = slug
            return slug
            
        except Exception as e:
            logger.error(f"SEO Middleware: DB lookup failed: {e}")
            return None
    
    async def _send_301_redirect(self, send: Send, redirect_url: str):
        """Send a 301 Moved Permanently response"""
        headers = [
            (b'location', redirect_url.encode('utf-8')),
            (b'cache-control', b'public, max-age=31536000'),  # 1 year (permanent)
            (b'x-redirect-reason', b'seo-migration'),
            (b'content-length', b'0'),
            (b'content-type', b'text/plain'),
        ]
        
        await send({
            'type': 'http.response.start',
            'status': 301,
            'headers': headers,
        })
        
        await send({
            'type': 'http.response.body',
            'body': b'',
        })
        
        logger.info(f"🔀 SEO 301 -> {redirect_url}")
    
    async def _send_410_gone(self, send: Send):
        """Send a 410 Gone response (content permanently removed)"""
        body = b'This content has been permanently removed.'
        
        await send({
            'type': 'http.response.start',
            'status': 410,
            'headers': [
                (b'content-type', b'text/plain; charset=utf-8'),
                (b'content-length', str(len(body)).encode()),
                (b'cache-control', b'public, max-age=86400'),
                (b'x-redirect-reason', b'content-gone'),
            ],
        })
        
        await send({
            'type': 'http.response.body',
            'body': body,
        })
        
        logger.info(f"🚫 SEO 410 Gone")
    
    async def _send_404(self, send: Send):
        """Send a 404 Not Found response"""
        body = b'Article not found'
        
        await send({
            'type': 'http.response.start',
            'status': 404,
            'headers': [
                (b'content-type', b'text/plain'),
                (b'content-length', str(len(body)).encode()),
            ],
        })
        
        await send({
            'type': 'http.response.body',
            'body': body,
        })
    
    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        """ASGI entry point"""
        
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return
        
        path = scope.get('path', '')
        
        # ============================================================
        # 1. Handle UUID patterns (ancien système)
        # ============================================================
        uuid_match = UUID_PATTERN.match(path)
        hex_match = HEX_ID_PATTERN.match(path) if not uuid_match else None
        
        id_match = uuid_match or hex_match
        
        if id_match:
            article_id = id_match.group(1)
            logger.info(f"🔀 SEO: Detected UUID/HexID: {article_id}")
            
            # Lookup slug from database
            slug = self._lookup_slug_by_uuid(article_id)
            
            if not slug:
                logger.warning(f"🔀 SEO: UUID not found: {article_id}")
                await self._send_404(send)
                return
            
            # Redirect to new blog
            redirect_url = f"{NEW_BLOG_BASE_URL}/blog/{slug}"
            await self._send_301_redirect(send, redirect_url)
            return
        
        # ============================================================
        # 2. Handle /blog paths using the mapping
        # ============================================================
        if path.startswith('/blog'):
            action, new_url = get_redirect_for_legacy_url(path)
            
            if action == RedirectAction.REDIRECT_301 and new_url:
                await self._send_301_redirect(send, new_url)
                return
            
            elif action == RedirectAction.GONE_410:
                await self._send_410_gone(send)
                return
            
            # PASS - let it through (will likely 404 on the SPA)
        
        # ============================================================
        # 3. Pass through to the app
        # ============================================================
        await self.app(scope, receive, send)
