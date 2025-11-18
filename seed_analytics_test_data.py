#!/usr/bin/env python3
"""Seed test analytics data for weekly article generation"""
import os
import random
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]
analytics = db['analytics']

# Clear existing test data
analytics.delete_many({'type': {'$in': ['destination_view', 'activity_view']}})

# Destinations with view counts
destinations = [
    ('Paris, France', 150),
    ('Rome, Italy', 120),
    ('Barcelona, Spain', 100),
    ('Tokyo, Japan', 80),
    ('London, UK', 70)
]

# Activities with view counts
activities = [
    ('activity_001', 'Visite guidée du Louvre', 'Paris, France', 90),
    ('activity_002', 'Tour du Colisée', 'Rome, Italy', 75),
    ('activity_003', 'Parc Güell et Sagrada Familia', 'Barcelona, Spain', 60),
    ('activity_004', 'Croisière sur la Seine', 'Paris, France', 50),
    ('activity_005', 'Food Tour à Shibuya', 'Tokyo, Japan', 40)
]

# Create destination views for last 7 days
print("📊 Seeding destination views...")
for destination, view_count in destinations:
    for i in range(view_count):
        # Spread views across last 7 days
        days_ago = random.randint(0, 6)
        hours_ago = random.randint(0, 23)
        timestamp = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=hours_ago)
        
        analytics.insert_one({
            'type': 'destination_view',
            'destination': destination,
            'user_session': f'session_{random.randint(1000, 9999)}',
            'timestamp': timestamp
        })
    print(f"  ✅ {destination}: {view_count} views")

# Create activity views for last 7 days
print("\n📊 Seeding activity views...")
for activity_id, activity_title, destination, view_count in activities:
    for i in range(view_count):
        days_ago = random.randint(0, 6)
        hours_ago = random.randint(0, 23)
        timestamp = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=hours_ago)
        
        analytics.insert_one({
            'type': 'activity_view',
            'activity_id': activity_id,
            'activity_title': activity_title,
            'destination': destination,
            'user_session': f'session_{random.randint(1000, 9999)}',
            'timestamp': timestamp
        })
    print(f"  ✅ {activity_title}: {view_count} views")

print(f"\n✅ Analytics test data seeded successfully!")
print(f"   Total destination views: {sum(v for _, v in destinations)}")
print(f"   Total activity views: {sum(v for _, _, _, v in activities)}")
