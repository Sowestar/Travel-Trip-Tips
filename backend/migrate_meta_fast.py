"""
Fast Migration: Add Meta Descriptions in Batches
"""
import os
import asyncio
from pymongo import MongoClient
from services.seoMetaGenerator import generate_meta_description

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

async def migrate_batch(batch_size=20):
    """Migrate in batches to avoid timeout"""
    
    print("🚀 FAST MIGRATION - Meta Descriptions")
    print("=" * 70)
    
    # Count articles needing migration
    query = {
        'status': 'published',
        '$or': [
            {'meta_description': {'$exists': False}},
            {'meta_description': None},
            {'meta_description': ''}
        ]
    }
    
    total = blog_posts.count_documents(query)
    print(f"📊 Articles à traiter: {total}")
    
    if total == 0:
        print("✅ Tous les articles ont déjà une meta description!")
        return
    
    # Process in batches
    skip = 0
    success = 0
    errors = 0
    
    while skip < total:
        articles = list(blog_posts.find(query).skip(skip).limit(batch_size))
        
        if not articles:
            break
        
        print(f"\n📦 Batch {skip//batch_size + 1}: {len(articles)} articles")
        
        for article in articles:
            article_id = article.get('id', 'unknown')
            title = article.get('title', '')
            content = article.get('content', '')
            language = article.get('language', 'fr')
            
            try:
                meta_desc = await generate_meta_description(title, content, language)
                
                blog_posts.update_one(
                    {'id': article_id},
                    {'$set': {'meta_description': meta_desc}}
                )
                
                success += 1
                print(f"  ✅ {language.upper()} | {article_id[:20]}... ({len(meta_desc)} chars)")
                
            except Exception as e:
                errors += 1
                print(f"  ❌ {article_id[:20]}... Error: {str(e)[:50]}")
        
        skip += batch_size
        
        # Quick progress
        progress = (success + errors) / total * 100
        print(f"  📈 Progression: {progress:.1f}% ({success + errors}/{total})")
    
    print("\n" + "=" * 70)
    print(f"✅ Migration terminée!")
    print(f"   Succès: {success}/{total}")
    print(f"   Erreurs: {errors}/{total}")

asyncio.run(migrate_batch(batch_size=30))

# Verify
print("\n" + "=" * 70)
print("🔍 VÉRIFICATION")
print("=" * 70)

with_meta = blog_posts.count_documents({
    'status': 'published',
    'meta_description': {'$exists': True, '$ne': '', '$ne': None}
})

without_meta = blog_posts.count_documents({
    'status': 'published',
    '$or': [
        {'meta_description': {'$exists': False}},
        {'meta_description': None},
        {'meta_description': ''}
    ]
})

total_pub = blog_posts.count_documents({'status': 'published'})
coverage = (with_meta / total_pub * 100) if total_pub > 0 else 0

print(f"📊 Articles publiés: {total_pub}")
print(f"✅ Avec meta description: {with_meta}")
print(f"❌ Sans meta description: {without_meta}")
print(f"📈 Couverture: {coverage:.1f}%")
print()
