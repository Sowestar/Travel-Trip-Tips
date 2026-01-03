"""
🔍 BLOG SEO ROUTES - Server-Side Rendered Blog Articles

This module provides:
1. SEO-friendly slug URLs for blog articles
2. Server-Side Rendered HTML for crawlers
3. 301 redirects from UUID to slugs
4. Proper meta tags for SEO and social sharing
5. Sitemap generation with canonical URLs
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from typing import Optional
from datetime import datetime, timezone
import re
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from html import escape

load_dotenv()
router = APIRouter()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

# Production domain (canonical, no www)
PRODUCTION_DOMAIN = 'https://traveltripntips.com'

# -----------------------------
# Utility Functions
# -----------------------------

def is_uuid(s: str) -> bool:
    """Check if string looks like a UUID (contains only hex chars and dashes, 32+ chars)"""
    import re
    # UUID pattern: 8-4-4-4-12 hex chars
    uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
    # Also match simple hex IDs (32+ chars without dashes)
    hex_pattern = re.compile(r'^[0-9a-f]{24,}$', re.IGNORECASE)
    return bool(uuid_pattern.match(s) or hex_pattern.match(s))

def generate_slug(title: str, article_id: str) -> str:
    """
    Generate SEO-friendly slug from title
    Example: "Guide Voyage Paris 2024" -> "guide-voyage-paris-2024"
    """
    if not title:
        return article_id
    
    # Normalize: lowercase, remove accents, replace spaces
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
    
    # Replace special chars with hyphens
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    
    # Remove leading/trailing hyphens
    slug = slug.strip('-')
    
    # Limit length
    if len(slug) > 60:
        slug = slug[:60].rsplit('-', 1)[0]
    
    return slug or article_id


def get_article_by_slug_or_id(identifier: str):
    """
    Find article by slug (preferred) or by UUID (legacy)
    """
    # Try by slug first
    article = blog_posts.find_one({'slug': identifier, 'status': 'published'})
    if article:
        return article, 'slug'
    
    # Try by ID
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


def clean_html_for_description(content: str, max_length: int = 160) -> str:
    """Strip HTML tags and create clean description"""
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', content)
    # Remove extra whitespace
    clean = ' '.join(clean.split())
    # Truncate
    if len(clean) > max_length:
        clean = clean[:max_length-3] + '...'
    return clean


# -----------------------------
# SSR Blog Article Page
# -----------------------------

@router.get('/article/{slug}')
async def ssr_blog_article(slug: str, request: Request):
    """
    Server-Side Rendered blog article page
    Returns full HTML with all SEO metadata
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
    title = escape(article.get('title', 'Article'))
    content = article.get('content', '')
    author_name = escape(article.get('author_name', 'TTT Community'))
    category = escape(article.get('category', 'voyage'))
    destination = escape(article.get('destination', ''))
    created_at = article.get('created_at')
    updated_at = article.get('updated_at', created_at)
    images = article.get('image_urls', []) or article.get('images', [])
    main_image = images[0] if images else f"{PRODUCTION_DOMAIN}/og-image.jpg"
    meta_description = article.get('meta_description', '')
    
    if not meta_description:
        meta_description = clean_html_for_description(content)
    
    # Build canonical URL
    canonical_slug = article_slug or slug
    canonical_url = f"{PRODUCTION_DOMAIN}/blog/{canonical_slug}"
    
    # Format dates
    display_date = format_date(created_at)
    iso_date = format_iso_date(created_at)
    iso_modified = format_iso_date(updated_at)
    
    # Build HTML with full SEO
    html = f"""<!DOCTYPE html>
<html lang="{article.get('language', 'fr')}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- Primary Meta Tags -->
    <title>{title} | Travel Trip N Tips</title>
    <meta name="title" content="{title} | Travel Trip N Tips">
    <meta name="description" content="{escape(meta_description)}">
    <meta name="author" content="{author_name}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
    <link rel="canonical" href="{canonical_url}">
    
    <!-- Open Graph / Facebook -->
    <meta property="og:type" content="article">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{escape(meta_description)}">
    <meta property="og:image" content="{main_image}">
    <meta property="og:site_name" content="Travel Trip N Tips">
    <meta property="og:locale" content="fr_FR">
    <meta property="article:published_time" content="{iso_date}T00:00:00Z">
    <meta property="article:modified_time" content="{iso_modified}T00:00:00Z">
    <meta property="article:author" content="{author_name}">
    <meta property="article:section" content="{category}">
    
    <!-- Twitter -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:url" content="{canonical_url}">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{escape(meta_description)}">
    <meta name="twitter:image" content="{main_image}">
    
    <!-- Favicon -->
    <link rel="icon" href="{PRODUCTION_DOMAIN}/favicon.ico">
    <link rel="apple-touch-icon" href="{PRODUCTION_DOMAIN}/logo192.png">
    
    <!-- JSON-LD Structured Data -->
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": "{title}",
        "description": "{escape(meta_description)}",
        "image": "{main_image}",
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
        }}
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
            {"<img src='" + main_image + "' alt='" + title + "' class='hero-image'>" if images else ""}
            
            <h1>{title}</h1>
            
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
    
    return HTMLResponse(content=html, headers={
        'Cache-Control': 'public, max-age=3600',
        'X-Robots-Tag': 'index, follow'
    })


# -----------------------------
# Blog Sitemap (SEO URLs only)
# -----------------------------

@router.get('/sitemap-blog.xml')
async def blog_sitemap_seo():
    """
    SEO Blog Sitemap
    Returns ONLY canonical URLs with SEO slugs (no UUIDs, no www)
    """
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
            # Generate slug if not exists
            slug = post.get('slug')
            if not slug:
                slug = generate_slug(post.get('title', ''), post.get('id', ''))
                # Update article with generated slug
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
    """
    Generate SEO slugs for all existing articles
    Admin endpoint - requires moderation token
    """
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
    """
    301 Redirect from UUID URL to SEO slug URL
    """
    article = blog_posts.find_one({'id': article_id, 'status': 'published'})
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    slug = article.get('slug')
    if not slug:
        # Generate and save slug
        slug = generate_slug(article.get('title', ''), article_id)
        blog_posts.update_one({'id': article_id}, {'$set': {'slug': slug}})
    
    return RedirectResponse(
        url=f"{PRODUCTION_DOMAIN}/blog/{slug}",
        status_code=301
    )


# Export router
blog_seo_router = router
