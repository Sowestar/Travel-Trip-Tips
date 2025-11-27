#!/usr/bin/env python3
"""
TTT Blog - SEO Article Generator
Generates 50 SEO-optimized articles in FR with automatic translations to EN/ES/DE
"""

import os
import sys
import random
import asyncio
import aiohttp
import json
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv
from slugify import slugify
import cloudinary
import cloudinary.uploader
from emergentintegrations.llm.chat import LlmChat, UserMessage

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']
authors_collection = db['blog_authors']

# Cloudinary configuration
cloudinary.config(
    cloud_name=os.getenv('CLOUD_NAME'),
    api_key=os.getenv('CLOUDINARY_API_KEY'),
    api_secret=os.getenv('CLOUDINARY_API_SECRET')
)

# Unsplash API
UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY')

# Emergent LLM Key
EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY')

# 50 SEO-optimized article ideas
ARTICLE_IDEAS = [
    # Destinations Inspirantes (10)
    {"title": "10 destinations de rêve à découvrir avant 2026", "category": "destinations", "keywords": ["destinations 2026", "voyage inspiration", "lieux à visiter"], "search_query": "dream travel destinations"},
    {"title": "Lisbonne ou Porto : le guide TTT pour choisir ta prochaine escapade au Portugal", "category": "destinations", "keywords": ["Portugal", "Lisbonne vs Porto", "guide voyage"], "search_query": "lisbon portugal travel"},
    {"title": "Les plus belles villes d'Europe à visiter sans voiture", "category": "destinations", "keywords": ["villes piétonnes", "Europe sans voiture", "voyage éco"], "search_query": "european cities walking"},
    {"title": "Voyager au Japon : les 7 expériences à ne pas manquer à Tokyo", "category": "destinations", "keywords": ["Tokyo voyage", "Japon itinéraire", "expériences Tokyo"], "search_query": "tokyo japan skyline"},
    {"title": "Bali autrement : lieux secrets et traditions locales", "category": "destinations", "keywords": ["Bali hors sentiers", "Bali authentique", "traditions bali"], "search_query": "bali temple indonesia"},
    {"title": "Road trip en Italie : itinéraire parfait de Rome à la côte amalfitaine", "category": "destinations", "keywords": ["road trip Italie", "côte amalfitaine", "itinéraire Rome"], "search_query": "amalfi coast italy"},
    {"title": "Maroc : entre désert et médina, le guide complet du voyage sensoriel", "category": "destinations", "keywords": ["Maroc guide", "désert Sahara", "médinas Maroc"], "search_query": "morocco desert sahara"},
    {"title": "Les capitales européennes les plus abordables pour un long week-end", "category": "destinations", "keywords": ["capitales pas chères", "week-end budget", "Europe économique"], "search_query": "european city budget travel"},
    {"title": "Islande : comment explorer les merveilles naturelles sans se ruiner", "category": "destinations", "keywords": ["Islande budget", "aurores boréales", "cascades Islande"], "search_query": "iceland waterfall landscape"},
    {"title": "Thaïlande hors des sentiers battus : plages secrètes et temples oubliés", "category": "destinations", "keywords": ["Thaïlande authentique", "plages secrètes", "temples Thaïlande"], "search_query": "thailand beach temple"},
    
    # Gastronomie & Cultures Locales (10)
    {"title": "10 spécialités locales à goûter au moins une fois dans sa vie", "category": "gastronomie", "keywords": ["spécialités monde", "cuisine locale", "gastronomie voyage"], "search_query": "local food market"},
    {"title": "Où manger comme un local à Bangkok : la street food incontournable", "category": "gastronomie", "keywords": ["Bangkok street food", "manger local Bangkok", "cuisine thaï"], "search_query": "bangkok street food"},
    {"title": "Les meilleurs marchés du monde selon TTT", "category": "gastronomie", "keywords": ["marchés monde", "marchés locaux", "food markets"], "search_query": "colorful market food"},
    {"title": "Vin, tapas et flamenco : week-end épicurien à Séville", "category": "gastronomie", "keywords": ["Séville gastronomie", "tapas Espagne", "week-end Séville"], "search_query": "seville tapas spain"},
    {"title": "Kyoto : le rituel du thé et l'art culinaire japonais", "category": "gastronomie", "keywords": ["cérémonie thé Kyoto", "cuisine Kyoto", "gastronomie japonaise"], "search_query": "kyoto tea ceremony"},
    {"title": "Paris gourmand : les adresses secrètes loin des touristes", "category": "gastronomie", "keywords": ["Paris restaurants", "manger Paris local", "adresses secrètes Paris"], "search_query": "paris cafe croissant"},
    {"title": "Croatie : cuisine méditerranéenne et produits de la mer", "category": "gastronomie", "keywords": ["Croatie gastronomie", "cuisine dalmate", "fruits mer Croatie"], "search_query": "croatian seafood mediterranean"},
    {"title": "Les traditions culinaires de Noël autour du monde", "category": "gastronomie", "keywords": ["Noël monde", "traditions culinaires", "repas Noël"], "search_query": "christmas dinner traditions"},
    {"title": "Comment trouver les restaurants authentiques en voyage", "category": "gastronomie", "keywords": ["restaurants authentiques", "éviter pièges touristes", "manger local"], "search_query": "authentic restaurant local"},
    {"title": "5 cours de cuisine locale pour une expérience inoubliable", "category": "gastronomie", "keywords": ["cours cuisine voyage", "cooking class", "apprendre cuisine locale"], "search_query": "cooking class travel"},
    
    # Aventure & Nature (10)
    {"title": "Les 10 plus beaux treks d'Europe à faire avant 40 ans", "category": "aventure", "keywords": ["treks Europe", "randonnée Europe", "hiking destinations"], "search_query": "mountain hiking trek"},
    {"title": "Voyager éco-responsable : comment réduire son empreinte carbone", "category": "aventure", "keywords": ["voyage éco-responsable", "tourisme durable", "empreinte carbone"], "search_query": "sustainable travel nature"},
    {"title": "Les plus beaux parcs naturels d'Amérique du Sud", "category": "aventure", "keywords": ["parcs Amérique Sud", "nature Patagonie", "Torres del Paine"], "search_query": "patagonia national park"},
    {"title": "Observation des aurores boréales : guide TTT complet", "category": "aventure", "keywords": ["aurores boréales", "voir aurores", "voyage Norvège"], "search_query": "northern lights aurora"},
    {"title": "Surf, plongée, escalade : les spots d'aventure à couper le souffle", "category": "aventure", "keywords": ["sports aventure", "spots surf", "destinations plongée"], "search_query": "surfing ocean waves"},
    {"title": "Safari en Afrique : conseils pratiques et éthiques", "category": "aventure", "keywords": ["safari Afrique", "safari éthique", "voir animaux Afrique"], "search_query": "african safari wildlife"},
    {"title": "Les meilleurs itinéraires vélo d'Europe", "category": "aventure", "keywords": ["vélo Europe", "cyclotourisme", "eurovelo"], "search_query": "cycling bike europe"},
    {"title": "Comment bien préparer une randonnée à l'étranger", "category": "aventure", "keywords": ["préparer randonnée", "trekking conseils", "équipement rando"], "search_query": "hiking backpack mountains"},
    {"title": "Road trip nature : top 5 des routes panoramiques à travers le monde", "category": "aventure", "keywords": ["routes panoramiques", "road trip nature", "scenic drives"], "search_query": "scenic mountain road"},
    {"title": "Voyager léger : la checklist du baroudeur minimaliste", "category": "aventure", "keywords": ["voyager léger", "backpacking checklist", "minimalisme voyage"], "search_query": "minimalist backpack travel"},
    
    # Conseils TTT Intelligents (10)
    {"title": "12 astuces de voyage que seuls les habitués connaissent", "category": "conseils", "keywords": ["astuces voyage", "conseils voyageurs", "travel hacks"], "search_query": "travel planning tips"},
    {"title": "Comment planifier un voyage parfait avec l'IA TTT", "category": "conseils", "keywords": ["planifier voyage IA", "TTT intelligence", "voyage sur mesure"], "search_query": "travel planning digital"},
    {"title": "Éviter les arnaques touristiques : les réflexes à adopter", "category": "conseils", "keywords": ["arnaques touristes", "éviter pièges", "sécurité voyage"], "search_query": "tourist scam warning"},
    {"title": "Le top des applications indispensables en voyage", "category": "conseils", "keywords": ["apps voyage", "applications voyageurs", "tech travel"], "search_query": "mobile phone travel apps"},
    {"title": "Comment économiser sur les billets d'avion", "category": "conseils", "keywords": ["billets avion pas cher", "économiser vol", "réserver vols"], "search_query": "airplane tickets booking"},
    {"title": "Voyager connecté : cartes, traducteurs et données mobiles à petit prix", "category": "conseils", "keywords": ["internet voyage", "carte SIM étranger", "wifi voyage"], "search_query": "mobile connectivity travel"},
    {"title": "Gérer la météo et les saisons avant de partir : méthode TTT", "category": "conseils", "keywords": ["météo voyage", "meilleures saisons", "quand partir"], "search_query": "weather travel planning"},
    {"title": "10 erreurs courantes à éviter en voyage à l'étranger", "category": "conseils", "keywords": ["erreurs voyage", "conseils débutants", "éviter problèmes"], "search_query": "travel mistakes avoid"},
    {"title": "Assurance voyage, santé et sécurité : le guide complet", "category": "conseils", "keywords": ["assurance voyage", "santé voyage", "sécurité étranger"], "search_query": "travel insurance health"},
    {"title": "Comment choisir le bon logement selon son profil de voyageur", "category": "conseils", "keywords": ["hébergement voyage", "choisir logement", "hôtel airbnb"], "search_query": "hotel booking accommodation"},
    
    # Voyager Autrement (10)
    {"title": "Le slow travel : voyager moins, mais mieux", "category": "voyager-autrement", "keywords": ["slow travel", "voyage lent", "tourisme doux"], "search_query": "slow travel peaceful"},
    {"title": "Destinations idéales pour digital nomads en 2026", "category": "voyager-autrement", "keywords": ["digital nomad", "remote work travel", "coworking monde"], "search_query": "digital nomad laptop cafe"},
    {"title": "Voyager en famille : top 10 des destinations kids-friendly", "category": "voyager-autrement", "keywords": ["voyage famille", "destinations enfants", "kids friendly"], "search_query": "family travel children"},
    {"title": "Yoga, spa et détente : les meilleurs retraites bien-être du monde", "category": "voyager-autrement", "keywords": ["retraites yoga", "spa bien-être", "voyage détente"], "search_query": "yoga retreat wellness"},
    {"title": "Tourisme solidaire : voyager utile et responsable", "category": "voyager-autrement", "keywords": ["tourisme solidaire", "voyage responsable", "volontariat"], "search_query": "volunteer community travel"},
    {"title": "Comment concilier travail à distance et aventure", "category": "voyager-autrement", "keywords": ["télétravail voyage", "remote work", "work life balance"], "search_query": "remote work beach laptop"},
    {"title": "7 destinations parfaites pour un voyage photo inoubliable", "category": "voyager-autrement", "keywords": ["voyage photo", "photographie voyage", "destinations Instagram"], "search_query": "photography travel camera"},
    {"title": "Voyager seule : 10 pays sûrs et inspirants pour femmes solo", "category": "voyager-autrement", "keywords": ["voyage solo femme", "femme seule sécurité", "solo travel women"], "search_query": "solo woman traveler"},
    {"title": "Découvrir le monde en van : le guide complet du road trip moderne", "category": "voyager-autrement", "keywords": ["vanlife", "road trip van", "van aménagé"], "search_query": "camper van road trip"},
    {"title": "Comment créer un itinéraire sur mesure avec TTT en 5 minutes", "category": "voyager-autrement", "keywords": ["itinéraire personnalisé", "planifier TTT", "voyage sur mesure"], "search_query": "travel itinerary planning"}
]

