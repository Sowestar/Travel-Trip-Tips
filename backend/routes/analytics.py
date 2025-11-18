from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone, timedelta
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'test_database')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
analytics_collection = db['analytics']

# Create indexes for better performance
analytics_collection.create_index([('type', 1), ('timestamp', -1)])
analytics_collection.create_index([('destination', 1)])
analytics_collection.create_index([('activity_id', 1)])

class TrackDestinationView(BaseModel):
    destination: str
    user_session: Optional[str] = None

class TrackActivityView(BaseModel):
    activity_id: str
    activity_title: str
    destination: str
    user_session: Optional[str] = None

@router.post('/track/destination')
async def track_destination_view(data: TrackDestinationView):
    """Track destination page view"""
    try:
        analytics_collection.insert_one({
            'type': 'destination_view',
            'destination': data.destination,
            'user_session': data.user_session,
            'timestamp': datetime.now(timezone.utc)
        })
        return {'success': True, 'message': 'Destination view tracked'}
    except Exception as e:
        print(f"❌ Error tracking destination view: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/track/activity')
async def track_activity_view(data: TrackActivityView):
    """Track activity page view"""
    try:
        analytics_collection.insert_one({
            'type': 'activity_view',
            'activity_id': data.activity_id,
            'activity_title': data.activity_title,
            'destination': data.destination,
            'user_session': data.user_session,
            'timestamp': datetime.now(timezone.utc)
        })
        return {'success': True, 'message': 'Activity view tracked'}
    except Exception as e:
        print(f"❌ Error tracking activity view: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/top-destination')
async def get_top_destination(days: int = 7):
    """Get the most viewed destination in the last N days"""
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        pipeline = [
            {
                '$match': {
                    'type': 'destination_view',
                    'timestamp': {'$gte': cutoff_date}
                }
            },
            {
                '$group': {
                    '_id': '$destination',
                    'count': {'$sum': 1}
                }
            },
            {
                '$sort': {'count': -1}
            },
            {
                '$limit': 1
            }
        ]
        
        result = list(analytics_collection.aggregate(pipeline))
        
        if result:
            return {
                'success': True,
                'destination': result[0]['_id'],
                'views': result[0]['count'],
                'period_days': days
            }
        else:
            return {
                'success': False,
                'message': 'No destination views found in the specified period',
                'destination': None
            }
    except Exception as e:
        print(f"❌ Error getting top destination: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/top-activity')
async def get_top_activity(days: int = 7):
    """Get the most viewed activity in the last N days"""
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        pipeline = [
            {
                '$match': {
                    'type': 'activity_view',
                    'timestamp': {'$gte': cutoff_date}
                }
            },
            {
                '$group': {
                    '_id': {
                        'activity_id': '$activity_id',
                        'activity_title': '$activity_title',
                        'destination': '$destination'
                    },
                    'count': {'$sum': 1}
                }
            },
            {
                '$sort': {'count': -1}
            },
            {
                '$limit': 1
            }
        ]
        
        result = list(analytics_collection.aggregate(pipeline))
        
        if result:
            return {
                'success': True,
                'activity_id': result[0]['_id']['activity_id'],
                'activity_title': result[0]['_id']['activity_title'],
                'destination': result[0]['_id']['destination'],
                'views': result[0]['count'],
                'period_days': days
            }
        else:
            return {
                'success': False,
                'message': 'No activity views found in the specified period',
                'activity': None
            }
    except Exception as e:
        print(f"❌ Error getting top activity: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/stats')
async def get_analytics_stats(days: int = 7):
    """Get overall analytics statistics"""
    try:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        total_destination_views = analytics_collection.count_documents({
            'type': 'destination_view',
            'timestamp': {'$gte': cutoff_date}
        })
        
        total_activity_views = analytics_collection.count_documents({
            'type': 'activity_view',
            'timestamp': {'$gte': cutoff_date}
        })
        
        return {
            'success': True,
            'period_days': days,
            'total_destination_views': total_destination_views,
            'total_activity_views': total_activity_views,
            'total_views': total_destination_views + total_activity_views
        }
    except Exception as e:
        print(f"❌ Error getting analytics stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
