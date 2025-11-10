from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Query
from fastapi.responses import HTMLResponse, Response
from typing import List, Optional
from datetime import datetime
import uuid
import os
from pymongo import MongoClient
from dotenv import load_dotenv
from services.cloudinaryService import cloudinary_service
from services.contentModeration import content_moderation_service
from services.moderationMailer import moderation_mailer
from services.translationService import translation_service

load_dotenv()
router = APIRouter()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']
translations_cache = db['blog_translations']  # Cache for translations

@router.get('/sitemap.xml')
async def blog_sitemap(public_base: Optional[str] = Query(None)):
    """Dynamic sitemap for blog posts.
    Use absolute URLs if PUBLIC_SITE_URL is available in env or provided via ?public_base.
    """
    try:
        PUBLIC_SITE_URL = public_base or os.getenv('PUBLIC_SITE_URL')
        posts = list(blog_posts.find({'status': 'published'}).sort('updated_at', -1).limit(1000))
        # Build XML
        urlset = [
            "<?xml version='1.0' encoding='UTF-8'?>",
            "<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>"
        ]
        for p in posts:
            p_id = p.get('id')
            lastmod = (p.get('updated_at') or p.get('created_at') or datetime.utcnow()).strftime('%Y-%m-%dT%H:%M:%SZ')
            if PUBLIC_SITE_URL:
                loc = f"{PUBLIC_SITE_URL}/blog/{p_id}"
            else:
                loc = f"/blog/{p_id}"  # Relative, until public_base provided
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
        raise HTTPException(status_code=500, detail=str(e))
