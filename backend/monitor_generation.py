#!/usr/bin/env python3
"""Monitor article generation progress"""

import os
import time
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

def monitor():
    print("📊 TTT Blog Article Generation - Progress Monitor")
    print("="*60)
    
    while True:
        total = blog_posts.count_documents({})
        fr_count = blog_posts.count_documents({'language': 'fr'})
        en_count = blog_posts.count_documents({'language': 'en'})
        es_count = blog_posts.count_documents({'language': 'es'})
        de_count = blog_posts.count_documents({'language': 'de'})
        
        expected_total = 50 * 4  # 50 articles × 4 languages
        progress = (total / expected_total) * 100 if expected_total > 0 else 0
        
        print(f"\r📈 Progress: {total}/{expected_total} articles ({progress:.1f}%)", end='', flush=True)
        print(f" | 🇫🇷 {fr_count} | 🇬🇧 {en_count} | 🇪🇸 {es_count} | 🇩🇪 {de_count}", end='', flush=True)
        
        if total >= expected_total or fr_count >= 50:
            print("\n\n🎉 Generation complete!")
            break
        
        time.sleep(5)  # Check every 5 seconds

if __name__ == '__main__':
    try:
        monitor()
    except KeyboardInterrupt:
        print("\n\n⏸️  Monitoring stopped")
