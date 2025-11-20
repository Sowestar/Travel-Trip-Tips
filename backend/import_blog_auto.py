#!/usr/bin/env python3
"""
Import Blog Data to Production (Automatique - Sans confirmation)
Version automatique pour exécution sans interaction
"""

from pymongo import MongoClient
from dotenv import load_dotenv
import os
import json
from datetime import datetime
import sys

load_dotenv()

MONGO_URL = os.getenv('PROD_MONGO_URL') or os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'test_database')

if not MONGO_URL:
    print("❌ ERREUR: Variable MONGO_URL non définie")
    sys.exit(1)

print("🚀 IMPORT AUTOMATIQUE DU BLOG VERS PRODUCTION")
print("="*60)

try:
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    db.command('ping')
    print("✅ Connexion MongoDB réussie")
except Exception as e:
    print(f"❌ ERREUR: {e}")
    sys.exit(1)

def convert_iso_to_datetime(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ['created_at', 'updated_at'] and isinstance(value, str):
                try:
                    obj[key] = datetime.fromisoformat(value.replace('Z', '+00:00'))
                except:
                    pass
            elif isinstance(value, dict):
                convert_iso_to_datetime(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        convert_iso_to_datetime(item)
    return obj

# Import articles
print("\n📄 Import articles...")
try:
    with open('/app/blog_export.json', 'r', encoding='utf-8') as f:
        articles = json.load(f)
    
    for article in articles:
        convert_iso_to_datetime(article)
    
    if articles:
        result = db.blog_posts.insert_many(articles, ordered=False)
        print(f"✅ {len(result.inserted_ids)} articles importés")
except Exception as e:
    print(f"⚠️ Articles: {e}")

# Import traductions
print("🌍 Import traductions...")
try:
    with open('/app/blog_translations_export.json', 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    for trans in translations:
        convert_iso_to_datetime(trans)
    
    if translations:
        result = db.blog_translations.insert_many(translations, ordered=False)
        print(f"✅ {len(result.inserted_ids)} traductions importées")
except Exception as e:
    print(f"⚠️ Traductions: {e}")

# Import auteurs
print("👤 Import auteurs...")
try:
    with open('/app/blog_authors_export.json', 'r', encoding='utf-8') as f:
        authors = json.load(f)
    
    for author in authors:
        convert_iso_to_datetime(author)
    
    if authors:
        result = db.blog_authors.insert_many(authors, ordered=False)
        print(f"✅ {len(result.inserted_ids)} auteurs importés")
except Exception as e:
    print(f"⚠️ Auteurs: {e}")

# Résumé
final_posts = db.blog_posts.count_documents({})
print(f"\n✅ Import terminé: {final_posts} articles en PROD")

client.close()