async def get_unsplash_image(search_query, article_title):
    """Fetch relevant image from Unsplash API with better search"""
    try:
        # Try multiple search strategies for better relevance
        search_queries = [
            search_query,  # Original query
            search_query.split()[0],  # First word only (e.g., "tokyo" from "tokyo japan skyline")
            ' '.join(search_query.split()[:2])  # First two words
        ]
        
        for query in search_queries:
            url = f"https://api.unsplash.com/search/photos"
            params = {
                'query': query,
                'per_page': 10,  # Get more results to choose from
                'orientation': 'landscape',
                'content_filter': 'high',  # High quality only
                'client_id': UNSPLASH_ACCESS_KEY
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('results') and len(data['results']) > 0:
                            # Get a random image from top 5 results for variety
                            top_results = data['results'][:5]
                            photo = random.choice(top_results)
                            
                            print(f"   🖼️ Image found: '{photo['description'] or photo['alt_description'] or query}'")
                            
                            return {
                                'url': photo['urls']['regular'],
                                'download_url': photo['urls']['raw'],
                                'photographer': photo['user']['name'],
                                'photographer_url': photo['user']['links']['html'],
                                'unsplash_id': photo['id']
                            }
        
        # If no image found with any query, use a fallback
        print(f"   ⚠️ No relevant image found for '{search_query}'")
        return None
    except Exception as e:
        print(f"   ⚠️ Unsplash error: {e}")
        return None

async def upload_to_cloudinary(image_url, article_slug):
    """Upload image to Cloudinary"""
    try:
        result = cloudinary.uploader.upload(
            image_url,
            folder='blog_uploads',
            public_id=f'voyage-{article_slug}',
            resource_type='image',
            overwrite=True
        )
        return result['secure_url']
    except Exception as e:
        print(f"   ⚠️ Cloudinary upload error: {e}")
        return image_url  # Fallback to direct Unsplash URL

async def generate_article_content(idea, author):
    """Generate article content using Emergent LLM"""
    
    # Extract number from title if present (e.g., "10 destinations" -> 10)
    import re
    number_match = re.search(r'\b(\d+)\b', idea['title'])
    number_requirement = f"\n⚠️ IMPORTANT : Le titre mentionne '{number_match.group(1)}' éléments. Tu DOIS en présenter EXACTEMENT {number_match.group(1)} dans ton article." if number_match else ""
    
    prompt = f"""Tu es {author['name']}, {author['bio']}
Ton style d'écriture est : {author['style']}

Écris un article de blog personnel de 450-550 mots sur le sujet suivant :
Titre : "{idea['title']}"
Catégorie : {idea['category']}{number_requirement}

RÈGLES STRICTES :
- Écris à la 1ère personne ("je", "mes", "mon") comme un récit personnel
- Raconte des moments vécus, anecdotes, découvertes personnelles
- Si le titre annonce un nombre (ex: "10 destinations"), présente EXACTEMENT ce nombre dans ton contenu
- Évite tout langage marketing ou promotionnel
- Pas de références à des marques ou services commerciaux

Structure OBLIGATOIRE :
1. **Introduction personnelle** (pourquoi ce voyage/sujet t'a marqué)
2. **3-4 sous-sections H2** développant le sujet (si nombre dans titre : liste-les avec numéros)
3. **💡 Mon conseil perso** (conseil unique basé sur ton vécu)
4. **Conclusion** (ressenti final, invitation naturelle à découvrir)

Ton : {author['tone']}, authentique, comme un ami qui raconte son voyage
Mots-clés à intégrer : {', '.join(idea['keywords'][:3])}

FORMAT DE SORTIE OBLIGATOIRE - HTML PROPRE :
- Utilise des balises HTML simples : <p>, <h2>, <ul>, <li>, <strong>, <em>
- PAS de Markdown (pas de ###, **, -, `, etc.)
- PAS de balises ```html ou ``` ou code blocks
- PAS de titre H1 (il sera ajouté séparément)
- Commence DIRECTEMENT par <p>Ton introduction...</p>
- Les sous-titres doivent être <h2>Titre de section</h2>
- Le conseil perso : <div class="conseil-perso"><strong>💡 Mon conseil perso :</strong> Ton conseil</div>

EXEMPLE DE FORMAT ATTENDU :
<p>Mon introduction captivante qui raconte mon expérience...</p>

<h2>Première découverte</h2>
<p>Description de cette découverte...</p>

<h2>Deuxième aspect</h2>
<p>Développement...</p>

<div class="conseil-perso"><strong>💡 Mon conseil perso :</strong> Mon conseil basé sur mon expérience.</div>

<p>Ma conclusion personnelle...</p>

Génère UNIQUEMENT le contenu HTML, sans balises <html>, <head>, <body> ou commentaires."""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"article-gen-{random.randint(1000, 9999)}",
            system_message="Tu es un rédacteur expert en contenus de voyage SEO."
        ).with_model("openai", "gpt-4o")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        return response.strip() if response else None
    except Exception as e:
        print(f"   ❌ LLM generation error: {e}")
        return None

