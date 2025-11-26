#!/usr/bin/env python3
"""
Weekly Automated Blog Articles Generator for TTT
Generates 2 articles every Sunday at 10:00 UTC:
1. Article about the top destination of the week
2. Article about the top activity of the week
"""

import os
import sys
import random
import asyncio
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv
import requests
import uuid

# Load environment variables
load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', 'sk-emergent-29a76A577569686443')
UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY')
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']
blog_authors = db['blog_authors']
analytics_collection = db['analytics']

# Try to get Emergent LLM key if OpenAI key not found
USE_EMERGENT_LLM = False
if not OPENAI_API_KEY:
    try:
        from emergentintegrations.llm import ChatLLM
        USE_EMERGENT_LLM = True
        print("✅ Using Emergent LLM key")
    except ImportError:
        print("❌ No OpenAI key and emergentintegrations not installed")
        sys.exit(1)
else:
    print("✅ Using OpenAI key")


def get_top_destination(days=7):
    """Get the most viewed destination in the last N days"""
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    pipeline = [
        {
            '$match': {
                'type': 'destination_view',
                'timestamp': {'$gte': cutoff_date}
            }
        },
        {
            '$group': {
                '_id': '$destination',
                'count': {'$sum': 1}
            }
        },
        {
            '$sort': {'count': -1}
        },
        {
            '$limit': 1
        }
    ]
    
    result = list(analytics_collection.aggregate(pipeline))
    
    if result:
        return {
            'destination': result[0]['_id'],
            'views': result[0]['count']
        }
    else:
        # Fallback to popular destinations if no analytics data
        popular_destinations = [
            'Paris, France', 'Rome, Italy', 'Barcelona, Spain', 
            'London, UK', 'Tokyo, Japan', 'New York, USA'
        ]
        return {
            'destination': random.choice(popular_destinations),
            'views': random.randint(50, 200)
        }


def get_top_activity(days=7):
    """Get the most viewed activity in the last N days"""
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    pipeline = [
        {
            '$match': {
                'type': 'activity_view',
                'timestamp': {'$gte': cutoff_date}
            }
        },
        {
            '$group': {
                '_id': {
                    'activity_id': '$activity_id',
                    'activity_title': '$activity_title',
                    'destination': '$destination'
                },
                'count': {'$sum': 1}
            }
        },
        {
            '$sort': {'count': -1}
        },
        {
            '$limit': 1
        }
    ]
    
    result = list(analytics_collection.aggregate(pipeline))
    
    if result:
        return {
            'activity_id': result[0]['_id']['activity_id'],
            'activity_title': result[0]['_id']['activity_title'],
            'destination': result[0]['_id']['destination'],
            'views': result[0]['count']
        }
    else:
        # Fallback to popular activities if no analytics data
        popular_activities = [
            {'title': 'Visite guidée du Louvre', 'destination': 'Paris, France'},
            {'title': 'Tour du Colisée', 'destination': 'Rome, Italy'},
            {'title': 'Parc Güell', 'destination': 'Barcelona, Spain'},
        ]
        activity = random.choice(popular_activities)
        return {
            'activity_id': str(uuid.uuid4()),
            'activity_title': activity['title'],
            'destination': activity['destination'],
            'views': random.randint(30, 150)
        }


def get_random_authors(count=2):
    """Get N random different authors from the database"""
    authors = list(blog_authors.aggregate([{'$sample': {'size': count}}]))
    return authors


