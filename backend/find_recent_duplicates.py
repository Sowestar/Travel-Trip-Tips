#!/usr/bin/env python3
"""
Find and remove recent duplicate articles
"""

import os
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

def find_duplicates():
    """Find duplicate articles in the last 7 days"""
    print("🔍 Searching for duplicate articles in the last 7 days...")
    
    # Find articles from last 7 days
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    
    recent_articles = list(blog_posts.find({
        'created_at': {'$gte': seven_days_ago}
    }).sort('created_at', -1))
    
    print(f"📊 Found {len(recent_articles)} articles in the last 7 days")
    
    if not recent_articles:
        print("✅ No recent articles found")
        return []
    
    # Group by title and language
    title_lang_groups = {}
    for article in recent_articles:
        title = article.get('title', '')
        lang = article.get('language', 'unknown')
        key = f"{title}_{lang}"
        
        if key not in title_lang_groups:
            title_lang_groups[key] = []
        title_lang_groups[key].append(article)
    
    # Find duplicates
    duplicates_info = []
    articles_to_delete = []
    
    print(f"\n📋 Checking for duplicates...")
    for key, articles in title_lang_groups.items():
        if len(articles) > 1:
            title = articles[0].get('title', '')[:60]
            lang = articles[0].get('language', '')
            
            print(f"\n⚠️  Found {len(articles)} articles:")
            print(f"   Title: '{title}...'")
            print(f"   Language: {lang}")
            
            # Sort by creation date
            articles_sorted = sorted(articles, key=lambda x: x.get('created_at', datetime.min.replace(tzinfo=timezone.utc)))
            
            keep_article = articles_sorted[0]
            delete_articles = articles_sorted[1:]
            
            print(f"   ✅ Keep: {keep_article['id']} | Created: {keep_article.get('created_at')}")
            
            for idx, article in enumerate(delete_articles, 1):
                print(f"   ❌ Delete #{idx}: {article['id']} | Created: {article.get('created_at')}")
                articles_to_delete.append(article['id'])
                duplicates_info.append({
                    'id': article['id'],
                    'title': article.get('title', ''),
                    'language': article.get('language', ''),
                    'created_at': article.get('created_at')
                })
    
    return articles_to_delete

def remove_duplicates(article_ids):
    """Remove duplicate articles by ID"""
    if not article_ids:
        print("\n✅ No duplicates to remove!")
        return
    
    print(f"\n🗑️  Deleting {len(article_ids)} duplicate articles...")
    result = blog_posts.delete_many({'id': {'$in': article_ids}})
    print(f"✅ Deleted {result.deleted_count} articles")

if __name__ == '__main__':
    try:
        articles_to_delete = find_duplicates()
        
        if articles_to_delete:
            print(f"\n📊 Summary: {len(articles_to_delete)} duplicate articles found")
            remove_duplicates(articles_to_delete)
        
        print("\n✅ Duplicate check completed!")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
