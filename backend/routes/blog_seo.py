"""
🔍 BLOG SEO ROUTES - Server-Side Rendered Blog Articles

SOCIAL SHARING REQUIREMENTS:
- All meta tags rendered server-side (no JS injection)
- Open Graph tags for Facebook/WhatsApp/LinkedIn/iMessage
- Twitter Card tags for Twitter/X
- og:image must be absolute URL, accessible, 1200x630 preferred
- Single instance of each meta tag (no duplicates)
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from typing import Optional, Tuple
from datetime import datetime, timezone
import re
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from html import escape
import urllib.parse

router = APIRouter()

# MongoDB connection - lazy initialized
_client = None
_db = None

def _get_db():
    global _client, _db
    if _db is None:
        MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        DB_NAME = os.environ.get('DB_NAME', 'triptease')
        _client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
        _db = _client[DB_NAME]
    return _db

class _LazyCollection:
    def __init__(self, getter):
        self._getter = getter
    def __getattr__(self, name):
        return getattr(self._getter(), name)

blog_posts = _LazyCollection(lambda: _get_db()['blog_posts'])
db = _LazyCollection(_get_db)

# Production domain (canonical, no www)
PRODUCTION_DOMAIN = 'https://traveltripntips.com'

# Default OG image (must be 1200x630, publicly accessible)
DEFAULT_OG_IMAGE = f"{PRODUCTION_DOMAIN}/og-default-blog.jpg"

# Cloudinary cloud name for image transforms
CLOUDINARY_CLOUD = os.getenv('CLOUDINARY_CLOUD_NAME', 'dtzdckq9h')


# -----------------------------
# Utility Functions
# -----------------------------

def is_uuid(s: str) -> bool:
    """Check if string looks like a UUID"""
    uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
    hex_pattern = re.compile(r'^[0-9a-f]{24,}$', re.IGNORECASE)
    return bool(uuid_pattern.match(s) or hex_pattern.match(s))


def generate_slug(title: str, article_id: str) -> str:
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
    
    slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')
    
    if len(slug) > 60:
        slug = slug[:60].rsplit('-', 1)[0]
    
    return slug or article_id


def get_article_by_slug_or_id(identifier: str):
    """Find article by slug (preferred) or by UUID (legacy)"""
    article = blog_posts.find_one({'slug': identifier, 'status': 'published'})
    if article:
        return article, 'slug'
    
    article = blog_posts.find_one({'id': identifier, 'status': 'published'})
    if article:
        return article, 'id'
    
    return None, None


def format_date(dt) -> str:
    """Format date for display"""
    if isinstance(dt, datetime):
        return dt.strftime('%d %B %Y')
    elif isinstance(dt, str):
        try:
            parsed = datetime.fromisoformat(dt.replace('Z', '+00:00'))
            return parsed.strftime('%d %B %Y')
        except:
            return dt
    return str(dt)


def format_iso_date(dt) -> str:
    """Format date for ISO/meta tags"""
    if isinstance(dt, datetime):
        return dt.strftime('%Y-%m-%d')
    elif isinstance(dt, str):
        return dt.split('T')[0] if 'T' in dt else dt[:10]
    return datetime.now().strftime('%Y-%m-%d')


def generate_excerpt(content: str, existing_excerpt: Optional[str] = None, max_length: int = 180) -> str:
    """
    Generate clean excerpt for social sharing.
    
    Rules:
    1. Use existing excerpt if available
    2. Strip all HTML tags
    3. Collapse whitespace/newlines
    4. Avoid boilerplate phrases
    5. Return 160-200 characters ending at word boundary
    """
    # Use existing excerpt if available and clean
    if existing_excerpt and len(existing_excerpt.strip()) > 50:
        excerpt = existing_excerpt.strip()
        if len(excerpt) <= max_length:
            return excerpt
        # Truncate at word boundary
        excerpt = excerpt[:max_length]
        if ' ' in excerpt:
            excerpt = excerpt.rsplit(' ', 1)[0]
        return excerpt + '...'
    
    if not content:
        return "Découvrez cet article sur Travel Trip N Tips."
    
    # Strip HTML tags
    clean = re.sub(r'<[^>]+>', ' ', content)
    
    # Decode HTML entities
    clean = clean.replace('&nbsp;', ' ')
    clean = clean.replace('&amp;', '&')
    clean = clean.replace('&lt;', '<')
    clean = clean.replace('&gt;', '>')
    clean = clean.replace('&quot;', '"')
    clean = clean.replace('&#39;', "'")
    
    # Collapse whitespace
    clean = ' '.join(clean.split())
    
    # Remove boilerplate phrases
    boilerplate_patterns = [
        r'^Travel Trip N Tips[:\s]*',
        r'^TTT[:\s]*',
        r'^Bienvenue[:\s]*',
        r'^Dans cet article[,:\s]*',
        r'^Introduction[:\s]*',
    ]
    for pattern in boilerplate_patterns:
        clean = re.sub(pattern, '', clean, flags=re.IGNORECASE)
    
    clean = clean.strip()
    
    if not clean:
        return "Découvrez cet article sur Travel Trip N Tips."
    
    # Truncate to max_length at word boundary
    if len(clean) <= max_length:
        return clean
    
    excerpt = clean[:max_length]
    if ' ' in excerpt:
        excerpt = excerpt.rsplit(' ', 1)[0]
    
    # Remove trailing punctuation before adding ellipsis
    excerpt = excerpt.rstrip('.,;:!?-')
    
    return excerpt + '...'


def get_og_image_url(images: list, title: str = '') -> Tuple[str, int, int]:
    """
    Get optimized OG image URL with dimensions.
    
    Returns: (image_url, width, height)
    
    Requirements:
    - Must be absolute URL (https://...)
    - Must be publicly accessible
    - Ideal: 1200x630 (1.91:1 ratio)
    - Minimum: 600x315
    - MUST be JPEG format for Telegram compatibility (no webp)
    """
    # Default fallback
    default_url = DEFAULT_OG_IMAGE
    default_width = 1200
    default_height = 630
    
    if not images or len(images) == 0:
        return (default_url, default_width, default_height)
    
    image_url = images[0]
    
    # Ensure absolute URL
    if not image_url.startswith('http'):
        image_url = f"{PRODUCTION_DOMAIN}{image_url}" if image_url.startswith('/') else f"{PRODUCTION_DOMAIN}/{image_url}"
    
    # If it's a Cloudinary URL, apply OG-optimized transformation
    # IMPORTANT: Use f_jpg (not f_auto) for Telegram compatibility
    if 'cloudinary.com' in image_url or 'res.cloudinary.com' in image_url:
        if '/upload/' in image_url:
            # Remove any existing transformations first
            image_url = re.sub(r'/upload/[^/]+/', '/upload/', image_url)
            # Add Telegram-compatible transformation: JPEG format, 1200x630, good quality
            image_url = re.sub(
                r'/upload/',
                '/upload/c_fill,w_1200,h_630,g_auto,f_jpg,q_auto:good/',
                image_url
            )
        return (image_url, 1200, 630)
    
    # If it's an Unsplash URL, add size parameters and force JPEG
    if 'unsplash.com' in image_url or 'images.unsplash.com' in image_url:
        # Remove existing params and add optimized ones
        base_url = image_url.split('?')[0]
        image_url = f"{base_url}?w=1200&h=630&fit=crop&fm=jpg&q=80"
        return (image_url, 1200, 630)
    
    # If it's a Pexels URL, use their resize API
    if 'pexels.com' in image_url:
        return (image_url, 1200, 630)
    
    # For other URLs, return as-is with assumed dimensions
    return (image_url, 1200, 630)


def escape_for_meta(text: str) -> str:
    """
    Escape text for use in HTML meta tag attributes.
    More aggressive than html.escape() to handle edge cases.
    """
    if not text:
        return ''
    
    # Basic HTML escape
    text = escape(text)
    
    # Remove any remaining newlines/tabs
    text = ' '.join(text.split())
    
    # Escape quotes for attribute safety
    text = text.replace('"', '&quot;')
    
    return text


# -----------------------------
# SSR Blog Article Page
# -----------------------------

@router.get('/article/{slug}')
async def ssr_blog_article(slug: str, request: Request):
    """
    Server-Side Rendered blog article page.
    
    Returns full HTML with:
    - All Open Graph meta tags
    - All Twitter Card meta tags
    - Canonical URL
    - JSON-LD structured data
    
    NO client-side injection - all tags in initial HTML response.
    """
    article, found_by = get_article_by_slug_or_id(slug)
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # If found by ID but article has a slug, redirect to slug URL
    article_slug = article.get('slug')
    if found_by == 'id' and article_slug and article_slug != slug:
        return RedirectResponse(
            url=f"{PRODUCTION_DOMAIN}/blog/{article_slug}",
            status_code=301
        )
    
    # Extract article data
    raw_title = article.get('title', 'Article')
    title = escape_for_meta(raw_title)
    content = article.get('content', '')
    author_name = escape_for_meta(article.get('author_name', 'TTT Community'))
    category = escape_for_meta(article.get('category', 'voyage'))
    destination = escape_for_meta(article.get('destination', ''))
    created_at = article.get('created_at')
    updated_at = article.get('updated_at', created_at)
    language = article.get('language', 'fr')
    
    # Get images
    images = article.get('image_urls', []) or article.get('images', [])
    
    # Generate excerpt (for og:description, twitter:description, meta description)
    existing_excerpt = article.get('excerpt') or article.get('meta_description')
    excerpt = generate_excerpt(content, existing_excerpt, max_length=180)
    excerpt_escaped = escape_for_meta(excerpt)
    
    # Get OG image with dimensions
    og_image_url, og_image_width, og_image_height = get_og_image_url(images, raw_title)
    
    # Build canonical URL
    canonical_slug = article_slug or slug
    canonical_url = f"{PRODUCTION_DOMAIN}/blog/{canonical_slug}"
    
    # Format dates
    display_date = format_date(created_at)
    iso_date = format_iso_date(created_at)
    iso_modified = format_iso_date(updated_at)
    
    # Locale mapping
    locale_map = {'fr': 'fr_FR', 'en': 'en_US', 'es': 'es_ES', 'de': 'de_DE', 'it': 'it_IT'}
    og_locale = locale_map.get(language, 'fr_FR')
    
    # SEO title (with site name)
    seo_title = f"{title} – Travel Trip N Tips"
    
    # Build HTML with ALL social sharing meta tags
    html = f"""<!DOCTYPE html>
<html lang="{language}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- ====== PRIMARY SEO TAGS ====== -->
    <title>{seo_title}</title>
    <meta name="description" content="{excerpt_escaped}">
    <meta name="author" content="{author_name}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <link rel="canonical" href="{canonical_url}">
    
    <!-- ====== OPEN GRAPH (Facebook, WhatsApp, LinkedIn, iMessage, Telegram) ====== -->
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="Travel Trip N Tips">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{excerpt_escaped}">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:image" content="{og_image_url}">
    <meta property="og:image:secure_url" content="{og_image_url}">
    <meta property="og:image:type" content="image/jpeg">
    <meta property="og:image:width" content="{og_image_width}">
    <meta property="og:image:height" content="{og_image_height}">
    <meta property="og:image:alt" content="{title}">
    <meta property="og:locale" content="{og_locale}">
    <meta property="article:published_time" content="{iso_date}T00:00:00Z">
    <meta property="article:modified_time" content="{iso_modified}T00:00:00Z">
    <meta property="article:author" content="{author_name}">
    <meta property="article:section" content="{category}">
    
    <!-- ====== TWITTER CARD ====== -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{excerpt_escaped}">
    <meta name="twitter:image" content="{og_image_url}">
    <meta name="twitter:image:alt" content="{title}">
    
    <!-- ====== FAVICON ====== -->
    <link rel="icon" href="{PRODUCTION_DOMAIN}/favicon.ico">
    <link rel="apple-touch-icon" href="{PRODUCTION_DOMAIN}/logo192.png">
    
    <!-- ====== JSON-LD STRUCTURED DATA ====== -->
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": "{title}",
        "description": "{excerpt_escaped}",
        "image": {{
            "@type": "ImageObject",
            "url": "{og_image_url}",
            "width": {og_image_width},
            "height": {og_image_height}
        }},
        "author": {{
            "@type": "Person",
            "name": "{author_name}"
        }},
        "publisher": {{
            "@type": "Organization",
            "name": "Travel Trip N Tips",
            "logo": {{
                "@type": "ImageObject",
                "url": "{PRODUCTION_DOMAIN}/logo-ttt.png"
            }}
        }},
        "datePublished": "{iso_date}",
        "dateModified": "{iso_modified}",
        "mainEntityOfPage": {{
            "@type": "WebPage",
            "@id": "{canonical_url}"
        }},
        "inLanguage": "{language}"
    }}
    </script>
    
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.7;
            color: #1a1a2e;
            background: #f8f9fa;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }}
        .header a {{
            color: white;
            text-decoration: none;
            font-weight: 700;
            font-size: 1.5rem;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }}
        article {{
            background: white;
            border-radius: 12px;
            padding: 40px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            margin-top: -60px;
            position: relative;
        }}
        .hero-image {{
            width: 100%;
            height: 300px;
            object-fit: cover;
            border-radius: 8px;
            margin-bottom: 24px;
        }}
        h1 {{
            font-size: 2rem;
            margin-bottom: 16px;
            color: #1a1a2e;
        }}
        .meta {{
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            color: #666;
            font-size: 0.9rem;
            margin-bottom: 24px;
            padding-bottom: 24px;
            border-bottom: 1px solid #eee;
        }}
        .meta span {{
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .category {{
            background: #667eea;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            text-transform: capitalize;
        }}
        .content {{
            font-size: 1.1rem;
        }}
        .content p {{
            margin-bottom: 1.5em;
        }}
        .content h2 {{
            font-size: 1.5rem;
            margin: 2em 0 1em;
            color: #1a1a2e;
        }}
        .content h3 {{
            font-size: 1.25rem;
            margin: 1.5em 0 0.75em;
            color: #333;
        }}
        .content img {{
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            margin: 1em 0;
        }}
        .content ul, .content ol {{
            margin: 1em 0 1em 2em;
        }}
        .content li {{
            margin-bottom: 0.5em;
        }}
        .footer {{
            text-align: center;
            padding: 40px 20px;
            color: #666;
            font-size: 0.9rem;
        }}
        .footer a {{
            color: #667eea;
            text-decoration: none;
        }}
        .back-link {{
            display: inline-block;
            margin-top: 30px;
            padding: 12px 24px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
        }}
        .back-link:hover {{
            background: #5a6fd6;
        }}
        @media (max-width: 600px) {{
            article {{ padding: 24px; margin-top: -40px; }}
            h1 {{ font-size: 1.5rem; }}
            .content {{ font-size: 1rem; }}
        }}
    </style>
</head>
<body>
    <header class="header">
        <a href="{PRODUCTION_DOMAIN}/">Travel Trip N Tips</a>
    </header>
    
    <div class="container">
        <article>
            <img src="{og_image_url}" alt="{title}" class="hero-image" loading="eager">
            
            <h1>{raw_title}</h1>
            
            <div class="meta">
                <span class="category">{category}</span>
                <span>📍 {destination}</span>
                <span>✍️ {author_name}</span>
                <span>📅 {display_date}</span>
            </div>
            
            <div class="content">
                {content}
            </div>
            
            <a href="{PRODUCTION_DOMAIN}/blog" class="back-link">← Retour au blog</a>
        </article>
    </div>
    
    <footer class="footer">
        <p>© 2025 <a href="{PRODUCTION_DOMAIN}/">Travel Trip N Tips</a> - Tous droits réservés</p>
        <p><a href="{PRODUCTION_DOMAIN}/blog">Blog</a> | <a href="{PRODUCTION_DOMAIN}/privacy-policy">Confidentialité</a></p>
    </footer>
</body>
</html>"""
    
    # Return with cache headers that allow crawlers to fetch fresh meta
    return HTMLResponse(content=html, headers={
        'Cache-Control': 'public, max-age=3600, stale-while-revalidate=86400',
        'X-Robots-Tag': 'index, follow',
        'Vary': 'Accept-Encoding'
    })


# -----------------------------
# Blog Sitemap (SEO URLs only)
# -----------------------------

@router.get('/sitemap-blog.xml')
async def blog_sitemap_seo():
    """SEO Blog Sitemap - canonical URLs only"""
    try:
        posts = list(blog_posts.find(
            {'status': 'published'},
            {'_id': 0, 'slug': 1, 'id': 1, 'title': 1, 'updated_at': 1, 'created_at': 1}
        ).sort('updated_at', -1).limit(1000))
        
        xml_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        ]
        
        for post in posts:
            slug = post.get('slug')
            if not slug:
                slug = generate_slug(post.get('title', ''), post.get('id', ''))
                blog_posts.update_one(
                    {'id': post.get('id')},
                    {'$set': {'slug': slug}}
                )
            
            lastmod = format_iso_date(post.get('updated_at') or post.get('created_at'))
            loc = f"{PRODUCTION_DOMAIN}/blog/{slug}"
            
            xml_lines.extend([
                '  <url>',
                f'    <loc>{loc}</loc>',
                f'    <lastmod>{lastmod}</lastmod>',
                '    <changefreq>weekly</changefreq>',
                '    <priority>0.7</priority>',
                '  </url>'
            ])
        
        xml_lines.append('</urlset>')
        
        return Response(
            content='\n'.join(xml_lines),
            media_type='application/xml',
            headers={'Cache-Control': 'public, max-age=3600'}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Generate Slugs for Existing Articles
# -----------------------------

@router.post('/generate-slugs')
async def generate_all_slugs(token: str = Query(...)):
    """Generate SEO slugs for all existing articles"""
    MODERATION_TOKEN = os.getenv('MODERATION_TOKEN')
    if token != MODERATION_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid token")
    
    try:
        articles = list(blog_posts.find(
            {'status': 'published', '$or': [{'slug': None}, {'slug': ''}]},
            {'_id': 0, 'id': 1, 'title': 1}
        ))
        
        updated = 0
        for article in articles:
            slug = generate_slug(article.get('title', ''), article.get('id', ''))
            blog_posts.update_one(
                {'id': article['id']},
                {'$set': {'slug': slug}}
            )
            updated += 1
        
        return {
            'success': True,
            'updated': updated,
            'message': f'Generated slugs for {updated} articles'
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# UUID to Slug Redirect
# -----------------------------

@router.get('/redirect/{article_id}')
async def redirect_uuid_to_slug(article_id: str):
    """301 Redirect from UUID URL to SEO slug URL"""
    article = blog_posts.find_one({'id': article_id, 'status': 'published'})
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    slug = article.get('slug')
    if not slug:
        slug = generate_slug(article.get('title', ''), article_id)
        blog_posts.update_one({'id': article_id}, {'$set': {'slug': slug}})
    
    return RedirectResponse(
        url=f"{PRODUCTION_DOMAIN}/blog/{slug}",
        status_code=301
    )


# Export router
blog_seo_router = router