def generate_article_with_llm(prompt, language='fr'):
    """Generate article content using LLM"""
    try:
        if OPENAI_API_KEY and not USE_EMERGENT_LLM:
            # Use OpenAI directly
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {OPENAI_API_KEY}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'gpt-4',
                    'messages': [
                        {
                            'role': 'system',
                            'content': f'Tu es un rédacteur de blog de voyage expert. Réponds uniquement en HTML propre sans balises ```html. Langue: {language}'
                        },
                        {
                            'role': 'user',
                            'content': prompt
                        }
                    ],
                    'temperature': 0.8,
                    'max_tokens': 800
                },
                timeout=60
            )
            response.raise_for_status()
            content = response.json()['choices'][0]['message']['content']
            # Clean up any markdown artifacts
            content = content.replace('```html', '').replace('```', '').strip()
            return content
        else:
            # Use Emergent LLM
            from emergentintegrations.llm import ChatLLM
            llm = ChatLLM()
            messages = [
                {
                    'role': 'system',
                    'content': f'Tu es un rédacteur de blog de voyage expert. Réponds uniquement en HTML propre sans balises ```html. Langue: {language}'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
            response = llm.chat(messages=messages, temperature=0.8, max_tokens=800)
            content = response.get('content', '')
            content = content.replace('```html', '').replace('```', '').strip()
            return content
    except Exception as e:
        print(f"❌ Error generating article with LLM: {str(e)}")
        return None


def fetch_unsplash_image(query):
    """Fetch relevant image from Unsplash"""
    if not UNSPLASH_ACCESS_KEY:
        print("⚠️ No Unsplash key, using placeholder")
        return f"https://source.unsplash.com/800x600/?{query.replace(' ', ',')}"
    
    try:
        response = requests.get(
            'https://api.unsplash.com/search/photos',
            params={
                'query': query,
                'per_page': 1,
                'orientation': 'landscape'
            },
            headers={'Authorization': f'Client-ID {UNSPLASH_ACCESS_KEY}'},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        if data['results']:
            return data['results'][0]['urls']['regular']
        else:
            return f"https://source.unsplash.com/800x600/?{query.replace(' ', ',')}"
    except Exception as e:
        print(f"⚠️ Unsplash error: {str(e)}, using placeholder")
        return f"https://source.unsplash.com/800x600/?{query.replace(' ', ',')}"


def upload_to_cloudinary(image_url, public_id):
    """Upload image to Cloudinary"""
    if not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
        print("⚠️ No Cloudinary config, using original URL")
        return image_url
    
    try:
        import cloudinary
        import cloudinary.uploader
        
        cloudinary.config(
            cloud_name=CLOUDINARY_CLOUD_NAME,
            api_key=CLOUDINARY_API_KEY,
            api_secret=CLOUDINARY_API_SECRET
        )
        
        result = cloudinary.uploader.upload(
            image_url,
            public_id=public_id,
            folder='weekly_blog'
        )
        return result['secure_url']
    except Exception as e:
        print(f"⚠️ Cloudinary error: {str(e)}, using original URL")
        return image_url


def translate_article(title, content, target_language):
    """Translate article to target language"""
    prompt = f"""Traduis cet article de blog en {target_language}.
Retourne UNIQUEMENT le HTML traduit, sans balises ```html.

TITRE: {title}

CONTENU:
{content}

Format de réponse:
<h2>[Titre traduit]</h2>
[Contenu HTML traduit]
"""
    
    return generate_article_with_llm(prompt, target_language)


def generate_destination_article(destination, views, author):
    """Generate Article 1: Top Destination of the week"""
    print(f"\n📍 Generating destination article for: {destination}")
    
    # French article
    title_fr = f"Pourquoi {destination} séduit de plus en plus les voyageurs TTT"
    
    prompt_fr = f"""Rédige un article de blog de 400-600 mots sur la destination: {destination}

TITRE: {title_fr}

STRUCTURE REQUISE (en HTML propre, sans ```html):
- Introduction engageante sur la popularité récente ({views} vues cette semaine)
- Section sur les activités principales à faire
- Section sur la météo actuelle et meilleure période pour visiter
- Section sur le coût de la vie (budget quotidien estimé)
- Conseil culturel important à connaître
- Conclusion avec appel à l'action

STYLE: Personnel, authentique, comme un ami qui partage son expérience.
TON: Chaleureux et informatif, sans être commercial.
FORMAT: HTML propre avec <h3>, <p>, <ul>/<li>, <strong>.
"""
    
    content_fr = generate_article_with_llm(prompt_fr, 'fr')
    if not content_fr:
        print("❌ Failed to generate French content")
        return None
    
    # Fetch image
    print(f"🖼️  Fetching image for {destination}")
    image_query = destination.replace(',', ' ')
    image_url = fetch_unsplash_image(image_query)
    
    # Upload to Cloudinary
    article_id = str(uuid.uuid4())
    cloudinary_url = upload_to_cloudinary(image_url, f"weekly_destination_{datetime.now().strftime('%Y%m%d')}_{article_id}")
    
    # Translations
    print("🌍 Translating to EN, ES, DE...")
    content_en = translate_article(title_fr, content_fr, 'English')
    content_es = translate_article(title_fr, content_fr, 'Spanish')
    content_de = translate_article(title_fr, content_fr, 'German')
    
    # Extract translated titles
    import re
    title_en = re.search(r'<h2>(.*?)</h2>', content_en).group(1) if content_en and '<h2>' in content_en else f"Why {destination} is increasingly attracting TTT travelers"
    title_es = re.search(r'<h2>(.*?)</h2>', content_es).group(1) if content_es and '<h2>' in content_es else f"Por qué {destination} seduce cada vez más a los viajeros TTT"
    title_de = re.search(r'<h2>(.*?)</h2>', content_de).group(1) if content_de and '<h2>' in content_de else f"Warum {destination} immer mehr TTT-Reisende anzieht"
    
    # Remove title tags from content (title is stored separately)
    content_en = re.sub(r'<h2>.*?</h2>', '', content_en) if content_en else ''
    content_es = re.sub(r'<h2>.*?</h2>', '', content_es) if content_es else ''
    content_de = re.sub(r'<h2>.*?</h2>', '', content_de) if content_de else ''
    
    # Create article objects for each language
    now_utc = datetime.now(timezone.utc)
    
    articles = []
    for lang, title, content in [
        ('fr', title_fr, content_fr),
        ('en', title_en, content_en),
        ('es', title_es, content_es),
        ('de', title_de, content_de)
    ]:
        article = {
            'id': f"{article_id}_{lang}",
            'title': title,
            'language': lang,
            'destination': destination,
            'category': 'destinations',
            'content': content,
            'author_name': author['name'],
            'author_email': author.get('email', ''),
            'author_bio': author.get('bio', ''),
            'author_avatar': author.get('avatar', ''),
            'images': [cloudinary_url],
            'status': 'published',
            'views_count': views,
            'is_auto_generated': True,
            'auto_generation_type': 'weekly_destination',
            'created_at': now_utc,
            'updated_at': now_utc,
            'published_at': now_utc
        }
        articles.append(article)
    
    return articles


def generate_activity_article(activity_id, activity_title, destination, views, author):
    """Generate Article 2: Top Activity of the week"""
    print(f"\n🎢 Generating activity article for: {activity_title}")
    
    # French article
    title_fr = f"Top TTT : {activity_title} est la préférence n°1 de nos voyageurs"
    
    prompt_fr = f"""Rédige un article de blog de 400-600 mots sur l'activité: {activity_title} à {destination}

TITRE: {title_fr}

STRUCTURE REQUISE (en HTML propre, sans ```html):
- Introduction sur la popularité de cette activité ({views} vues cette semaine)
- Description détaillée de l'activité et ce qui la rend unique
- Avis et expériences de voyageurs TTT (inventer 2-3 témoignages courts)
- Conseils pratiques (durée, meilleur moment, réservation)
- Catégorie de l'activité (culture, gastronomie, nature, aventure)
- Call-to-action pour découvrir cette activité sur TTT

STYLE: Personnel, authentique, comme un ami qui partage son expérience.
TON: Enthousiaste et informatif, sans être commercial.
FORMAT: HTML propre avec <h3>, <p>, <ul>/<li>, <strong>, <blockquote> pour les avis.
"""
    
    content_fr = generate_article_with_llm(prompt_fr, 'fr')
    if not content_fr:
        print("❌ Failed to generate French content")
        return None
    
    # Fetch image
    print(f"🖼️  Fetching image for {activity_title}")
    image_query = f"{activity_title} {destination}".replace(',', ' ')
    image_url = fetch_unsplash_image(image_query)
    
    # Upload to Cloudinary
    article_id = str(uuid.uuid4())
    cloudinary_url = upload_to_cloudinary(image_url, f"weekly_activity_{datetime.now().strftime('%Y%m%d')}_{article_id}")
    
    # Translations
    print("🌍 Translating to EN, ES, DE...")
    content_en = translate_article(title_fr, content_fr, 'English')
    content_es = translate_article(title_fr, content_fr, 'Spanish')
    content_de = translate_article(title_fr, content_fr, 'German')
    
    # Extract translated titles
    import re
    title_en = re.search(r'<h2>(.*?)</h2>', content_en).group(1) if content_en and '<h2>' in content_en else f"TTT Top: {activity_title} is our travelers' #1 preference"
    title_es = re.search(r'<h2>(.*?)</h2>', content_es).group(1) if content_es and '<h2>' in content_es else f"Top TTT: {activity_title} es la preferencia n°1 de nuestros viajeros"
    title_de = re.search(r'<h2>(.*?)</h2>', content_de).group(1) if content_de and '<h2>' in content_de else f"TTT Top: {activity_title} ist die Nr. 1 Präferenz unserer Reisenden"
    
    # Remove title tags from content
    content_en = re.sub(r'<h2>.*?</h2>', '', content_en) if content_en else ''
    content_es = re.sub(r'<h2>.*?</h2>', '', content_es) if content_es else ''
    content_de = re.sub(r'<h2>.*?</h2>', '', content_de) if content_de else ''
    
    # Create article objects for each language
    now_utc = datetime.now(timezone.utc)
    
    articles = []
    for lang, title, content in [
        ('fr', title_fr, content_fr),
        ('en', title_en, content_en),
        ('es', title_es, content_es),
        ('de', title_de, content_de)
    ]:
        article = {
            'id': f"{article_id}_{lang}",
            'title': title,
            'language': lang,
            'destination': destination,
            'category': 'conseils',
            'content': content,
            'author_name': author['name'],
            'author_email': author.get('email', ''),
            'author_bio': author.get('bio', ''),
            'author_avatar': author.get('avatar', ''),
            'images': [cloudinary_url],
            'status': 'published',
            'views_count': views,
            'activity_id': activity_id,
            'activity_title': activity_title,
            'is_auto_generated': True,
            'auto_generation_type': 'weekly_activity',
            'created_at': now_utc,
            'updated_at': now_utc,
            'published_at': now_utc
        }
        articles.append(article)
    
    return articles


def main():
    """Main function to generate weekly articles"""
    print("="*60)
    print("🤖 TTT Weekly Automated Blog Articles Generator")
    print(f"📅 {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("="*60)
    
    # Get top destination and activity
    print("\n📊 Fetching analytics data...")
    top_destination = get_top_destination(days=7)
    top_activity = get_top_activity(days=7)
    
    print(f"\n🏆 Top Destination: {top_destination['destination']} ({top_destination['views']} views)")
    print(f"🏆 Top Activity: {top_activity['activity_title']} in {top_activity['destination']} ({top_activity['views']} views)")
    
    # Get 2 random authors
    print("\n👥 Selecting random authors...")
    authors = get_random_authors(count=2)
    if len(authors) < 2:
        print("❌ Not enough authors in database")
        return
    
    author_destination = authors[0]
    author_activity = authors[1]
    print(f"   📝 Destination article by: {author_destination['name']}")
    print(f"   📝 Activity article by: {author_activity['name']}")
    
    # Generate Article 1: Destination
    destination_articles = generate_destination_article(
        top_destination['destination'],
        top_destination['views'],
        author_destination
    )
    
    if destination_articles:
        for article in destination_articles:
            blog_posts.insert_one(article)
        print(f"✅ Destination article generated in 4 languages ({len(destination_articles)} articles)")
    else:
        print("❌ Failed to generate destination article")
    
    # Generate Article 2: Activity
    activity_articles = generate_activity_article(
        top_activity['activity_id'],
        top_activity['activity_title'],
        top_activity['destination'],
        top_activity['views'],
        author_activity
    )
    
    if activity_articles:
        for article in activity_articles:
            blog_posts.insert_one(article)
        print(f"✅ Activity article generated in 4 languages ({len(activity_articles)} articles)")
    else:
        print("❌ Failed to generate activity article")
    
    total_generated = (len(destination_articles) if destination_articles else 0) + (len(activity_articles) if activity_articles else 0)
    print(f"\n🎉 Weekly generation complete! {total_generated} articles added to blog.")
    print("="*60)


if __name__ == '__main__':
    main()
