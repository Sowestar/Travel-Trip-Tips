"""
Weekly Article Generation Service for TTT Blog
"""
import os
import random
import uuid
import requests
import re
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv
from services.seoMetaGenerator import generate_meta_description

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')
UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY')
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUD_NAME')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']
blog_authors = db['blog_authors']
analytics_collection = db['analytics']


def get_week_id():
    """Generate unique week identifier (YYYY-Www format, e.g., '2024-W52')"""
    now = datetime.now(timezone.utc)
    week_num = now.isocalendar()[1]
    year = now.year
    return f"{year}-W{week_num:02d}"

def check_duplicate_article(destination=None, activity_id=None, article_type='destination'):
    """
    Check if an article with the same destination/activity already exists for current week
    
    Args:
        destination: Destination name (for destination articles)
        activity_id: Activity ID (for activity articles)
        article_type: 'destination' or 'activity'
    
    Returns:
        bool: True if duplicate exists, False otherwise
    """
    week_id = get_week_id()
    
    # Check by week_id and type first (most specific)
    query = {
        'is_auto_generated': True,
        'auto_generation_type': f'weekly_{article_type}',
        'week_id': week_id
    }
    
    # Add specific identifier
    if article_type == 'destination' and destination:
        query['destination'] = destination
    elif article_type == 'activity' and activity_id:
        query['activity_id'] = activity_id
    
    existing = db['blog_posts'].find_one(query)
    
    if existing:
        print(f"⚠️ Duplicate detected: {article_type} article for week {week_id} already exists")
        return True
    
    # Additional check: similar title in last 14 days to catch edge cases
    fourteen_days_ago = datetime.now(timezone.utc) - timedelta(days=14)
    
    if article_type == 'destination' and destination:
        recent_similar = db['blog_posts'].find_one({
            'destination': destination,
            'auto_generation_type': 'weekly_destination',
            'created_at': {'$gte': fourteen_days_ago}
        })
        if recent_similar:
            print(f"⚠️ Similar destination article found in last 14 days: {destination}")
            return True
    
    elif article_type == 'activity' and activity_id:
        recent_similar = db['blog_posts'].find_one({
            'activity_id': activity_id,
            'auto_generation_type': 'weekly_activity',
            'created_at': {'$gte': fourteen_days_ago}
        })
        if recent_similar:
            print(f"⚠️ Similar activity article found in last 14 days: {activity_id}")
            return True
    
    return False