async def translate_content(text, target_lang):
    """Translate content to target language"""
    
    lang_names = {'en': 'English', 'es': 'Spanish', 'de': 'German'}
    
    prompt = f"""Translate the following French HTML blog article to {lang_names[target_lang]}.

CRITICAL RULES:
- Preserve ALL HTML tags exactly as they are: <p>, <h2>, <div>, <strong>, etc.
- Translate ONLY the text content between tags
- Do NOT add ```html or ``` or any code block markers
- Do NOT add any comments or explanations
- Start directly with the HTML content
- Keep the same structure and formatting
- Keep "💡 Mon conseil perso" as "💡 My personal tip" (en), "💡 Mi consejo personal" (es), "💡 Mein persönlicher Tipp" (de)

French HTML content:
{text}

{lang_names[target_lang]} translation (HTML only, no markers):"""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"translate-{target_lang}-{random.randint(1000, 9999)}",
            system_message="Tu es un traducteur expert spécialisé dans le contenu de voyage."
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        return response.strip() if response else None
    except Exception as e:
        print(f"   ⚠️ Translation error ({target_lang}): {e}")
        return None

def generate_meta_seo(title, content_preview, keywords):
    """Generate SEO meta tags"""
    
    # Meta title (max 60 chars)
    meta_title = title[:57] + "..." if len(title) > 60 else title
    
    # Meta description (150-160 chars)
    preview = content_preview.replace('\n', ' ')[:150]
    meta_description = preview + "..." if len(preview) >= 150 else preview
    
    return {
        'meta_title': meta_title,
        'meta_description': meta_description,
        'keywords': keywords,
        'og_title': title,
        'og_description': meta_description,
        'twitter_card': 'summary_large_image'
    }

