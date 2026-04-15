from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Query
from fastapi.responses import HTMLResponse, Response
from typing import List, Optional
from datetime import datetime, timezone
import uuid
import os
import subprocess
from pymongo import MongoClient
from dotenv import load_dotenv
from services.cloudinaryService import cloudinary_service
from services.contentModeration import content_moderation_service
from services.moderationMailer import moderation_mailer
from services.translationService import translation_service

router = APIRouter()

# MongoDB connection - lazy initialized to avoid blocking SRV DNS at import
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

def _get_blog_posts():
    return _get_db()['blog_posts']

def _get_translations_cache():
    return _get_db()['blog_translations']

# Keep module-level references for backward compatibility
# These are lazy proxies that initialize on first attribute access
class _LazyCollection:
    def __init__(self, getter):
        self._getter = getter
    def __getattr__(self, name):
        return getattr(self._getter(), name)

blog_posts = _LazyCollection(_get_blog_posts)
translations_cache = _LazyCollection(_get_translations_cache)
db = _LazyCollection(_get_db)

# -----------------------------
# Blog Sitemap (XML)
# -----------------------------
@router.get('/sitemap.xml')
async def blog_sitemap(public_base: Optional[str] = Query(None)):
    """Dynamic sitemap for blog posts. Returns absolute URLs using PRODUCTION_DOMAIN env."""
    try:
        # Utiliser PRODUCTION_DOMAIN défini dans .env
        PRODUCTION_DOMAIN = public_base or os.getenv('PRODUCTION_DOMAIN', 'https://www.traveltripntips.com')
        
        # Récupérer tous les articles publiés
        posts = list(blog_posts.find(
            {'status': 'published'},
            {'_id': 0, 'slug': 1, 'id': 1, 'updated_at': 1, 'created_at': 1, 'language': 1}
        ).sort('updated_at', -1).limit(1000))
        
        urlset = [
            "<?xml version='1.0' encoding='UTF-8'?>",
            "<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>"
        ]
        
        for p in posts:
            # Préférer slug sinon id
            slug = p.get('slug') or p.get('id')
            if not slug:
                continue
                
            lastmod_dt = p.get('updated_at') or p.get('created_at') or datetime.now(timezone.utc)
            if isinstance(lastmod_dt, datetime):
                lastmod = lastmod_dt.strftime('%Y-%m-%d')
            elif isinstance(lastmod_dt, str):
                # Extraire juste la date si c'est un ISO string
                lastmod = lastmod_dt.split('T')[0] if 'T' in lastmod_dt else lastmod_dt[:10]
            else:
                lastmod = datetime.now(timezone.utc).strftime('%Y-%m-%d')
            
            # Construire l'URL avec slug
            loc = f"{PRODUCTION_DOMAIN}/blog/{slug}"
            
            urlset.extend([
                "  <url>",
                f"    <loc>{loc}</loc>",
                f"    <lastmod>{lastmod}</lastmod>",
                "    <changefreq>weekly</changefreq>",
                "    <priority>0.7</priority>",
                "  </url>"
            ])
            
        urlset.append("</urlset>")
        xml_content = "\n".join(urlset)
        
        return Response(content=xml_content, media_type='application/xml')
    except Exception as e:
        import logging
        logging.error(f"❌ Error generating blog sitemap: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Blog RSS Feed
# -----------------------------
@router.get('/rss.xml')
async def blog_rss_feed(
    language: Optional[str] = Query(None),
    public_base: Optional[str] = Query(None)
):
    """
    RSS 2.0 feed for blog articles
    
    Parameters:
    - language: Filter by language (fr, en, es, de). If None, returns all languages
    - public_base: Base URL for links (optional, uses PUBLIC_SITE_URL env if not provided)
    """
    try:
        from email.utils import formatdate
        from html import escape
        
        PUBLIC_SITE_URL = public_base or os.getenv('PUBLIC_SITE_URL', 'https://seo-migration-prod.preview.emergentagent.com')
        
        # Query for articles
        query = {'status': 'published'}
        if language:
            query['language'] = language
        
        posts = list(blog_posts.find(query).sort('created_at', -1).limit(50))
        
        # Language-specific titles and descriptions
        feed_titles = {
            'fr': 'Blog Communautaire TTT - Récits de Voyage',
            'en': 'TTT Community Blog - Travel Stories',
            'es': 'Blog Comunitario TTT - Relatos de Viaje',
            'de': 'TTT Community-Blog - Reiseberichte',
            None: 'TTT Community Blog - Travel Stories (All Languages)'
        }
        
        feed_descriptions = {
            'fr': 'Découvrez des expériences de voyage authentiques, des conseils pratiques et des destinations inspirantes partagés par notre communauté de voyageurs.',
            'en': 'Discover authentic travel experiences, practical tips, and inspiring destinations shared by our community of travelers.',
            'es': 'Descubre experiencias de viaje auténticas, consejos prácticos y destinos inspiradores compartidos por nuestra comunidad de viajeros.',
            'de': 'Entdecken Sie authentische Reiseerlebnisse, praktische Tipps und inspirierende Reiseziele, die von unserer Reisegemeinschaft geteilt werden.',
            None: 'Discover authentic travel experiences and inspiring destinations from our global travel community.'
        }
        
        feed_title = feed_titles.get(language, feed_titles[None])
        feed_description = feed_descriptions.get(language, feed_descriptions[None])
        feed_link = f"{PUBLIC_SITE_URL}/blog"
        rss_self_link = f"{PUBLIC_SITE_URL}/api/blog/rss.xml"
        if language:
            rss_self_link += f"?language={language}"
        
        # Start RSS XML
        rss_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:content="http://purl.org/rss/1.0/modules/content/">',
            '  <channel>',
            f'    <title>{escape(feed_title)}</title>',
            f'    <link>{feed_link}</link>',
            f'    <description>{escape(feed_description)}</description>',
            f'    <language>{language or "fr"}</language>',
            f'    <atom:link href="{rss_self_link}" rel="self" type="application/rss+xml"/>',
            '    <generator>TTT Blog RSS Generator</generator>',
        ]
        
        # Add items
        for post in posts:
            post_id = post.get('id', '')
            post_title = post.get('title', 'Sans titre')
            post_link = f"{PUBLIC_SITE_URL}/blog/{post_id}"
            
            # Get meta description or create excerpt
            post_description = post.get('meta_description', '')
            if not post_description:
                content = post.get('content', '')
                # Clean HTML for description
                import re
                clean_text = re.sub(r'<[^>]+>', '', content)
                post_description = clean_text[:200] + '...' if len(clean_text) > 200 else clean_text
            
            # Format date (RFC 822)
            pub_date = post.get('created_at')
            if isinstance(pub_date, datetime):
                pub_date_str = formatdate(pub_date.timestamp(), usegmt=True)
            elif isinstance(pub_date, str):
                try:
                    dt = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                    pub_date_str = formatdate(dt.timestamp(), usegmt=True)
                except:
                    pub_date_str = formatdate(usegmt=True)
            else:
                pub_date_str = formatdate(usegmt=True)
            
            # Author
            author_name = post.get('author_name', 'TTT Community')
            author_email = post.get('author_email', 'community@ttt.com')
            
            # Category
            category = post.get('category', 'voyage')
            
            # Image (enclosure for RSS readers)
            images = post.get('images', [])
            image_url = images[0] if images else ''
            
            rss_lines.extend([
                '    <item>',
                f'      <title>{escape(post_title)}</title>',
                f'      <link>{post_link}</link>',
                f'      <guid isPermaLink="true">{post_link}</guid>',
                f'      <description>{escape(post_description)}</description>',
                f'      <pubDate>{pub_date_str}</pubDate>',
                f'      <author>{author_email} ({escape(author_name)})</author>',
                f'      <category>{escape(category)}</category>',
            ])
            
            if image_url:
                rss_lines.append(f'      <enclosure url="{image_url}" type="image/jpeg"/>')
            
            rss_lines.append('    </item>')
        
        rss_lines.extend([
            '  </channel>',
            '</rss>'
        ])
        
        rss_content = '\n'.join(rss_lines)
        return Response(content=rss_content, media_type='application/rss+xml')
        
    except Exception as e:
        print(f"❌ Error generating RSS feed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Submit Blog Post
# -----------------------------
@router.post('/submit')
async def submit_blog_post(
    title: str = Form(...),
    language: str = Form(...),
    destination: str = Form(...),
    category: str = Form(...),
    content: str = Form(...),
    author_name: str = Form(...),
    author_email: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[])
):
    """Submit a new blog post for moderation."""
    try:
        # Generate unique article ID
        article_id = str(uuid.uuid4())

        # Moderate content
        moderation_result = await content_moderation_service.moderate_content(content, title)

        # Upload images to Cloudinary
        image_urls = []
        if images:
            print("🔄 Uploading to Cloudinary...")
            upload_results = await cloudinary_service.upload_multiple_images(images, article_id)
            print(f"📊 Upload results: {upload_results}")  # debug log
            image_urls = [res.get('secure_url') for res in upload_results if res.get('success')]

        now_utc = datetime.now(timezone.utc)
        
        # Generate SEO slug from title
        slug = generate_slug(title, article_id)
        
        # Create blog post document
        blog_post = {
            'id': article_id,
            'slug': slug,  # 🔒 SEO: slug is the canonical URL identifier
            'title': title,
            'language': language,
            'destination': destination,
            'category': category,
            'content': content,
            'author_name': author_name,
            'author_email': author_email,
            'image_urls': image_urls,
            'status': 'published' if moderation_result['approved'] else 'pending',
            'confidence': moderation_result.get('confidence', 0),
            'moderation_reason': moderation_result.get('reason', ''),
            'created_at': now_utc,
            'updated_at': now_utc
        }

        # Save to MongoDB
        blog_posts.insert_one(blog_post)

        # Send moderation email if not approved
        if not moderation_result['approved']:
            email_data = {
                'id': article_id,
                'title': title,
                'language': language,
                'destination': destination,
                'category': category,
                'content': content,
                'author': author_name,
                'confidence': moderation_result.get('confidence', 0),
                'images': image_urls
            }
            await moderation_mailer.send_moderation_email(email_data)

        return {
            'success': True,
            'article_id': article_id,
            'status': blog_post['status'],
            'message': 'Article published!' if moderation_result.get('approved') else 'Article submitted for moderation',
            'confidence': moderation_result.get('confidence', 0),
            'image_urls': image_urls,
            'images_uploaded': len(image_urls)
        }
    except Exception as e:
        print(f"❌ Error submitting blog post: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Get Published Posts (with optional translation and search)
# -----------------------------
@router.get('/published')
async def get_published_posts(
    language: Optional[str] = Query('fr'),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    skip: int = Query(0, ge=0)
):
    try:
        query = {'status': 'published'}
        
        # IMPORTANT: Filter by user's language - only show articles in requested language
        if language:
            query['language'] = language
        
        if category:
            query['category'] = category
        if search:
            query['$or'] = [
                {'title': {'$regex': search, '$options': 'i'}},
                {'content': {'$regex': search, '$options': 'i'}},
                {'destination': {'$regex': search, '$options': 'i'}},
                {'category': {'$regex': search, '$options': 'i'}},
                {'author_name': {'$regex': search, '$options': 'i'}}
            ]
        
        # Get total count for pagination
        total = blog_posts.count_documents(query)
        
        # Get paginated posts
        posts = list(blog_posts.find(query).sort('created_at', -1).skip(skip).limit(limit))
        translated_posts = []
        production_domain = os.getenv('PRODUCTION_DOMAIN', 'https://traveltripntips.com')
        
        for post in posts:
            post['_id'] = str(post['_id'])
            
            # 🔒 SEO: Generate slug if missing and add canonical URL
            if not post.get('slug'):
                slug = generate_slug(post.get('title', ''), post.get('id', ''))
                blog_posts.update_one({'id': post['id']}, {'$set': {'slug': slug}})
                post['slug'] = slug
            
            post['canonical_url'] = f"{production_domain}/blog/{post['slug']}"
            
            # TEMPORARY FIX: Disable real-time translation to fix performance bottleneck
            # Serve articles in original language for now
            if False and language and post.get('language') != language:
                cached = translations_cache.find_one({'article_id': post['id'], 'target_language': language})
                if cached:
                    post['title'] = cached['title']
                    post['content'] = cached['content']
                    post['translated'] = True
                    post['translation_cached'] = True
                else:
                    translation = await translation_service.translate_article(post, language)
                    post['title'] = translation['title']
                    post['content'] = translation['content']
                    post['translated'] = True
                    post['translation_cached'] = False
                    translations_cache.insert_one({
                        'article_id': post['id'],
                        'target_language': language,
                        'title': translation['title'],
                        'content': translation['content'],
                        'cached_at': datetime.now(timezone.utc)
                    })
            else:
                post['translated'] = False
            translated_posts.append(post)
        
        # Calculate has_more for frontend
        has_more = (skip + len(translated_posts)) < total
        
        return {
            'success': True, 
            'count': len(translated_posts), 
            'total': total,
            'skip': skip,
            'limit': limit,
            'has_more': has_more,
            'language': language, 
            'posts': translated_posts
        }
    except Exception as e:
        print(f"❌ Error getting published posts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Moderator Dashboard and Actions
# -----------------------------
@router.get('/moderation')
async def moderation_dashboard(token: str = Query(...), status: Optional[str] = Query('pending')):
    try:
        MODERATION_TOKEN = os.getenv('MODERATION_TOKEN')
        if token != MODERATION_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid moderation token")
        valid_status = ['pending', 'published', 'rejected']
        if status not in valid_status:
            status = 'pending'
        posts = list(blog_posts.find({'status': status}).sort('created_at', -1).limit(100))
        def fmt_date(dt):
            try:
                if isinstance(dt, datetime):
                    return dt.strftime('%Y-%m-%d %H:%M')
                return str(dt)
            except Exception:
                return str(dt)
        rows = "".join([
            f"""
            <tr>
              <td style='padding:10px;border-bottom:1px solid #eee;'>{p.get('title','')}</td>
              <td style='padding:10px;border-bottom:1px solid #eee;text-transform:capitalize;'>{p.get('category','')}</td>
              <td style='padding:10px;border-bottom:1px solid #eee;'>{p.get('destination','')}</td>
              <td style='padding:10px;border-bottom:1px solid #eee;'>{fmt_date(p.get('created_at'))}</td>
              <td style='padding:10px;border-bottom:1px solid #eee;'>
                <a href='/api/blog/{p.get('id')}' target='_blank'>Ouvrir</a>
              </td>
              <td style='padding:10px;border-bottom:1px solid #eee;'>
                <a href='/api/blog/moderation/approve?id={p.get('id')}&token={token}' style='color:#28a745;font-weight:700;'>Approuver</a>
                &nbsp;|&nbsp;
                <a href='/api/blog/moderation/reject?id={p.get('id')}&token={token}' style='color:#dc3545;font-weight:700;'>Rejeter</a>
              </td>
            </tr>
            """ for p in posts
        ])
        html = f"""
        <!DOCTYPE html>
        <html lang='fr'>
        <head>
          <meta charset='UTF-8' />
          <meta name='viewport' content='width=device-width, initial-scale=1.0' />
          <title>Modération TTT</title>
          <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#f5f7fa; margin:0; }}
            .top {{ background:linear-gradient(135deg,#667eea 0%, #764ba2 100%); color:white; padding:24px; }}
            .container {{ max-width: 1000px; margin:20px auto; background:white; border-radius:12px; box-shadow:0 10px 30px rgba(0,0,0,0.1); overflow:hidden; }}
            .tabs a {{ margin-right:12px; color:white; text-decoration:none; font-weight:600; }}
            table {{ width:100%; border-collapse:collapse; }}
            th {{ text-align:left; padding:12px; background:#fafafa; border-bottom:2px solid #eee; }}
          </style>
        </head>
        <body>
          <div class='top'>
            <h1>🛡️ Tableau de modération</h1>
            <div class='tabs'>
              <a href='/api/blog/moderation?token={token}&status=pending'>En attente</a>
              <a href='/api/blog/moderation?token={token}&status=published'>Publiés</a>
              <a href='/api/blog/moderation?token={token}&status=rejected'>Rejetés</a>
            </div>
          </div>
          <div class='container'>
            <table>
              <thead>
                <tr>
                  <th>Titre</th>
                  <th>Catégorie</th>
                  <th>Destination</th>
                  <th>Créé le</th>
                  <th>Voir</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {rows if rows else "<tr><td colspan='6' style='padding:20px;'>Aucun article</td></tr>"}
              </tbody>
            </table>
          </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/moderation/approve')
async def approve_article(id: str = Query(...), token: str = Query(...)):
    try:
        MODERATION_TOKEN = os.getenv('MODERATION_TOKEN')
        if token != MODERATION_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid moderation token")
        article = blog_posts.find_one({'id': id})
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        blog_posts.update_one({'id': id}, {'$set': {'status': 'published', 'moderated_at': datetime.now(timezone.utc)}})
        article_title = article.get('title', 'Unknown')
        html_response = f"""
        <!DOCTYPE html>
        <html lang='fr'>
        <head>
          <meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'>
          <title>Article Approuvé ✅</title>
          <style>body {{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);}} .container {{background:white;padding:40px;border-radius:16px;box-shadow:0 10px 40px rgba(0,0,0,0.2);text-align:center;max-width:500px;}}</style>
        </head>
        <body>
          <div class='container'>
            <div style='font-size:80px;margin-bottom:20px;'>✅</div>
            <h1>Article Approuvé et Publié !</h1>
            <p style='color:#666;'>L'article a été approuvé et est maintenant visible sur le blog TTT Community.</p>
            <div style='background:#f8f9fa;padding:15px;border-radius:8px;margin:20px 0;font-style:italic;color:#333;'>"{article_title}"</div>
            <div style='font-family:monospace;color:#666;'>Article ID: {id}</div>
          </div>
        </body></n        </html>
        """
        return HTMLResponse(content=html_response)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/moderation/reject')
async def reject_article(id: str = Query(...), token: str = Query(...)):
    try:
        MODERATION_TOKEN = os.getenv('MODERATION_TOKEN')
        if token != MODERATION_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid moderation token")
        article = blog_posts.find_one({'id': id})
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        blog_posts.update_one({'id': id}, {'$set': {'status': 'rejected', 'moderated_at': datetime.now(timezone.utc)}})
        article_title = article.get('title', 'Unknown')
        html_response = f"""
        <!DOCTYPE html>
        <html lang='fr'>
        <head>
          <meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'>
          <title>Article Rejeté ⛔</title>
          <style>body {{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:linear-gradient(135deg,#f093fb 0%,#f5576c 100%);}} .container {{background:white;padding:40px;border-radius:16px;box-shadow:0 10px 40px rgba(0,0,0,0.2);text-align:center;max-width:500px;}}</style>
        </head>
        <body>
          <div class='container'>
            <div style='font-size:80px;margin-bottom:20px;'>⛔</div>
            <h1>Article Rejeté</h1>
            <p style='color:#666;'>L'article a été rejeté et ne sera pas publié sur le blog TTT Community.</p>
            <div style='background:#f8f9fa;padding:15px;border-radius:8px;margin:20px 0;font-style:italic;color:#333;'>"{article_title}"</div>
            <div style='font-family:monospace;color:#666;'>Article ID: {id}</div>
          </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html_response)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/moderation/request-edit')
async def request_edit(id: str = Query(...), token: str = Query(...)):
    try:
        MODERATION_TOKEN = os.getenv('MODERATION_TOKEN')
        if token != MODERATION_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid moderation token")
        article = blog_posts.find_one({'id': id})
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        blog_posts.update_one({'id': id}, {'$set': {'status': 'pending', 'needs_edit': True, 'moderated_at': datetime.now(timezone.utc)}})
        html = f"""
        <!DOCTYPE html>
        <html lang='fr'>
        <head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Demande de modification</title></head>
        <body style='font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#f5f7fa;display:flex;align-items:center;justify-content:center;min-height:100vh;'>
          <div style='background:white;padding:30px;border-radius:12px;box-shadow:0 10px 30px rgba(0,0,0,0.1);text-align:center;max-width:520px;'>
            <h1>✍️ Demande de modification</h1>
            <p>Une demande de modification a été enregistrée pour l'article <em>"{article.get('title','')}"</em>.</p>
            <p>Statut mis à jour à <strong>pending</strong> (needs_edit=true).</p>
            <p><a href='/api/blog/moderation?token={token}'>⬅️ Retour au tableau de modération</a></p>
          </div>
        </body>
        </html>
        """
        return HTMLResponse(content=html)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Weekly Auto-Generation Endpoint - Test Page
# -----------------------------
@router.get('/auto-generate-weekly')
async def auto_generate_weekly_form(token: Optional[str] = Query(None)):
    """Display test page for weekly generation"""
    if token:
        # If token provided, show error that GET is not allowed
        return HTMLResponse(content=f"""
        <!DOCTYPE html>
        <html lang='fr'>
        <head>
            <meta charset='UTF-8'>
            <meta name='viewport' content='width=device-width, initial-scale=1.0'>
            <title>Erreur - Méthode incorrecte</title>
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
                       background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                       display: flex; align-items: center; justify-content: center; 
                       min-height: 100vh; margin: 0; }}
                .container {{ background: white; padding: 40px; border-radius: 16px; 
                            box-shadow: 0 10px 40px rgba(0,0,0,0.2); max-width: 600px; }}
                .btn {{ display: inline-block; padding: 12px 24px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                       color: white; text-decoration: none; border-radius: 8px; font-weight: 600; 
                       border: none; cursor: pointer; }}
                .btn:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4); }}
                code {{ background: #f5f5f5; padding: 2px 6px; border-radius: 4px; font-family: monospace; }}
            </style>
        </head>
        <body>
            <div class='container'>
                <h1>⚠️ Méthode HTTP incorrecte</h1>
                <p>Cet endpoint nécessite une requête <strong>POST</strong>, pas GET.</p>
                <h3>Utiliser curl :</h3>
                <p><code>curl -X POST "https://seo-migration-prod.preview.emergentagent.com/api/blog/auto-generate-weekly?token={token}"</code></p>
                <h3>Ou cliquez ci-dessous :</h3>
                <button class='btn' onclick="generateArticles()">🤖 Générer les articles hebdomadaires</button>
                <div id="result" style="margin-top: 20px;"></div>
            </div>
            <script>
                async function generateArticles() {{
                    const btn = event.target;
                    const resultDiv = document.getElementById('result');
                    btn.disabled = true;
                    btn.textContent = '⏱️ Génération en cours (2-3 min)...';
                    resultDiv.innerHTML = '<p style="color: #666;">Veuillez patienter, la génération peut prendre jusqu\'à 3 minutes...</p>';
                    
                    try {{
                        const response = await fetch('/api/blog/auto-generate-weekly?token={token}', {{
                            method: 'POST'
                        }});
                        const data = await response.json();
                        
                        if (data.success) {{
                            resultDiv.innerHTML = `
                                <div style="background: #d4edda; padding: 15px; border-radius: 8px; margin-top: 10px;">
                                    <h3 style="color: #155724; margin-top: 0;">✅ Succès!</h3>
                                    <p style="color: #155724;">${{data.message}}</p>
                                    <ul style="text-align: left; color: #155724;">
                                        ${{data.details.map(d => `<li>${{d}}</li>`).join('')}}
                                    </ul>
                                </div>
                            `;
                        }} else {{
                            resultDiv.innerHTML = `<div style="background: #f8d7da; padding: 15px; border-radius: 8px; color: #721c24;">❌ Erreur: ${{data.detail}}</div>`;
                        }}
                    }} catch (error) {{
                        resultDiv.innerHTML = `<div style="background: #f8d7da; padding: 15px; border-radius: 8px; color: #721c24;">❌ Erreur: ${{error.message}}</div>`;
                    }} finally {{
                        btn.disabled = false;
                        btn.textContent = '🤖 Générer les articles hebdomadaires';
                    }}
                }}
            </script>
        </body>
        </html>
        """)
    else:
        # No token, show form to enter token
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html lang='fr'>
        <head>
            <meta charset='UTF-8'>
            <meta name='viewport' content='width=device-width, initial-scale=1.0'>
            <title>Génération d'articles hebdomadaires TTT</title>
            <style>
                body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; 
                       background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                       display: flex; align-items: center; justify-content: center; 
                       min-height: 100vh; margin: 0; }
                .container { background: white; padding: 40px; border-radius: 16px; 
                            box-shadow: 0 10px 40px rgba(0,0,0,0.2); max-width: 500px; text-align: center; }
                input { width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 8px; 
                       margin: 10px 0; font-size: 14px; box-sizing: border-box; }
                .btn { display: inline-block; padding: 12px 24px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                      color: white; text-decoration: none; border-radius: 8px; font-weight: 600; 
                      border: none; cursor: pointer; margin-top: 10px; }
                .btn:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4); }
            </style>
        </head>
        <body>
            <div class='container'>
                <h1>🤖 Génération d'articles hebdomadaires</h1>
                <p>Entrez le token de sécurité pour générer les articles automatiques</p>
                <input type="password" id="token" placeholder="Token de sécurité" />
                <button class='btn' onclick="redirect()">Continuer</button>
            </div>
            <script>
                function redirect() {
                    const token = document.getElementById('token').value;
                    if (token) {
                        window.location.href = '/api/blog/auto-generate-weekly?token=' + encodeURIComponent(token);
                    } else {
                        alert('Veuillez entrer le token');
                    }
                }
            </script>
        </body>
        </html>
        """)

# -----------------------------
# Weekly Auto-Generation Endpoint - POST
# -----------------------------
@router.post('/auto-generate-weekly')
async def auto_generate_weekly_articles(token: str = Query(...)):
    """
    Generate weekly automated articles (Top Destination + Top Activity)
    Protected endpoint - requires WEEKLY_GENERATION_TOKEN
    """
    try:
        WEEKLY_GENERATION_TOKEN = os.getenv('WEEKLY_GENERATION_TOKEN', 'change-me-in-production')
        if token != WEEKLY_GENERATION_TOKEN:
            raise HTTPException(status_code=403, detail="Invalid generation token")
        
        print("🤖 Starting weekly article generation...")
        
        # Import generation service
        from services.weeklyArticleGenerator import (
            get_top_destination, get_top_activity, get_random_authors,
            generate_destination_article, generate_activity_article
        )
        
        # Get analytics data
        top_dest = get_top_destination(days=7)
        top_act = get_top_activity(days=7)
        authors = get_random_authors(count=2)
        
        if len(authors) < 2:
            raise HTTPException(status_code=500, detail="Not enough authors in database")
        
        results = []
        
        # Generate destination article
        dest_articles = await generate_destination_article(
            top_dest['destination'],
            top_dest['views'],
            authors[0]
        )
        if dest_articles:
            for article in dest_articles:
                blog_posts.insert_one(article)
            results.append(f"✅ Destination: {top_dest['destination']} ({len(dest_articles)} articles)")
        
        # Generate activity article  
        act_articles = await generate_activity_article(
            top_act['activity_id'],
            top_act['activity_title'],
            top_act['destination'],
            top_act['views'],
            authors[1]
        )
        if act_articles:
            for article in act_articles:
                blog_posts.insert_one(article)
            results.append(f"✅ Activity: {top_act['activity_title']} ({len(act_articles)} articles)")
        
        total = (len(dest_articles) if dest_articles else 0) + (len(act_articles) if act_articles else 0)
        
        return {
            'success': True,
            'message': f'Weekly articles generated successfully! {total} articles created.',
            'details': results,
            'top_destination': top_dest,
            'top_activity': top_act
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in weekly generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------
# Get Article by ID (with optional translation)
# -----------------------------
def generate_slug(title: str, article_id: str) -> str:
    """Generate SEO-friendly slug from title"""
    import re
    if not title:
        return article_id
    slug = title.lower()
    accent_map = {'à': 'a', 'â': 'a', 'ä': 'a', 'á': 'a', 'è': 'e', 'ê': 'e', 'ë': 'e', 'é': 'e',
                  'ì': 'i', 'î': 'i', 'ï': 'i', 'í': 'i', 'ò': 'o', 'ô': 'o', 'ö': 'o', 'ó': 'o',
                  'ù': 'u', 'û': 'u', 'ü': 'u', 'ú': 'u', 'ç': 'c', 'ñ': 'n'}
    for accent, replacement in accent_map.items():
        slug = slug.replace(accent, replacement)
    slug = re.sub(r'[^a-z0-9]+', '-', slug).strip('-')
    return slug[:60] if len(slug) > 60 else slug or article_id


# -----------------------------
# 🔒 SEO: Server-Side 301 Redirect for UUID to Slug
# This is the ONLY redirect mechanism - no JavaScript fallback
# -----------------------------
import re
from fastapi.responses import RedirectResponse

def is_uuid_identifier(s: str) -> bool:
    """Check if string is a UUID or hex ID (not a slug)"""
    uuid_pattern = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', re.IGNORECASE)
    hex_pattern = re.compile(r'^[0-9a-f]{24,}$', re.IGNORECASE)
    return bool(uuid_pattern.match(s) or hex_pattern.match(s))


@router.get('/seo-redirect/{article_id}')
async def seo_redirect_uuid_to_slug(article_id: str):
    """
    🔒 SEO: Direct HTTP 301 Redirect from UUID to SEO slug URL
    This endpoint is called by the frontend to get a server-side redirect
    
    Returns: HTTP 301 Redirect to /blog/{slug}
    """
    PRODUCTION_DOMAIN = os.getenv('PRODUCTION_DOMAIN', 'https://traveltripntips.com')
    
    # Only process if it's a UUID
    if not is_uuid_identifier(article_id):
        raise HTTPException(status_code=400, detail="Not a UUID - use direct slug URL")
    
    # Find article by UUID
    post = blog_posts.find_one({'id': article_id, 'status': 'published'})
    
    if not post:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Get or generate slug
    slug = post.get('slug')
    if not slug:
        slug = generate_slug(post.get('title', ''), article_id)
        blog_posts.update_one({'id': article_id}, {'$set': {'slug': slug}})
    
    # Return 301 Permanent Redirect
    redirect_url = f"{PRODUCTION_DOMAIN}/blog/{slug}"
    
    return RedirectResponse(
        url=redirect_url,
        status_code=301,
        headers={
            "X-Robots-Tag": "noindex",  # Don't index the UUID URL
            "Cache-Control": "public, max-age=31536000"  # Cache the redirect for 1 year
        }
    )


@router.get('/{article_id}')
async def get_blog_post(article_id: str, language: Optional[str] = Query('fr')):
    try:
        PRODUCTION_DOMAIN = os.getenv('PRODUCTION_DOMAIN', 'https://traveltripntips.com')
        
        # Try by slug first
        post = blog_posts.find_one({'slug': article_id, 'status': 'published'})
        found_by = 'slug' if post else None
        
        # Try by ID if not found by slug
        if not post:
            post = blog_posts.find_one({'id': article_id, 'status': 'published'})
            found_by = 'id' if post else None
        
        if not post:
            raise HTTPException(status_code=404, detail="Article not found")
        
        post['_id'] = str(post['_id'])
        
        # Generate and store slug if missing
        if not post.get('slug'):
            slug = generate_slug(post.get('title', ''), post.get('id', ''))
            blog_posts.update_one({'id': post['id']}, {'$set': {'slug': slug}})
            post['slug'] = slug
        
        # 🔒 SEO: If accessed via UUID, provide the redirect URL for server-side redirect
        if found_by == 'id' and post.get('slug') and post['slug'] != article_id:
            post['redirect_to_slug'] = True
            post['redirect_url'] = f"/blog/{post['slug']}"
            post['seo_redirect_endpoint'] = f"/api/blog/seo-redirect/{article_id}"
        else:
            post['redirect_to_slug'] = False
        
        # Canonical URL (always use slug)
        post['canonical_url'] = f"{PRODUCTION_DOMAIN}/blog/{post.get('slug', post.get('id'))}"
        post['ssr_url'] = f"{PRODUCTION_DOMAIN}/api/blog-seo/article/{post.get('slug', post.get('id'))}"
        
        if language and post.get('language') != language:
            cached = translations_cache.find_one({'article_id': post['id'], 'target_language': language})
            if cached:
                post['title'] = cached['title']
                post['content'] = cached['content']
                post['translated'] = True
                post['translation_cached'] = True
            else:
                translation = await translation_service.translate_article(post, language)
                post['title'] = translation['title']
                post['content'] = translation['content']
                post['translated'] = True
                post['translation_cached'] = False
                translations_cache.insert_one({
                    'article_id': post['id'],
                    'target_language': language,
                    'title': translation['title'],
                    'content': translation['content'],
                    'cached_at': datetime.now(timezone.utc)
                })
        else:
            post['translated'] = False
        return {'success': True, 'post': post}
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error getting blog post: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