def get_top_destination(days=7):
    """Get the most viewed destination"""
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    pipeline = [
        {'$match': {'type': 'destination_view', 'timestamp': {'$gte': cutoff_date}}},
        {'$group': {'_id': '$destination', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': 1}
    ]
    
    result = list(analytics_collection.aggregate(pipeline))
    
    if result:
        return {'destination': result[0]['_id'], 'views': result[0]['count']}
    else:
        popular = ['Paris, France', 'Rome, Italy', 'Barcelona, Spain']
        return {'destination': random.choice(popular), 'views': random.randint(50, 200)}


def get_top_activity(days=7):
    """Get the most viewed activity"""
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    pipeline = [
        {'$match': {'type': 'activity_view', 'timestamp': {'$gte': cutoff_date}}},
        {'$group': {
            '_id': {
                'activity_id': '$activity_id',
                'activity_title': '$activity_title',
                'destination': '$destination'
            },
            'count': {'$sum': 1}
        }},
        {'$sort': {'count': -1}},
        {'$limit': 1}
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
        activities = [
            {'title': 'Visite guidée du Louvre', 'destination': 'Paris, France'},
            {'title': 'Tour du Colisée', 'destination': 'Rome, Italy'},
        ]
        activity = random.choice(activities)
        return {
            'activity_id': str(uuid.uuid4()),
            'activity_title': activity['title'],
            'destination': activity['destination'],
            'views': random.randint(30, 150)
        }


def get_random_authors(count=2):
    """Get random authors"""
    authors = list(blog_authors.aggregate([{'$sample': {'size': count}}]))
    return authors


async def generate_with_llm(prompt, language='fr'):
    """Generate content using Emergent LLM"""
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY')
        if not EMERGENT_LLM_KEY:
            print("❌ No EMERGENT_LLM_KEY found")
            return None
        
        system_msg = f'Tu es un rédacteur de blog de voyage expert. Réponds uniquement en HTML propre sans balises ```html. Langue: {language}'
        
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"weekly_gen_{datetime.now().timestamp()}",
            system_message=system_msg
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(text=prompt)
        
        # Await the async function
        response = await chat.send_message(user_message)
        
        content = str(response)
        content = content.replace('```html', '').replace('```', '').strip()
        return content
    except Exception as e:
        print(f"❌ LLM Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def fetch_intelligent_image(query, activity_type=None):
    """Fetch relevant image using the intelligent image system"""
    try:
        print(f"🧠 Using intelligent image system for: {query}")
        
        # Import the ultimate image relevance system
        from ultimate_image_relevance_system import UltimateImageRelevanceSystem
        
        # Initialize the system
        image_system = UltimateImageRelevanceSystem()
        
        # Get the best image
        result = image_system.select_best_image(
            activity_name=query,
            destination_context=query,
            activity_type=activity_type or 'cultural',
            max_results=1
        )
        
        if result and 'url' in result:
            print(f"✅ Intelligent image found: {result['url']}")
            return result['url']
        else:
            print("⚠️ Intelligent system returned no result, falling back")
            return fetch_unsplash_fallback(query)
            
    except Exception as e:
        print(f"⚠️ Intelligent image system error: {str(e)}, using fallback")
        return fetch_unsplash_fallback(query)


def fetch_unsplash_fallback(query):
    """Fallback: Fetch image from Unsplash"""
    if not UNSPLASH_ACCESS_KEY:
        return f"https://source.unsplash.com/800x600/?{query.replace(' ', ',')}"
    
    try:
        response = requests.get(
            'https://api.unsplash.com/search/photos',
            params={'query': query, 'per_page': 1, 'orientation': 'landscape'},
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
        print(f"⚠️ Unsplash error: {str(e)}")
        return f"https://source.unsplash.com/800x600/?{query.replace(' ', ',')}"


async def translate_article(title, content, target_language):
    """Translate article"""
    prompt = f"""Traduis cet article de blog en {target_language}.
Retourne UNIQUEMENT le HTML traduit, sans balises ```html.

TITRE: {title}

CONTENU:
{content}

Format de réponse:
<h2>[Titre traduit]</h2>
[Contenu HTML traduit]
"""
    return await generate_with_llm(prompt, target_language)


async def generate_destination_article(destination, views, author):
    """Generate destination article in 4 languages"""
    print(f"\n📍 Generating destination article for: {destination}")
    
    # Check for duplicates first
    if check_duplicate_article(destination=destination, article_type='destination'):
        print(f"⚠️ Skipping duplicate destination article for: {destination}")
        return None
    
    title_fr = f"Mon séjour inoubliable à {destination}"
    
    prompt_fr = f"""Tu es un voyageur passionné qui vient de rentrer d'un voyage à {destination}. Rédige un article de blog personnel de 500-700 mots racontant ton expérience.

TITRE: {title_fr}

STRUCTURE NARRATIVE (en HTML propre, sans ```html):
- Introduction: Raconte ton arrivée et ta première impression (anecdote personnelle)
- Expériences marquantes: Décris 2-3 moments forts de ton voyage (première personne "j'ai", "je suis allé(e)")
- Découvertes culinaires: Parle des plats que tu as goûtés et aimés
- Rencontres locales: Mentionne une interaction avec des habitants
- Conseils pratiques: Partage tes astuces (meilleure période, budget réaliste ~80-100€/jour, transport)
- Conclusion émotionnelle: Exprime ce que ce voyage t'a apporté

RÈGLES STRICTES:
- JAMAIS mentionner "TTT" ou toute référence à une plateforme/service
- Écrire à la première personne ("je", "mon", "ma")
- Ton authentique et personnel, comme un récit de voyage
- Inclure des détails sensoriels (couleurs, odeurs, sons, saveurs)
- Être chaleureux et inspirant, sans être commercial

FORMAT: HTML propre avec <h3>, <p>, <ul>/<li>, <strong>."""
    
    content_fr = await generate_with_llm(prompt_fr, 'fr')
    if not content_fr:
        return None
    
    # Fetch image using intelligent system
    print("🖼️  Fetching intelligent image...")
    image_url = fetch_intelligent_image(destination.replace(',', ' '), activity_type='destination')
    
    article_id = str(uuid.uuid4())
    
    # Translations
    print("🌍 Translating...")
    content_en = await translate_article(title_fr, content_fr, 'English')
    content_es = await translate_article(title_fr, content_fr, 'Spanish')
    content_de = await translate_article(title_fr, content_fr, 'German')
    
    # Extract titles
    title_en = re.search(r'<h2>(.*?)</h2>', content_en).group(1) if content_en and '<h2>' in content_en else f"My unforgettable stay in {destination}"
    title_es = re.search(r'<h2>(.*?)</h2>', content_es).group(1) if content_es and '<h2>' in content_es else f"Mi estancia inolvidable en {destination}"
    title_de = re.search(r'<h2>(.*?)</h2>', content_de).group(1) if content_de and '<h2>' in content_de else f"Mein unvergesslicher Aufenthalt in {destination}"
    
    # Clean content
    content_en = re.sub(r'<h2>.*?</h2>', '', content_en) if content_en else ''
    content_es = re.sub(r'<h2>.*?</h2>', '', content_es) if content_es else ''
    content_de = re.sub(r'<h2>.*?</h2>', '', content_de) if content_de else ''
    
    now_utc = datetime.now(timezone.utc)
    
    articles = []
    for lang, title, content in [
        ('fr', title_fr, content_fr),
        ('en', title_en, content_en),
        ('es', title_es, content_es),
        ('de', title_de, content_de)
    ]:
        # Generate SEO meta description
        print(f"🔍 Generating meta description for {lang}...")
        meta_description = await generate_meta_description(title, content, lang)
        
        article = {
            'id': f"{article_id}_{lang}",
            'title': title,
            'language': lang,
            'destination': destination,
            'category': 'destinations',
            'content': content,
            'author_name': author['name'],
            'author_email': author.get('email', ''),
            'images': [image_url],
            'meta_description': meta_description,
            'status': 'published',
            'views_count': views,
            'is_auto_generated': True,
            'auto_generation_type': 'weekly_destination',
            'week_id': get_week_id(),
            'created_at': now_utc,
            'updated_at': now_utc
        }
        articles.append(article)
    
    return articles


async def generate_activity_article(activity_id, activity_title, destination, views, author):
    """Generate activity article in 4 languages"""
    print(f"\n🎢 Generating activity article for: {activity_title}")
    
    # Check for duplicates first
    if check_duplicate_article(activity_id=activity_id, article_type='activity'):
        print(f"⚠️ Skipping duplicate activity article for: {activity_title}")
        return None
    
    title_fr = f"{activity_title} : mon expérience authentique à {destination}"
    
    prompt_fr = f"""Tu es un voyageur qui a vécu l'expérience "{activity_title}" à {destination}. Rédige un article de blog personnel de 500-700 mots racontant cette expérience.

TITRE: {title_fr}

STRUCTURE NARRATIVE (en HTML propre, sans ```html):
- Introduction: Raconte pourquoi tu as choisi cette activité et tes attentes
- Le déroulement: Décris ton expérience étape par étape (première personne "j'ai vécu", "j'ai ressenti")
- Moments marquants: Partage 2-3 instants mémorables ou surprenants
- Aspects pratiques: Donne des infos concrètes (durée, prix approximatif, comment réserver, meilleur moment)
- Ce que j'aurais aimé savoir: Conseils personnels pour mieux profiter de l'activité
- Conclusion personnelle: Explique ce que cette expérience t'a apporté

RÈGLES STRICTES:
- JAMAIS mentionner "TTT" ou toute référence à une plateforme/service
- Écrire à la première personne ("je", "mon", "ma", "j'ai")
- Ton authentique et enthousiaste, comme un récit d'expérience
- Inclure des émotions et sensations vécues
- Être honnête (mentionner un petit point négatif si pertinent)
- PAS de témoignages inventés d'autres personnes
- Conclure naturellement, sans appel commercial

FORMAT: HTML propre avec <h3>, <p>, <ul>/<li>, <strong>."""
    
    content_fr = await generate_with_llm(prompt_fr, 'fr')
    if not content_fr:
        return None
    
    print("🖼️  Fetching intelligent image...")
    image_url = fetch_intelligent_image(f"{activity_title} {destination}".replace(',', ' '), activity_type='activity')
    
    article_id = str(uuid.uuid4())
    
    print("🌍 Translating...")
    content_en = await translate_article(title_fr, content_fr, 'English')
    content_es = await translate_article(title_fr, content_fr, 'Spanish')
    content_de = await translate_article(title_fr, content_fr, 'German')
    
    title_en = re.search(r'<h2>(.*?)</h2>', content_en).group(1) if content_en and '<h2>' in content_en else f"{activity_title}: my authentic experience in {destination}"
    title_es = re.search(r'<h2>(.*?)</h2>', content_es).group(1) if content_es and '<h2>' in content_es else f"{activity_title}: mi experiencia auténtica en {destination}"
    title_de = re.search(r'<h2>(.*?)</h2>', content_de).group(1) if content_de and '<h2>' in content_de else f"{activity_title}: meine authentische Erfahrung in {destination}"
    
    content_en = re.sub(r'<h2>.*?</h2>', '', content_en) if content_en else ''
    content_es = re.sub(r'<h2>.*?</h2>', '', content_es) if content_es else ''
    content_de = re.sub(r'<h2>.*?</h2>', '', content_de) if content_de else ''
    
    now_utc = datetime.now(timezone.utc)
    
    articles = []
    for lang, title, content in [
        ('fr', title_fr, content_fr),
        ('en', title_en, content_en),
        ('es', title_es, content_es),
        ('de', title_de, content_de)
    ]:
        # Generate SEO meta description
        print(f"🔍 Generating meta description for {lang}...")
        meta_description = await generate_meta_description(title, content, lang)
        
        article = {
            'id': f"{article_id}_{lang}",
            'title': title,
            'language': lang,
            'destination': destination,
            'category': 'conseils',
            'content': content,
            'author_name': author['name'],
            'author_email': author.get('email', ''),
            'images': [image_url],
            'meta_description': meta_description,
            'status': 'published',
            'views_count': views,
            'activity_id': activity_id,
            'activity_title': activity_title,
            'is_auto_generated': True,
            'auto_generation_type': 'weekly_activity',
            'week_id': get_week_id(),
            'created_at': now_utc,
            'updated_at': now_utc
        }
        articles.append(article)
    
    return articles
