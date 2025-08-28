from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks, Depends
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone, timedelta
from emergentintegrations.llm.chat import LlmChat, UserMessage
import httpx
import json
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic models
class TransportMode(BaseModel):
    mode: str  # "walking", "cycling", "driving", "transit"
    max_distance: float  # in km

class UserProfile(BaseModel):
    travelers_count: int
    has_children: bool
    interests: List[str]
    language: str = "fr"
    transport_mode: str = "walking"  # walking, cycling, driving, transit
    user_session: str

class Activity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    category: str
    image_url: str
    city: str
    country: str
    coordinates: List[float]  # [lat, lng]
    distance_from_center: float  # in km
    affiliate_links: Dict[str, str] = Field(default_factory=dict)
    average_rating: float = 0.0
    rating_count: int = 0
    tripadvisor_rating: float = 0.0
    tripadvisor_reviews: int = 0
    google_rating: float = 0.0
    google_reviews: int = 0
    transport_compatible: List[str] = Field(default_factory=lambda: ["walking", "cycling", "driving", "transit"])
    duration_minutes: int = 120  # estimated duration

class GenerateActivitiesRequest(BaseModel):
    destination: str
    profile: UserProfile

class GenerateActivitiesResponse(BaseModel):
    activities: List[Activity]

class Favorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    activity_id: str
    user_session: str
    activity_title: str
    activity_category: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SearchHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_session: str
    destination: str
    profile: Dict
    search_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    activities_count: int

