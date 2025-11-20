#!/usr/bin/env python3
"""
Export Blog Data for Production
Exporte tous les articles, traductions et auteurs vers des fichiers JSON
"""

from pymongo import MongoClient
from dotenv import load_dotenv
import os
import json
from datetime import datetime

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

def convert_dates(obj):
    """Convertir les objets datetime en ISO string"""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(value, datetime):
                obj[key] = value.isoformat()
            elif isinstance(value, dict):
                convert_dates(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        convert_dates(item)
    return obj

print("🚀 EXPORT DU BLOG POUR PRODUCTION")
print("="*50)
print()

# 1. Export blog_posts
print("📄 Export des articles...")
blog_posts = list(db.blog_posts.find({}))
print(f"   Trouvé: {len(blog_posts)} articles")

for post in blog_posts:
    post.pop('_id', None)
    convert_dates(post)

with open('/app/blog_export.json', 'w', encoding='utf-8') as f:
    json.dump(blog_posts, f, indent=2, ensure_ascii=False)

print(f"   ✅ Exporté vers /app/blog_export.json")
print()

# 2. Export blog_translations
print("🌍 Export des traductions...")
blog_translations = list(db.blog_translations.find({}))
print(f"   Trouvé: {len(blog_translations)} traductions")

for trans in blog_translations:
    trans.pop('_id', None)
    convert_dates(trans)

with open('/app/blog_translations_export.json', 'w', encoding='utf-8') as f:
    json.dump(blog_translations, f, indent=2, ensure_ascii=False)

print(f"   ✅ Exporté vers /app/blog_translations_export.json")
print()

# 3. Export blog_authors
print("👤 Export des auteurs...")
blog_authors = list(db.blog_authors.find({}))
print(f"   Trouvé: {len(blog_authors)} auteurs")

for author in blog_authors:
    author.pop('_id', None)
    convert_dates(author)

with open('/app/blog_authors_export.json', 'w', encoding='utf-8') as f:
    json.dump(blog_authors, f, indent=2, ensure_ascii=False)

print(f"   ✅ Exporté vers /app/blog_authors_export.json")
print()

# Résumé
print("="*50)
print("✅ EXPORT TERMINÉ AVEC SUCCÈS !")
print()
print("📦 Fichiers créés:")
print(f"   - /app/blog_export.json ({len(blog_posts)} articles)")
print(f"   - /app/blog_translations_export.json ({len(blog_translations)} traductions)")
print(f"   - /app/blog_authors_export.json ({len(blog_authors)} auteurs)")
print()
print("📋 Statistiques:")

# Compter par langue
languages = {}
for post in blog_posts:
    lang = post.get('language', 'unknown')
    languages[lang] = languages.get(lang, 0) + 1

for lang, count in sorted(languages.items()):
    print(f"   {lang.upper()}: {count} articles")

print()
print("🚀 Prochaines étapes:")
print("   1. Télécharger ces 3 fichiers depuis /app/")
print("   2. Obtenir l'URL MongoDB de production")
print("   3. Exécuter le script d'import en production")
print()
print("📖 Guide complet: /app/MIGRATION_PROD_GUIDE.md")
