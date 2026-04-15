from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone, timedelta
import os
import logging
from motor.motor_asyncio import AsyncIOMotorClient

logger = logging.getLogger(__name__)
router = APIRouter()

# MongoDB connection - lazy initialized
_db = None
_collection = None
_indexes_created = False

def _get_collection():
    """Lazy-init MongoDB connection and return analytics collection"""
    global _db, _collection, _indexes_created
    if _collection is None:
        MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        DB_NAME = os.environ.get('DB_NAME', 'travel_app')
        client = AsyncIOMotorClient(MONGO_URL)
        _db = client[DB_NAME]
        _collection = _db['analytics']
    return _collection

async def _ensure_indexes():
    """Create indexes once, with error handling for permission issues"""
    global _indexes_created
    if _indexes_created:
        return
    try:
        coll = _get_collection()
        await coll.create_index([('type', 1), ('timestamp', -1)])
        await coll.create_index([('destination', 1)])
        await coll.create_index([('activity_id', 1)])
        _indexes_created = True
    except Exception as e:
        logger.warning(f"Analytics index creation failed (non-fatal): {e}")
        _indexes_created = True  # Don't retry on permission errors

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
        coll = _get_collection()
        await _ensure_indexes()
        await coll.insert_one({
            'type': 'destination_view',
            'destination': data.destination,
            'user_session': data.user_session,
            'timestamp': datetime.now(timezone.utc)
        })
        return {'success': True, 'message': 'Destination view tracked'}
    except Exception as e:
        logger.error(f"Error tracking destination view: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/track/activity')
async def track_activity_view(data: TrackActivityView):
    """Track activity page view"""
    try:
        coll = _get_collection()
        await _ensure_indexes()
        await coll.insert_one({
            'type': 'activity_view',
            'activity_id': data.activity_id,
            'activity_title': data.activity_title,
            'destination': data.destination,
            'user_session': data.user_session,
            'timestamp': datetime.now(timezone.utc)
        })
        return {'success': True, 'message': 'Activity view tracked'}
    except Exception as e:
        logger.error(f"Error tracking activity view: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/top-destination')
async def get_top_destination(days: int = 7):
    """Get the most viewed destination in the last N days"""
    try:
        coll = _get_collection()
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        pipeline = [
            {'$match': {'type': 'destination_view', 'timestamp': {'$gte': cutoff_date}}},
            {'$group': {'_id': '$destination', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 1}
        ]
        
        result = []
        async for doc in coll.aggregate(pipeline):
            result.append(doc)
        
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
        logger.error(f"Error getting top destination: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/top-activity')
async def get_top_activity(days: int = 7):
    """Get the most viewed activity in the last N days"""
    try:
        coll = _get_collection()
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        pipeline = [
            {'$match': {'type': 'activity_view', 'timestamp': {'$gte': cutoff_date}}},
            {'$group': {
                '_id': {
                    'activity_id': '$activity_id',
                    'activity_title': '$activity_title',
                    'destination': '$destination'
                },
                'count': {'$sum': 1}
            }},
            {'$sort': {'count': -1}},
            {'$limit': 1}
        ]
        
        result = []
        async for doc in coll.aggregate(pipeline):
            result.append(doc)
        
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
        logger.error(f"Error getting top activity: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/stats')
async def get_analytics_stats(days: int = 7):
    """Get overall analytics statistics"""
    try:
        coll = _get_collection()
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        
        total_destination_views = await coll.count_documents({
            'type': 'destination_view',
            'timestamp': {'$gte': cutoff_date}
        })
        
        total_activity_views = await coll.count_documents({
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
        logger.error(f"Error getting analytics stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