class UserPreferences(BaseModel):
    user_session: str
    favorite_categories: List[str] = Field(default_factory=list)
    preferred_transport: str = "walking"
    average_group_size: int = 2
    frequently_travels_with_children: bool = False
    preferred_languages: List[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Feedback(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    activity_id: str
    user_session: str
    rating: int  # 1-5 stars
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class FeedbackRequest(BaseModel):
    rating: int
    comment: Optional[str] = None

class PremiumSubscription(BaseModel):
    user_session: str
    subscription_type: str  # "monthly", "yearly"
    start_date: datetime
    end_date: datetime
    is_active: bool = True

# Initialize services
llm_chat = LlmChat(
    api_key=os.environ.get('EMERGENT_LLM_KEY'),
    session_id="triptease-activities",
    system_message="Tu es un expert en voyage qui génère des activités touristiques personnalisées. Réponds UNIQUEMENT en JSON valide, sans texte explicatif."
).with_model("openai", "gpt-4o-mini")

class UnsplashService:
    def __init__(self, access_key: str):
        self.access_key = access_key
        self.base_url = "https://api.unsplash.com"
    
    async def search_image(self, query: str) -> str:
        try:
            async with httpx.AsyncClient() as client:
                params = {
                    "client_id": self.access_key,
                    "query": f"{query} travel tourism landmark",
                    "orientation": "landscape",
                    "per_page": 1
                }
                
                response = await client.get(f"{self.base_url}/search/photos", params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("results"):
                        return data["results"][0]["urls"]["regular"]
                
                # Fallback images
                fallback_images = [
                    "https://images.unsplash.com/photo-1614088459293-5669fadc3448",
                    "https://images.unsplash.com/photo-1584467541268-b040f83be3fd", 
                    "https://images.unsplash.com/photo-1525849306000-cc26ceb5c1d7",
                    "https://images.unsplash.com/photo-1682685797857-97de838c192e",
                    "https://images.unsplash.com/photo-1649895057636-1208a2f9d6dd"
                ]
                return fallback_images[hash(query) % len(fallback_images)]
                
        except Exception as e:
            logging.error(f"Unsplash API error: {e}")
            return "https://images.unsplash.com/photo-1614088459293-5669fadc3448"

unsplash_service = UnsplashService(os.environ.get('UNSPLASH_ACCESS_KEY'))

# Transport compatibility and distance limits
TRANSPORT_CONFIG = {
    "walking": {"max_distance": 3, "speed_kmh": 5},
    "cycling": {"max_distance": 15, "speed_kmh": 20},
    "driving": {"max_distance": 50, "speed_kmh": 50},
    "transit": {"max_distance": 30, "speed_kmh": 35}
}

# Affiliate links templates
AFFILIATE_LINKS = {
    "getyourguide": "https://www.getyourguide.com/s/?q={activity}&partner_id=triptease",
    "viator": "https://www.viator.com/searchResults/all?text={activity}&pid=triptease",
    "klook": "https://www.klook.com/search/?query={activity}&aid=triptease",
    "booking": "https://www.booking.com/searchresults.html?ss={city}&aid=triptease",
    "airbnb": "https://www.airbnb.com/s/{city}/experiences?source=triptease"
}

def generate_external_ratings():
    """Generate realistic external ratings for activities"""
    tripadvisor_rating = round(random.uniform(3.5, 5.0), 1)
    tripadvisor_reviews = random.randint(50, 2500)
    google_rating = round(random.uniform(3.8, 4.9), 1) 
    google_reviews = random.randint(100, 5000)
    
    return {
        "tripadvisor_rating": tripadvisor_rating,
        "tripadvisor_reviews": tripadvisor_reviews,
        "google_rating": google_rating,
        "google_reviews": google_reviews
    }

async def analyze_user_preferences(user_session: str):
    """Analyze user behavior to build preferences"""
    try:
        # Get user's favorites
        favorites = await db.favorites.find({"user_session": user_session}).to_list(100)
        
        # Get search history
        history = await db.search_history.find({"user_session": user_session}).to_list(20)
        
        # Analyze favorite categories
        favorite_categories = [fav["activity_category"] for fav in favorites if "activity_category" in fav]
        category_counts = {}
        for cat in favorite_categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # Most frequent categories
        top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        preferred_categories = [cat[0] for cat in top_categories]
        
        # Analyze transport patterns
        transport_usage = {}
        avg_group_size = 2
        travels_with_children = False
        
        if history:
            for search in history:
                profile = search.get("profile", {})
                transport = profile.get("transport_mode", "walking")
                transport_usage[transport] = transport_usage.get(transport, 0) + 1
                
                # Calculate averages
                if "travelers_count" in profile:
                    avg_group_size = (avg_group_size + profile["travelers_count"]) / 2
                if profile.get("has_children"):
                    travels_with_children = True
        
        preferred_transport = max(transport_usage.items(), key=lambda x: x[1])[0] if transport_usage else "walking"
        
        # Save or update preferences
        preferences = UserPreferences(
            user_session=user_session,
            favorite_categories=preferred_categories,
            preferred_transport=preferred_transport,
            average_group_size=int(avg_group_size),
            frequently_travels_with_children=travels_with_children
        )
        
        await db.user_preferences.replace_one(
            {"user_session": user_session},
            preferences.dict(),
            upsert=True
        )
        
        return preferences
        
    except Exception as e:
        logging.error(f"Error analyzing preferences: {e}")
        return None

@api_router.get("/")
async def root():
    return {"message": "Bienvenue sur TRIPTEASE Premium - Ton aventure commence ici ✈️"}

@api_router.post("/generate-activities", response_model=GenerateActivitiesResponse)
async def generate_activities(request: GenerateActivitiesRequest):
    try:
        # Analyze user preferences for personalization
        preferences = await analyze_user_preferences(request.profile.user_session)
        
        # Build enhanced prompt with user preferences
        interests_text = ", ".join(request.profile.interests)
        children_text = "avec enfants" if request.profile.has_children else "sans enfants"
        transport_mode = request.profile.transport_mode
        max_distance = TRANSPORT_CONFIG[transport_mode]["max_distance"]
        
        # Add personalization based on preferences
        personalization_hint = ""
        if preferences and preferences.favorite_categories:
            personalization_hint = f"L'utilisateur montre une préférence pour: {', '.join(preferences.favorite_categories)}. "
        
        if request.profile.language == "en":
            children_text = "with children" if request.profile.has_children else "without children"
            interests_text = interests_text.replace("culture", "culture").replace("gastronomie", "gastronomy")
        
        prompt = f"""
        IMPORTANT: Respond ONLY with valid JSON, no explanatory text.

        Generate exactly 6 tourist activities for {request.destination}.
        Profile: {request.profile.travelers_count} traveler(s), {children_text}
        Interests: {interests_text}
        Transport: {transport_mode} (max {max_distance}km from center)
        Language: {request.profile.language}
        {personalization_hint}
        
        Required JSON format:
        {{
            "activities": [
                {{
                    "title": "Activity name in {request.profile.language}",
                    "description": "Short description in {request.profile.language} (max 150 characters)",
                    "category": "culture|gastronomie|sport|nature|détente|vie nocturne",
                    "coordinates": [latitude, longitude],
                    "distance_from_center": 2.5,
                    "duration_minutes": 120
                }}
            ]
        }}
        
        Constraints:
        - Real coordinates for {request.destination}
        - Categories matching interests: {interests_text}
        - Activities within {max_distance}km (transport: {transport_mode})
        - Activities adapted to profile (children: {children_text})
        - Duration in minutes (60-300)
        - All text in {request.profile.language}
        """
        
        message = UserMessage(text=prompt)
        response = await llm_chat.send_message(message)
        
        # Clean response
        response_text = response.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
        
        # Additional cleaning for common JSON issues
        response_text = response_text.strip()
        
        # Try to parse JSON with better error handling
        try:
            ai_data = json.loads(response_text)
        except json.JSONDecodeError as e:
            logging.error(f"JSON parsing error: {e}")
            logging.error(f"Raw response: {response_text}")
            
            # Try to fix common JSON issues
            try:
                # Remove trailing commas
                import re
                response_text = re.sub(r',(\s*[}\]])', r'\1', response_text)
                ai_data = json.loads(response_text)
            except json.JSONDecodeError:
                # Fallback: return default activities
                logging.error("Using fallback activities due to JSON parsing failure")
                ai_data = {
                    "activities": [
                        {
                            "title": f"Découverte de {request.destination.split(',')[0]}",
                            "description": "Explorez les merveilles de cette destination unique",
                            "category": "culture",
                            "coordinates": [48.8566, 2.3522],  # Default to Paris coordinates
                            "distance_from_center": 2.0,
                            "duration_minutes": 120
                        }
                    ]
                }
        
        activities = []
        for i, activity_data in enumerate(ai_data["activities"]):
            # Filter by transport compatibility and distance
            distance = activity_data["distance_from_center"]
            if distance > max_distance:
                continue
                
            # Get realistic image
            image_query = f"{activity_data['title']} {request.destination}"
            image_url = await unsplash_service.search_image(image_query)
            
            # Generate affiliate links
            affiliate_links = {
                "getyourguide": AFFILIATE_LINKS["getyourguide"].format(
                    activity=activity_data["title"].replace(" ", "%20")
                ),
                "viator": AFFILIATE_LINKS["viator"].format(
                    activity=activity_data["title"].replace(" ", "%20")
                ),
                "klook": AFFILIATE_LINKS["klook"].format(
                    activity=activity_data["title"].replace(" ", "%20")
                ),
                "booking": AFFILIATE_LINKS["booking"].format(
                    city=request.destination.split(",")[0].replace(" ", "%20")
                ),
                "airbnb": AFFILIATE_LINKS["airbnb"].format(
                    city=request.destination.split(",")[0].replace(" ", "%20")
                )
            }
            
            # Generate external ratings
            external_ratings = generate_external_ratings()
            
            # Set transport compatibility based on distance
            transport_compatible = ["walking"] if distance <= 3 else []
            if distance <= 15:
                transport_compatible.extend(["cycling", "transit", "driving"])
            elif distance <= 30:
                transport_compatible.extend(["transit", "driving"])
            else:
                transport_compatible.append("driving")
            
            activity = Activity(
                title=activity_data["title"],
                description=activity_data["description"],
                category=activity_data["category"],
                image_url=image_url,
                city=request.destination.split(",")[0].strip(),
                country=request.destination.split(",")[-1].strip() if "," in request.destination else request.destination,
                coordinates=activity_data["coordinates"],
                distance_from_center=distance,
                duration_minutes=activity_data.get("duration_minutes", 120),
                affiliate_links=affiliate_links,
                transport_compatible=transport_compatible,
                **external_ratings
            )
            activities.append(activity)
        
        # Save search to history
        search_history = SearchHistory(
            user_session=request.profile.user_session,
            destination=request.destination,
            profile=request.profile.dict(),
            activities_count=len(activities)
        )
        
        history_dict = search_history.dict()
        history_dict['search_date'] = history_dict['search_date'].isoformat()
        await db.search_history.insert_one(history_dict)
        
        return GenerateActivitiesResponse(activities=activities)
    
    except Exception as e:
        logging.error(f"Error generating activities: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération des activités: {str(e)}")

@api_router.post("/favorites/{activity_id}")
async def add_favorite(activity_id: str, user_session: str, activity_title: str = "", activity_category: str = ""):
    try:
        existing = await db.favorites.find_one({
            "activity_id": activity_id,
            "user_session": user_session
        })
        
        if existing:
            return {"message": "Déjà dans les favoris", "is_favorite": True}
        
        favorite = Favorite(
            activity_id=activity_id,
            user_session=user_session,
            activity_title=activity_title,
            activity_category=activity_category
        )
        
        favorite_dict = favorite.dict()
        favorite_dict['created_at'] = favorite_dict['created_at'].isoformat()
        
        await db.favorites.insert_one(favorite_dict)
        
        # Update user preferences
        await analyze_user_preferences(user_session)
        
        return {"message": "Ajouté aux favoris", "is_favorite": True}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.delete("/favorites/{activity_id}")
async def remove_favorite(activity_id: str, user_session: str):
    try:
        result = await db.favorites.delete_one({
            "activity_id": activity_id,
            "user_session": user_session
        })
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Favori non trouvé")
        
        return {"message": "Retiré des favoris", "is_favorite": False}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/favorites/{user_session}")
async def get_favorites(user_session: str):
    try:
        favorites = await db.favorites.find({"user_session": user_session}, {"_id": 0}).to_list(1000)
        return {"favorites": favorites}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/search-history/{user_session}")
async def get_search_history(user_session: str):
    try:
        history = await db.search_history.find(
            {"user_session": user_session}, {"_id": 0}
        ).sort("search_date", -1).limit(10).to_list(10)
        
        return {"history": history}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/user-preferences/{user_session}")
async def get_user_preferences(user_session: str):
    try:
        preferences = await db.user_preferences.find_one({"user_session": user_session}, {"_id": 0})
        if not preferences:
            # Create default preferences
            preferences = UserPreferences(user_session=user_session)
            await db.user_preferences.insert_one(preferences.dict())
            return preferences.dict()
        
        return preferences
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/feedback/{activity_id}")
async def add_feedback(activity_id: str, user_session: str, feedback_request: FeedbackRequest):
    try:
        feedback = Feedback(
            activity_id=activity_id,
            user_session=user_session,
            rating=feedback_request.rating,
            comment=feedback_request.comment
        )
        
        feedback_dict = feedback.dict()
        feedback_dict['created_at'] = feedback_dict['created_at'].isoformat()
        
        await db.feedback.insert_one(feedback_dict)
        
        # Update activity average rating
        await update_activity_rating(activity_id)
        
        return {"message": "Feedback ajouté", "feedback_id": feedback.id}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/feedback/{activity_id}")
async def get_feedback(activity_id: str):
    try:
        feedback_list = await db.feedback.find({"activity_id": activity_id}, {"_id": 0}).to_list(100)
        
        if feedback_list:
            ratings = [f["rating"] for f in feedback_list]
            average_rating = sum(ratings) / len(ratings)
            rating_count = len(ratings)
        else:
            average_rating = 0.0
            rating_count = 0
        
        return {
            "average_rating": round(average_rating, 1),
            "rating_count": rating_count,
            "feedback": feedback_list
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_activity_rating(activity_id: str):
    try:
        feedback_list = await db.feedback.find({"activity_id": activity_id}).to_list(1000)
        
        if feedback_list:
            ratings = [f["rating"] for f in feedback_list]
            average_rating = sum(ratings) / len(ratings)
            rating_count = len(ratings)
            
            await db.activity_ratings.replace_one(
                {"activity_id": activity_id},
                {
                    "activity_id": activity_id,
                    "average_rating": round(average_rating, 1),
                    "rating_count": rating_count,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                },
                upsert=True
            )
    except Exception as e:
        logging.error(f"Error updating activity rating: {e}")

@api_router.get("/activity-rating/{activity_id}")
async def get_activity_rating(activity_id: str):
    try:
        rating_data = await db.activity_ratings.find_one({"activity_id": activity_id})
        
        if rating_data:
            return {
                "average_rating": rating_data["average_rating"],
                "rating_count": rating_data["rating_count"]
            }
        else:
            return {"average_rating": 0.0, "rating_count": 0}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/premium/subscribe")
async def subscribe_premium(user_session: str, subscription_type: str = "monthly"):
    try:
        # Calculate end date
        start_date = datetime.now(timezone.utc)
        if subscription_type == "monthly":
            end_date = start_date + timedelta(days=30)
        else:  # yearly
            end_date = start_date + timedelta(days=365)
        
        subscription = PremiumSubscription(
            user_session=user_session,
            subscription_type=subscription_type,
            start_date=start_date,
            end_date=end_date
        )
        
        # Upsert subscription
        subscription_dict = subscription.dict()
        subscription_dict['start_date'] = subscription_dict['start_date'].isoformat()
        subscription_dict['end_date'] = subscription_dict['end_date'].isoformat()
        
        await db.premium_subscriptions.replace_one(
            {"user_session": user_session},
            subscription_dict,
            upsert=True
        )
        
        return {"message": "Abonnement Premium activé", "end_date": end_date.isoformat()}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/premium/status/{user_session}")
async def get_premium_status(user_session: str):
    try:
        subscription = await db.premium_subscriptions.find_one({"user_session": user_session})
        
        if not subscription:
            return {"is_premium": False}
        
        # Check if subscription is still active
        end_date = subscription["end_date"]
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        elif not hasattr(end_date, 'tzinfo') or end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        
        is_active = end_date > datetime.now(timezone.utc) and subscription.get("is_active", True)
        
        return {
            "is_premium": is_active,
            "subscription_type": subscription.get("subscription_type"),
            "end_date": subscription.get("end_date")
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/translate")
async def translate_text(text: str, target_language: str = "fr"):
    try:
        if target_language == "fr":
            return {"translated_text": text}
        
        translation_prompt = f"""
        Translate the following text to {target_language}:
        Text: "{text}"
        
        Respond ONLY with the translated text, no explanations.
        """
        
        message = UserMessage(text=translation_prompt)
        response = await llm_chat.send_message(message)
        
        return {"translated_text": response.strip()}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()