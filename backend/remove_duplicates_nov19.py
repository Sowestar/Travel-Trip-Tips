#!/usr/bin/env python3
"""
Remove duplicate articles created on November 19, 2024
Identifies and removes articles with identical titles
"""

import os
from datetime import datetime, timezone
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

def find_and_remove_duplicates():
    """Find and remove duplicate articles from November 19"""
    print("🔍 Searching for duplicate articles on November 19...")
    
    # Define date range for November 19
    start_date = datetime(2024, 11, 19, 0, 0, 0, tzinfo=timezone.utc)
    end_date = datetime(2024, 11, 20, 0, 0, 0, tzinfo=timezone.utc)
    
    # Find all articles created on Nov 19
    nov_19_articles = list(blog_posts.find({
        'created_at': {
            '$gte': start_date,
            '$lt': end_date
        }
    }).sort('created_at', 1))
    
    print(f"📊 Found {len(nov_19_articles)} articles created on November 19")
    
    if not nov_19_articles:
        print("✅ No articles found for November 19")
        return
    
    # Group articles by title
    title_groups = {}
    for article in nov_19_articles:
        title = article.get('title', '')
        if title not in title_groups:
            title_groups[title] = []
        title_groups[title].append(article)
    
    # Find duplicates
    duplicates_found = 0
    articles_to_delete = []
    
    for title, articles in title_groups.items():
        if len(articles) > 1:
            print(f"\n⚠️  Found {len(articles)} articles with title: '{title}'")
            duplicates_found += 1
            
            # Keep the first one (oldest), mark others for deletion
            articles_sorted = sorted(articles, key=lambda x: x.get('created_at', datetime.min))
            keep_article = articles_sorted[0]
            delete_articles = articles_sorted[1:]
            
            print(f"   ✅ Keeping: {keep_article['id']} (created: {keep_article.get('created_at')})")
            
            for article in delete_articles:
                print(f"   ❌ Deleting: {article['id']} (created: {article.get('created_at')})")
                articles_to_delete.append(article['id'])
    
    if not articles_to_delete:
        print("\n✅ No duplicate articles found!")
        return
    
    # Confirm deletion
    print(f"\n📋 Summary:")
    print(f"   - Total articles on Nov 19: {len(nov_19_articles)}")
    print(f"   - Duplicate titles found: {duplicates_found}")
    print(f"   - Articles to delete: {len(articles_to_delete)}")
    
    # Perform deletion
    print(f"\n🗑️  Deleting {len(articles_to_delete)} duplicate articles...")
    result = blog_posts.delete_many({'id': {'$in': articles_to_delete}})
    
    print(f"✅ Deleted {result.deleted_count} duplicate articles")
    
    # Verify remaining articles
    remaining = blog_posts.count_documents({
        'created_at': {
            '$gte': start_date,
            '$lt': end_date
        }
    })
    print(f"✅ Remaining articles for Nov 19: {remaining}")

if __name__ == '__main__':
    try:
        find_and_remove_duplicates()
        print("\n✅ Duplicate removal completed successfully!")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
