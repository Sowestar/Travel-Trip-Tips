#!/usr/bin/env python3
"""
Initialize TTT Blog Authors Collection
Creates 20 author profiles with distinct styles and bios
"""

import os
import sys
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
authors_collection = db['blog_authors']

# 20 TTT Authors with complete profiles
AUTHORS = [
    {
        'id': 'claire-nomade',
        'name': 'Claire Nomade',
        'bio': '✈️ Voyageuse slow-life et passionnée de nature, Claire partage ses astuces pour explorer le monde sans se presser.',
        'style': 'apaisé, poétique, proche de la nature',
        'tone': 'calm',
        'avatar_emoji': '🌿',
        'specialty': ['nature', 'slow travel', 'bien-être'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'max-le-routard',
        'name': 'Max Le Routard',
        'bio': '🧳 Aventurier dans l\'âme, Max écrit ses articles entre deux bus, un trek et un café internet improbable.',
        'style': 'énergique, humoristique, narratif',
        'tone': 'energetic',
        'avatar_emoji': '🧭',
        'specialty': ['aventure', 'backpacking', 'récits'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'lea-culturia',
        'name': 'Léa Culturia',
        'bio': '🎭 Historienne et curieuse, Léa explore l\'âme des lieux à travers leur art, leur gastronomie et leurs traditions.',
        'style': 'érudit mais accessible, axé patrimoine',
        'tone': 'scholarly',
        'avatar_emoji': '☕',
        'specialty': ['culture', 'histoire', 'art'],
        'languages': ['fr', 'en', 'es'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'tom-digital',
        'name': 'Tom Digital',
        'bio': '🌐 Digital nomad, Tom allie travail à distance et exploration du monde connecté. Expert des outils tech en voyage.',
        'style': 'moderne, pratique, orienté apps et gadgets',
        'tone': 'practical',
        'avatar_emoji': '💻',
        'specialty': ['digital nomad', 'tech', 'remote work'],
        'languages': ['en', 'fr'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'sofia-gourmet',
        'name': 'Sofia Gourmet',
        'bio': '🍝 Épicurienne passionnée, Sofia découvre les cultures à travers leurs assiettes et les marchés locaux.',
        'style': 'gourmand, sensoriel, immersif',
        'tone': 'sensory',
        'avatar_emoji': '🍷',
        'specialty': ['gastronomie', 'food tours', 'marchés'],
        'languages': ['fr', 'en', 'es'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'hugo-explorer',
        'name': 'Hugo Explorer',
        'bio': '🏞️ Explorateur visuel, Hugo immortalise chaque voyage avec son appareil photo et un carnet de route.',
        'style': 'descriptif, cinématographique, contemplatif',
        'tone': 'visual',
        'avatar_emoji': '🌅',
        'specialty': ['photographie', 'nature', 'paysages'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'amina-globe',
        'name': 'Amina Globe',
        'bio': '💫 Citoyenne du monde, Amina écrit pour rapprocher les cultures et inspirer des voyages responsables.',
        'style': 'inclusif, inspirant, éthique',
        'tone': 'inspiring',
        'avatar_emoji': '🌍',
        'specialty': ['tourisme responsable', 'interculturalité', 'éthique'],
        'languages': ['fr', 'en', 'es', 'de'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'emma-zen',
        'name': 'Emma Zen',
        'bio': '🌸 Entre yoga, retraites et randonnées, Emma cherche la paix intérieure dans chaque destination.',
        'style': 'calme, spirituel, bien-être',
        'tone': 'zen',
        'avatar_emoji': '🧘',
        'specialty': ['bien-être', 'yoga', 'retraites'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'lucas-aventuro',
        'name': 'Lucas Aventuro',
        'bio': '🌋 Toujours prêt à se dépasser, Lucas teste les activités les plus folles aux quatre coins du monde.',
        'style': 'dynamique, plein d\'adrénaline',
        'tone': 'adrenaline',
        'avatar_emoji': '🏝️',
        'specialty': ['sports extrêmes', 'aventure', 'challenges'],
        'languages': ['fr', 'en', 'es'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'chloe-minimalia',
        'name': 'Chloé Minimalia',
        'bio': '🎒 Partisane du voyage léger, Chloé prouve qu\'on peut voir le monde avec un sac à dos et un grand sourire.',
        'style': 'simple, pratique, lifestyle',
        'tone': 'minimalist',
        'avatar_emoji': '✈️',
        'specialty': ['minimalisme', 'backpacking', 'budget'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'ines-culturo',
        'name': 'Inès Culturo',
        'bio': '🏛️ Architecte et amoureuse des musées, Inès dévoile les trésors artistiques cachés des grandes villes.',
        'style': 'élégant, informatif, précis',
        'tone': 'elegant',
        'avatar_emoji': '🎨',
        'specialty': ['architecture', 'musées', 'art urbain'],
        'languages': ['fr', 'en', 'es'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'youssef-safari',
        'name': 'Youssef Safari',
        'bio': '🦁 Guide de voyage en Afrique, Youssef partage ses récits d\'aventures et ses conseils d\'écotourisme.',
        'style': 'narratif, authentique, terrain',
        'tone': 'authentic',
        'avatar_emoji': '🐘',
        'specialty': ['Afrique', 'safari', 'écotourisme'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'julia-vanlife',
        'name': 'Julia Vanlife',
        'bio': '🛣️ Sur la route depuis 2 ans, Julia vit dans son van et raconte la liberté d\'un monde sans attache.',
        'style': 'inspirant, introspectif, bohème',
        'tone': 'bohemian',
        'avatar_emoji': '🚐',
        'specialty': ['vanlife', 'road trip', 'liberté'],
        'languages': ['en', 'fr'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'pablo-nomad',
        'name': 'Pablo Nomad',
        'bio': '📸 Photographe de rue et cinéphile, Pablo capture la beauté du quotidien à travers ses voyages.',
        'style': 'visuel, poétique, observateur',
        'tone': 'poetic',
        'avatar_emoji': '🎥',
        'specialty': ['photographie', 'street art', 'cinéma'],
        'languages': ['es', 'en', 'fr'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'naomi-storyteller',
        'name': 'Naomi Storyteller',
        'bio': '🧡 Rédactrice inspirée par les émotions du voyage, Naomi transforme chaque aventure en récit personnel.',
        'style': 'émotionnel, narratif, introspectif',
        'tone': 'emotional',
        'avatar_emoji': '🪶',
        'specialty': ['récits', 'émotions', 'storytelling'],
        'languages': ['en', 'fr'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'antoine-ecotrip',
        'name': 'Antoine EcoTrip',
        'bio': '🌱 Militant du tourisme durable, Antoine prône un voyage conscient, local et responsable.',
        'style': 'engagé, écologique, documenté',
        'tone': 'engaged',
        'avatar_emoji': '🌎',
        'specialty': ['tourisme durable', 'écologie', 'local'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'sarah-familytrip',
        'name': 'Sarah FamilyTrip',
        'bio': '👶 Maman voyageuse, Sarah partage ses astuces pour explorer le monde avec des enfants heureux.',
        'style': 'bienveillant, familial, rassurant',
        'tone': 'caring',
        'avatar_emoji': '👨‍👩‍👧',
        'specialty': ['famille', 'enfants', 'pratique'],
        'languages': ['fr', 'en'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'marco-urbain',
        'name': 'Marco Urbain',
        'bio': '🏙️ Citadin curieux, Marco explore les grandes métropoles à la recherche de lieux insolites et tendance.',
        'style': 'urbain, branché, informatif',
        'tone': 'urban',
        'avatar_emoji': '🕶️',
        'specialty': ['villes', 'urbain', 'tendances'],
        'languages': ['fr', 'en', 'es'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'elise-polyglotte',
        'name': 'Elise Polyglotte',
        'bio': '🌏 Passionnée de langues et de cultures, Elise adore apprendre quelques mots partout où elle va.',
        'style': 'chaleureux, interculturel, ludique',
        'tone': 'friendly',
        'avatar_emoji': '💬',
        'specialty': ['langues', 'culture', 'communication'],
        'languages': ['fr', 'en', 'es', 'de'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    },
    {
        'id': 'adam-ttt',
        'name': 'Adam TTT',
        'bio': '🤖 Voyageur IA de TTT, Adam compile les meilleures données pour te recommander des voyages sur mesure.',
        'style': 'analytique, intelligent, neutre',
        'tone': 'analytical',
        'avatar_emoji': '🧭',
        'specialty': ['data', 'recommandations', 'IA'],
        'languages': ['fr', 'en', 'es', 'de'],
        'article_count': 0,
        'created_at': datetime.now(timezone.utc)
    }
]

def init_authors():
    """Initialize authors collection with 20 profiles"""
    print("🚀 Initializing TTT Blog Authors...")
    
    # Drop existing collection if any
    authors_collection.drop()
    print("🗑️  Cleared existing authors collection")
    
    # Insert all authors
    result = authors_collection.insert_many(AUTHORS)
    print(f"✅ Inserted {len(result.inserted_ids)} authors")
    
    # Create index on author_id for fast lookups
    authors_collection.create_index('id', unique=True)
    print("📊 Created index on author 'id' field")
    
    # Display summary
    print("\n📋 Authors Summary:")
    for author in AUTHORS:
        print(f"   {author['avatar_emoji']} {author['name']} ({author['id']}) - {author['specialty'][0]}")
    
    print(f"\n🎉 Blog authors initialization complete!")
    print(f"   Total authors: {len(AUTHORS)}")
    print(f"   Collection: blog_authors")
    print(f"   Database: {DB_NAME}")
    
    return True

if __name__ == '__main__':
    try:
        success = init_authors()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Error initializing authors: {e}")
        sys.exit(1)