def generate_schema_org(article_data):
    """Generate Schema.org BlogPosting JSON-LD"""
    
    return {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": article_data['title'],
        "image": article_data['image_url'],
        "author": {
            "@type": "Person",
            "name": article_data['author_name']
        },
        "publisher": {
            "@type": "Organization",
            "name": "Travel Trip & Tips",
            "logo": {
                "@type": "ImageObject",
                "url": "https://travel-load-enhance.preview.emergentagent.com/logo.png"
            }
        },
        "datePublished": article_data['created_at'].isoformat(),
        "dateModified": article_data['updated_at'].isoformat(),
        "description": article_data['meta']['meta_description'],
        "keywords": ', '.join(article_data['meta']['keywords'])
    }

# Track used dates to ensure uniqueness
_used_dates = set()

def random_date_in_2025():
    """Generate random UNIQUE date between Jan 1, 2025 and Dec 31, 2025"""
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    end = datetime(2025, 12, 31, tzinfo=timezone.utc)
    delta = end - start
    
    # Try up to 100 times to find a unique date
    for _ in range(100):
        random_days = random.randint(0, delta.days)
        random_hours = random.randint(8, 20)  # Between 8am and 8pm
        random_minutes = random.randint(0, 59)
        
        date_candidate = start + timedelta(days=random_days, hours=random_hours, minutes=random_minutes)
        date_key = date_candidate.date().isoformat()
        
        if date_key not in _used_dates:
            _used_dates.add(date_key)
            return date_candidate
    
    # Fallback if all dates somehow used (unlikely with 365 days for 50 articles)
    return datetime.now(timezone.utc)

