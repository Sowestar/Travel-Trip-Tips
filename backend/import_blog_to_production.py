#!/usr/bin/env python3
"""
Import Blog Data to Production
Importe les articles, traductions et auteurs vers la base de données de production
"""

from pymongo import MongoClient
from dotenv import load_dotenv
import os
import json
from datetime import datetime
import sys

load_dotenv()

# URL MongoDB - Utilise PROD_MONGO_URL si définie, sinon MONGO_URL
MONGO_URL = os.getenv('PROD_MONGO_URL') or os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'test_database')

if not MONGO_URL:
    print("❌ ERREUR: Variable MONGO_URL non définie")
    print("   Définissez PROD_MONGO_URL dans les variables d'environnement")
    sys.exit(1)

print("🚀 IMPORT DU BLOG VERS PRODUCTION")
print("="*60)
print(f"📍 Base de données: {DB_NAME}")
print(f"🔗 MongoDB: {MONGO_URL[:30]}...")
print()

# Confirmation de sécurité
confirm = input("⚠️  Êtes-vous sûr de vouloir importer en PRODUCTION ? (oui/non): ")
if confirm.lower() not in ['oui', 'yes', 'y']:
    print("❌ Import annulé")
    sys.exit(0)

try:
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Test de connexion
    db.command('ping')
    print("✅ Connexion MongoDB réussie")
    print()
    
except Exception as e:
    print(f"❌ ERREUR de connexion MongoDB: {e}")
    sys.exit(1)

def convert_iso_to_datetime(obj):
    """Convertir les ISO strings en datetime"""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ['created_at', 'updated_at'] and isinstance(value, str):
                try:
                    # Supporter différents formats ISO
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

# Vérifier l'état actuel de la base PROD
print("📊 État actuel de la base de données PROD:")
current_posts = db.blog_posts.count_documents({})
current_trans = db.blog_translations.count_documents({})
current_authors = db.blog_authors.count_documents({})

print(f"   Articles: {current_posts}")
print(f"   Traductions: {current_trans}")
print(f"   Auteurs: {current_authors}")
print()

if current_posts > 0:
    overwrite = input(f"⚠️  {current_posts} articles existent déjà. Voulez-vous les SUPPRIMER avant l'import ? (oui/non): ")
    if overwrite.lower() in ['oui', 'yes', 'y']:
        print("🗑️  Suppression des données existantes...")
        db.blog_posts.delete_many({})
        db.blog_translations.delete_many({})
        db.blog_authors.delete_many({})
        print("✅ Données supprimées")
        print()
    else:
        print("⚠️  Les données existantes seront conservées. Risque de doublons.")
        print()

# 1. Import des articles
print("📄 Import des articles...")
try:
    with open('/app/blog_export.json', 'r', encoding='utf-8') as f:
        articles = json.load(f)
    
    print(f"   Trouvé: {len(articles)} articles dans le fichier")
    
    # Convertir les dates
    for article in articles:
        convert_iso_to_datetime(article)
    
    if articles:
        result = db.blog_posts.insert_many(articles)
        print(f"   ✅ {len(result.inserted_ids)} articles importés")
    else:
        print("   ⚠️ Aucun article à importer")
    print()
    
except FileNotFoundError:
    print("   ❌ Fichier blog_export.json non trouvé")
    print()
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    print()

# 2. Import des traductions
print("🌍 Import des traductions...")
try:
    with open('/app/blog_translations_export.json', 'r', encoding='utf-8') as f:
        translations = json.load(f)
    
    print(f"   Trouvé: {len(translations)} traductions dans le fichier")
    
    # Convertir les dates
    for trans in translations:
        convert_iso_to_datetime(trans)
    
    if translations:
        result = db.blog_translations.insert_many(translations)
        print(f"   ✅ {len(result.inserted_ids)} traductions importées")
    else:
        print("   ⚠️ Aucune traduction à importer")
    print()
    
except FileNotFoundError:
    print("   ⚠️ Fichier blog_translations_export.json non trouvé (optionnel)")
    print()
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    print()

# 3. Import des auteurs
print("👤 Import des auteurs...")
try:
    with open('/app/blog_authors_export.json', 'r', encoding='utf-8') as f:
        authors = json.load(f)
    
    print(f"   Trouvé: {len(authors)} auteurs dans le fichier")
    
    # Convertir les dates
    for author in authors:
        convert_iso_to_datetime(author)
    
    if authors:
        result = db.blog_authors.insert_many(authors)
        print(f"   ✅ {len(result.inserted_ids)} auteurs importés")
    else:
        print("   ⚠️ Aucun auteur à importer")
    print()
    
except FileNotFoundError:
    print("   ⚠️ Fichier blog_authors_export.json non trouvé (optionnel)")
    print()
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    print()

# Vérification finale
print("="*60)
print("📊 VÉRIFICATION FINALE:")
final_posts = db.blog_posts.count_documents({})
final_trans = db.blog_translations.count_documents({})
final_authors = db.blog_authors.count_documents({})

print(f"   Articles: {final_posts}")
print(f"   Traductions: {final_trans}")
print(f"   Auteurs: {final_authors}")
print()

# Statistiques par langue
if final_posts > 0:
    print("📊 Répartition par langue:")
    languages = db.blog_posts.distinct('language')
    for lang in sorted(languages):
        count = db.blog_posts.count_documents({'language': lang})
        print(f"   {lang.upper()}: {count} articles")
    print()

print("="*60)
if final_posts > 0:
    print("✅ IMPORT TERMINÉ AVEC SUCCÈS !")
    print()
    print("🔍 Vérification recommandée:")
    print("   1. Testez l'API: curl https://traveltripntips.com/api/blog/published")
    print("   2. Ouvrez le site: https://traveltripntips.com/blog")
    print("   3. Vérifiez les images et les traductions")
else:
    print("⚠️ IMPORT TERMINÉ MAIS AUCUN ARTICLE IMPORTÉ")
    print("   Vérifiez que les fichiers JSON sont présents dans /app/")

client.close()
