"""
🔒 SEO MIDDLEWARE - Server-Side UUID to Slug 301 Redirect

This ASGI middleware intercepts ALL /blog/{uuid} requests and returns
a direct HTTP 301 redirect to /blog/{slug} WITHOUT going through
the frontend or any /api/ endpoint.

Pattern matched: ^/blog/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(_[a-z]{2})?$

Result: Single redirect chain
  /blog/{uuid} → 301 → /blog/{slug} → 200 SSR HTML
"""

import re
import os
import logging
from typing import Callable, Optional
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.responses import Response
from pymongo import MongoClient

logger = logging.getLogger(__name__)

# UUID pattern with optional language suffix (_fr, _en, etc.)
UUID_PATTERN = re.compile(
    r'^/blog/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(_([a-z]{2}))?$',
    re.IGNORECASE
)

# Also match MongoDB ObjectId style hex IDs (24 chars)
HEX_ID_PATTERN = re.compile(
    r'^/blog/([0-9a-f]{24})(_([a-z]{2}))?$',
    re.IGNORECASE
)


class SEORedirectMiddleware:
    """
    ASGI Middleware for SEO-compliant 301 redirects from UUID URLs to slug URLs.
    
    Features:
    - Intercepts /blog/{uuid} before any route handler
    - Returns HTTP 301 with empty body
    - Includes proper cache headers
    - Supports language suffix in UUID URLs
    """
    
    def __init__(self, app: ASGIApp):
        self.app = app
        self._db = None
        self._db_initialized = False
        
    def _get_db(self):
        """Lazy load database connection"""
        if not self._db_initialized:
            try:
                MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
                DB_NAME = os.environ.get('DB_NAME', 'triptease')
                client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=2000)
                self._db = client[DB_NAME]
                self._db_initialized = True
            except Exception as e:
                logger.error(f"SEO Middleware: Failed to connect to MongoDB: {e}")
                return None
        return self._db
    
    def _generate_slug(self, title: str, article_id: str) -> str:
        """Generate SEO-friendly slug from title"""
        if not title:
            return article_id
        
        slug = title.lower()
        
        # Remove accents
        accent_map = {
            'à': 'a', 'â': 'a', 'ä': 'a', 'á': 'a',
            'è': 'e', 'ê': 'e', 'ë': 'e', 'é': 'e',
            'ì': 'i', 'î': 'i', 'ï': 'i', 'í': 'i',
            'ò': 'o', 'ô': 'o', 'ö': 'o', 'ó': 'o',
            'ù': 'u', 'û': 'u', 'ü': 'u', 'ú': 'u',
            'ç': 'c', 'ñ': 'n'
        }
        for accent, replacement in accent_map.items():
            slug = slug.replace(accent, replacement)
        
        # Replace non-alphanumeric with hyphens
        slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')
        
        # Limit length
        if len(slug) > 60:
            slug = slug[:60].rsplit('-', 1)[0]
        
        return slug or article_id
    
    def _lookup_slug(self, article_uuid: str, language: Optional[str] = None) -> Optional[str]:
        """
        Look up the slug for a given UUID from the database.
        Returns None if article not found.
        """
        db = self._get_db()
        if db is None:
            return None
        
        try:
            article = db.blog_posts.find_one(
                {'id': article_uuid, 'status': 'published'},
                {'_id': 0, 'slug': 1, 'title': 1}
            )
            
            if not article:
                return None
            
            slug = article.get('slug')
            if not slug:
                # Generate slug from title
                slug = self._generate_slug(article.get('title', ''), article_uuid)
                # Save generated slug to database
                db.blog_posts.update_one(
                    {'id': article_uuid},
                    {'$set': {'slug': slug}}
                )
            
            return slug
            
        except Exception as e:
            logger.error(f"SEO Middleware: Database lookup failed: {e}")
            return None
    
    async def _send_301_redirect(self, send: Send, redirect_url: str):
        """Send a 301 redirect response with empty body"""
        
        # Response headers
        headers = [
            (b'location', redirect_url.encode('utf-8')),
            (b'cache-control', b'public, max-age=86400'),  # 24h cache (adjustable)
            (b'x-robots-tag', b'noindex'),
            (b'content-length', b'0'),
            (b'content-type', b'text/plain'),
        ]
        
        # Send response start
        await send({
            'type': 'http.response.start',
            'status': 301,
            'headers': headers,
        })
        
        # Send empty body
        await send({
            'type': 'http.response.body',
            'body': b'',
        })
    
    async def _send_404(self, send: Send):
        """Send a 404 response"""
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
        """
        ASGI entry point.
        Intercepts HTTP requests to /blog/{uuid} and redirects to /blog/{slug}
        """
        
        # Only process HTTP requests
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return
        
        path = scope.get('path', '')
        
        # Check if path matches UUID pattern
        uuid_match = UUID_PATTERN.match(path)
        hex_match = HEX_ID_PATTERN.match(path) if not uuid_match else None
        
        match = uuid_match or hex_match
        
        if match:
            article_uuid = match.group(1)
            language = match.group(3) if match.lastindex >= 3 else None
            
            logger.info(f"🔀 SEO Middleware: Intercepted /blog/{article_uuid}")
            
            # Lookup slug from database
            slug = self._lookup_slug(article_uuid, language)
            
            if not slug:
                logger.warning(f"🔀 SEO Middleware: Article not found for UUID {article_uuid}")
                await self._send_404(send)
                return
            
            # Build redirect URL
            production_domain = os.environ.get('PRODUCTION_DOMAIN', 'https://traveltripntips.com')
            redirect_url = f"{production_domain}/blog/{slug}"
            
            logger.info(f"🔀 SEO Middleware: 301 Redirect -> {redirect_url}")
            
            # Send 301 redirect
            await self._send_301_redirect(send, redirect_url)
            return
        
        # Not a UUID path, pass through to the app
        await self.app(scope, receive, send)