async def generate_single_article(idea, author, index, total):
    """Generate one complete article with all languages"""
    
    print(f"\n{'='*70}")
    print(f"📝 Article {index}/{total}: {idea['title']}")
    print(f"   👤 Auteur: {author['name']} ({author['avatar_emoji']})")
    print(f"   📂 Catégorie: {idea['category']}")
    
    # Generate slug
    slug = slugify(idea['title'])
    article_id = f"{slug}-{random.randint(1000, 9999)}"
    
    # 1. Generate French content
    print(f"   🇫🇷 Generating French content...")
    fr_content = await generate_article_content(idea, author)
    if not fr_content:
        print(f"   ❌ Failed to generate content")
        return False
    
    # 2. Get 1-3 Unsplash images
    print(f"   🖼️ Fetching 1-3 images from Unsplash...")
    num_images = random.randint(1, 3)  # Random between 1 and 3 images
    images_data = []
    images_urls = []
    
    # Get multiple images with slight query variations
    search_variants = [
        idea['search_query'],
        idea['search_query'].split()[0],  # First word
        f"{idea['category']} travel"
    ]
    
    for i in range(num_images):
        query = search_variants[i % len(search_variants)]
        image_data = await get_unsplash_image(query, idea['title'])
        if image_data:
            # Upload to Cloudinary
            cloudinary_url = await upload_to_cloudinary(image_data['url'], f"{slug}-{i+1}")
            images_urls.append(cloudinary_url)
            images_data.append({
                'url': cloudinary_url,
                'alt': f"{idea['title']} - Photo {i+1}",
                'photographer': image_data['photographer'],
                'unsplash_id': image_data['unsplash_id']
            })
            print(f"   ✅ Image {i+1}/{num_images} uploaded")
    
    # Fallback if no images found
    if not images_urls:
        print(f"   ⚠️ No images found, using fallback")
        images_urls = ["https://images.unsplash.com/photo-1488646953014-85cb44e25828"]
        images_data = [{'url': images_urls[0], 'alt': idea['title']}]
    
    # Primary image is the first one
    image_url = images_urls[0]
    
    # 4. Generate meta SEO
    content_preview = fr_content[:200]
    meta_seo = generate_meta_seo(idea['title'], content_preview, idea['keywords'])
    
    # 5. Generate random publication date in 2025
    pub_date = random_date_in_2025()
    
    # 6. Create base article
    article_base = {
        'id': article_id,
        'slug': slug,
        'title': idea['title'],
        'content': fr_content,
        'language': 'fr',
        'category': idea['category'],
        'destination': '',  # Can be extracted from content if needed
        'author_id': author['id'],
        'author_name': author['name'],
        'author_bio': author['bio'],
        'author_avatar': author['avatar_emoji'],
        'image_url': image_url,  # Primary image
        'images': images_urls,  # Array of all images (1-3)
        'images_data': images_data,  # Full image data with photographer credits
        'image_alt': idea['title'],
        'meta': meta_seo,
        'schema_org': {},  # Will be added after
        'status': 'published',
        'created_at': pub_date,
        'updated_at': pub_date,
        'views': 0,
        'likes': 0
    }
    
    # Add schema.org
    article_base['schema_org'] = generate_schema_org(article_base)
    
    # Save French version
    blog_posts.insert_one(article_base.copy())
    print(f"   ✅ French version saved")
    
    # 7. Generate and save translations
    for lang in ['en', 'es', 'de']:
        print(f"   🌍 Translating to {lang.upper()}...")
        translated_content = await translate_content(fr_content, lang)
        
        if translated_content:
            # Translate title
            title_prompt = f"Translate this title to {lang.upper()}: {idea['title']}"
            title_chat = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=f"title-{lang}-{random.randint(1000, 9999)}",
                system_message="Tu es un traducteur expert."
            ).with_model("openai", "gpt-4o-mini")
            title_message = UserMessage(text=title_prompt)
            title_response = await title_chat.send_message(title_message)
            translated_title = title_response.strip() if title_response else idea['title']
            
            # Create translated version
            translated_article = article_base.copy()
            translated_article['id'] = f"{article_id}-{lang}"
            translated_article['title'] = translated_title
            translated_article['content'] = translated_content
            translated_article['language'] = lang
            translated_article['meta'] = generate_meta_seo(translated_title, translated_content[:200], idea['keywords'])
            translated_article['schema_org'] = generate_schema_org(translated_article)
            
            blog_posts.insert_one(translated_article)
            print(f"   ✅ {lang.upper()} version saved")
        else:
            print(f"   ⚠️ {lang.upper()} translation skipped")
    
    # Update author article count
    authors_collection.update_one(
        {'id': author['id']},
        {'$inc': {'article_count': 1}}
    )
    
    print(f"   🎉 Article complete with 4 languages!")
    return True

