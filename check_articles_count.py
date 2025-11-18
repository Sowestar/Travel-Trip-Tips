#!/usr/bin/env python3
"""Script to check the count of blog articles in the database"""
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

# Count total published articles
total_published = blog_posts.count_documents({'status': 'published'})
print(f"📊 Total articles publiés: {total_published}")

# Count by language
for lang in ['fr', 'en', 'es', 'de']:
    count = blog_posts.count_documents({'status': 'published', 'language': lang})
    print(f"  🇫🇷 {lang.upper()}: {count} articles")

# Show first 3 article titles per language
print("\n📝 Exemples d'articles par langue:")
for lang in ['fr', 'en', 'es', 'de']:
    articles = list(blog_posts.find({'status': 'published', 'language': lang}).limit(3))
    print(f"\n{lang.upper()}:")
    for i, article in enumerate(articles, 1):
        print(f"  {i}. {article.get('title', 'Sans titre')}")
