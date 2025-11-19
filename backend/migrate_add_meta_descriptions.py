"""
Migration Script: Add Meta Descriptions to Existing Blog Articles
"""
import os
import asyncio
from pymongo import MongoClient
from dotenv import load_dotenv
from services.seoMetaGenerator import generate_meta_description

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']


async def migrate_articles():
    """Add meta descriptions to all published articles that don't have one"""
    
    print("=" * 80)
    print("🚀 MIGRATION: Adding Meta Descriptions to Blog Articles")
    print("=" * 80)
    
    # Find all published articles without meta_description
    query = {
        'status': 'published',
        '$or': [
            {'meta_description': {'$exists': False}},
            {'meta_description': None},
            {'meta_description': ''}
        ]
    }
    
    articles = list(blog_posts.find(query))
    total = len(articles)
    
    print(f"\n📊 Found {total} articles without meta descriptions")
    
    if total == 0:
        print("✅ All articles already have meta descriptions!")
        return
    
    print(f"🔄 Processing {total} articles...")
    print()
    
    success_count = 0
    error_count = 0
    
    for i, article in enumerate(articles, 1):
        article_id = article.get('id', 'unknown')
        title = article.get('title', 'No title')
        content = article.get('content', '')
        language = article.get('language', 'fr')
        
        print(f"[{i}/{total}] Processing: {article_id}")
        print(f"   Title: {title[:60]}...")
        print(f"   Language: {language}")
        
        try:
            # Generate meta description
            meta_desc = await generate_meta_description(title, content, language)
            
            # Update article in database
            result = blog_posts.update_one(
                {'id': article_id},
                {'$set': {'meta_description': meta_desc}}
            )
            
            if result.modified_count > 0:
                print(f"   ✅ Meta description added ({len(meta_desc)} chars)")
                print(f"      Preview: {meta_desc[:80]}...")
                success_count += 1
            else:
                print(f"   ⚠️  No update (article may have been modified)")
                error_count += 1
        
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            error_count += 1
        
        print()
        
        # Small delay to avoid rate limiting
        await asyncio.sleep(1)
    
    print("=" * 80)
    print("📊 MIGRATION COMPLETE")
    print("=" * 80)
    print(f"✅ Success: {success_count}/{total} articles")
    print(f"❌ Errors: {error_count}/{total} articles")
    print()


async def verify_migration():
    """Verify that meta descriptions were added"""
    
    print("=" * 80)
    print("🔍 VERIFICATION: Checking Meta Descriptions")
    print("=" * 80)
    
    # Count articles with and without meta descriptions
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
    
    total_published = blog_posts.count_documents({'status': 'published'})
    
    print(f"\n📊 Published Articles: {total_published}")
    print(f"✅ With meta description: {with_meta}")
    print(f"❌ Without meta description: {without_meta}")
    
    coverage = (with_meta / total_published * 100) if total_published > 0 else 0
    print(f"📈 Coverage: {coverage:.1f}%")
    
    # Show some examples
    if with_meta > 0:
        print("\n📝 Sample Meta Descriptions:")
        print("-" * 80)
        
        samples = blog_posts.find(
            {'status': 'published', 'meta_description': {'$exists': True, '$ne': ''}},
            {'title': 1, 'language': 1, 'meta_description': 1, '_id': 0}
        ).limit(5)
        
        for i, sample in enumerate(samples, 1):
            title = sample.get('title', 'No title')
            lang = sample.get('language', 'unknown')
            meta = sample.get('meta_description', '')
            print(f"\n{i}. [{lang.upper()}] {title[:50]}...")
            print(f"   Meta: {meta}")
            print(f"   Length: {len(meta)} characters")
    
    print()


async def main():
    """Main migration function"""
    import sys
    
    mode = sys.argv[1] if len(sys.argv) > 1 else 'migrate'
    
    if mode == 'verify':
        await verify_migration()
    elif mode == 'migrate':
        await migrate_articles()
        print("\n" + "=" * 80)
        await verify_migration()
    else:
        print("Usage: python migrate_add_meta_descriptions.py [migrate|verify]")
        print("  migrate (default): Add meta descriptions to articles")
        print("  verify: Check migration status without modifying")


if __name__ == '__main__':
    asyncio.run(main())