async def generate_all_articles():
    """Generate all 50 articles (skip already generated)"""
    
    print("🚀 Starting generation of 50 SEO-optimized articles...")
    print(f"   Languages: FR (original) + EN/ES/DE (translations)")
    print(f"   Total articles to generate: 50 × 4 = 200 articles\n")
    
    # Check existing articles
    existing_fr = blog_posts.count_documents({'language': 'fr', 'status': 'published'})
    print(f"📊 Existing FR articles: {existing_fr}/50")
    
    if existing_fr >= 50:
        print("✅ All 50 articles already generated!")
        return
    
    print(f"🔄 Will generate {50 - existing_fr} remaining articles\n")
    
    # Get all authors
    authors = list(authors_collection.find())
    if not authors:
        print("❌ No authors found! Run init_blog_authors.py first")
        return
    
    # Get already generated article titles to skip them
    existing_titles = set()
    for article in blog_posts.find({'language': 'fr', 'status': 'published'}, {'title': 1}):
        existing_titles.add(article['title'])
    
    total = len(ARTICLE_IDEAS)
    success_count = 0
    skipped = 0
    
    for index, idea in enumerate(ARTICLE_IDEAS, 1):
        # Skip if already generated
        if idea['title'] in existing_titles:
            print(f"\n⏭️ Article {index}/{total}: {idea['title']} - ALREADY EXISTS, skipping")
            skipped += 1
            continue
        
        # Random author selection
        author = random.choice(authors)
        
        try:
            success = await generate_single_article(idea, author, index, total)
            if success:
                success_count += 1
                existing_titles.add(idea['title'])  # Add to set to avoid duplicates
        except Exception as e:
            print(f"   ❌ Error generating article: {e}")
            continue
    
    print(f"\n{'='*70}")
    print(f"🎉 Generation complete!")
    print(f"   ⏭️ Skipped (already exist): {skipped} articles")
    print(f"   ✅ Newly generated: {success_count}/{total - skipped} articles")
    print(f"   📊 Total in database: ~{(existing_fr + success_count) * 4} articles (with translations)")
    print(f"   🗄️ Collection: blog_posts")

if __name__ == '__main__':
    asyncio.run(generate_all_articles())
