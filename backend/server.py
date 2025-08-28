from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage
import httpx
import json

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

class UserProfile(BaseModel):
    travelers_count: int
    has_children: bool
    interests: List[str]
    language: str = "fr"

class GenerateActivitiesRequest(BaseModel):
    destination: str
    profile: UserProfile

class GenerateActivitiesResponse(BaseModel):
    activities: List[Activity]

class Favorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    activity_id: str
    user_session: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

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
                    "query": query,
                    "orientation": "landscape",
                    "per_page": 1
                }
                
                response = await client.get(f"{self.base_url}/search/photos", params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("results"):
                        return data["results"][0]["urls"]["regular"]
                
                # Fallback to sample images if API fails
                fallback_images = [
                    "https://images.unsplash.com/photo-1614088459293-5669fadc3448?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwxfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
                    "https://images.unsplash.com/photo-1584467541268-b040f83be3fd?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwyfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
                    "https://images.unsplash.com/photo-1525849306000-cc26ceb5c1d7?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwzfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85"
                ]
                return fallback_images[hash(query) % len(fallback_images)]
                
        except Exception as e:
            logging.error(f"Unsplash API error: {e}")
            return "https://images.unsplash.com/photo-1614088459293-5669fadc3448?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwxfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85"

unsplash_service = UnsplashService(os.environ.get('UNSPLASH_ACCESS_KEY'))

# Affiliate links templates
AFFILIATE_LINKS = {
    "getyourguide": "https://www.getyourguide.com/s/?q={activity}&partner_id=demo",
    "viator": "https://www.viator.com/searchResults/all?text={activity}&pid=demo",
    "klook": "https://www.klook.com/search/?query={activity}&aid=demo",
    "booking": "https://www.booking.com/searchresults.html?ss={city}&aid=demo",
    "airbnb": "https://www.airbnb.com/s/{city}/experiences?source=demo"
}

@api_router.get("/")
async def root():
    return {"message": "Bienvenue sur TRIPTEASE API améliorée"}

@api_router.post("/generate-activities", response_model=GenerateActivitiesResponse)
async def generate_activities(request: GenerateActivitiesRequest):
    try:
        # Build prompt based on user profile and language
        interests_text = ", ".join(request.profile.interests)
        children_text = "avec enfants" if request.profile.has_children else "sans enfants"
        
        if request.profile.language == "en":
            children_text = "with children" if request.profile.has_children else "without children"
            interests_text = interests_text.replace("culture", "culture").replace("gastronomie", "gastronomy").replace("sport", "sports").replace("nature", "nature").replace("détente", "relaxation").replace("vie nocturne", "nightlife")
        
        prompt = f"""
        IMPORTANT: Respond ONLY with valid JSON, no explanatory text.

        Generate exactly 6 tourist activities for {request.destination}.
        Profile: {request.profile.travelers_count} traveler(s), {children_text}
        Interests: {interests_text}
        Language: {request.profile.language}
        
        Required JSON format (respond ONLY with this JSON):
        {{
            "activities": [
                {{
                    "title": "Activity name in {request.profile.language}",
                    "description": "Short description in {request.profile.language} (max 150 characters)",
                    "category": "culture|gastronomie|sport|nature|détente|vie nocturne",
                    "coordinates": [latitude, longitude],
                    "distance_from_center": 5.2
                }}
            ]
        }}
        
        Constraints:
        - Real coordinates for {request.destination}
        - Categories matching interests: {interests_text}
        - Activities adapted to profile (children: {children_text})
        - Distance in km from city center
        - All text in {request.profile.language} language
        - JSON ONLY, NO ADDITIONAL TEXT
        """
        
        message = UserMessage(text=prompt)
        response = await llm_chat.send_message(message)
        
        # Clean response to ensure valid JSON
        response_text = response.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
        
        # Parse AI response
        ai_data = json.loads(response_text)
        
        activities = []
        for i, activity_data in enumerate(ai_data["activities"]):
            # Get realistic image for each activity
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
            
            activity = Activity(
                title=activity_data["title"],
                description=activity_data["description"],
                category=activity_data["category"],
                image_url=image_url,
                city=request.destination.split(",")[0].strip(),
                country=request.destination.split(",")[-1].strip() if "," in request.destination else request.destination,
                coordinates=activity_data["coordinates"],
                distance_from_center=activity_data["distance_from_center"],
                affiliate_links=affiliate_links
            )
            activities.append(activity)
        
        return GenerateActivitiesResponse(activities=activities)
    
    except Exception as e:
        logging.error(f"Error generating activities: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération des activités: {str(e)}")

@api_router.post("/favorites/{activity_id}")
async def add_favorite(activity_id: str, user_session: str):
    try:
        # Check if already in favorites
        existing = await db.favorites.find_one({
            "activity_id": activity_id,
            "user_session": user_session
        })
        
        if existing:
            return {"message": "Déjà dans les favoris", "is_favorite": True}
        
        favorite = Favorite(
            activity_id=activity_id,
            user_session=user_session
        )
        
        favorite_dict = favorite.dict()
        favorite_dict['created_at'] = favorite_dict['created_at'].isoformat()
        
        await db.favorites.insert_one(favorite_dict)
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
        favorites = await db.favorites.find({"user_session": user_session}).to_list(1000)
        return {"favorites": [fav["activity_id"] for fav in favorites]}
    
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
        feedback_list = await db.feedback.find({"activity_id": activity_id}).to_list(100)
        
        # Calculate average rating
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
            "feedback": [
                {
                    "rating": f["rating"],
                    "comment": f.get("comment", ""),
                    "created_at": f["created_at"]
                }
                for f in feedback_list
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_activity_rating(activity_id: str):
    """Update activity rating in cache/database"""
    try:
        feedback_list = await db.feedback.find({"activity_id": activity_id}).to_list(1000)
        
        if feedback_list:
            ratings = [f["rating"] for f in feedback_list]
            average_rating = sum(ratings) / len(ratings)
            rating_count = len(ratings)
            
            # Store in a separate activities_ratings collection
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

# Translation endpoint for dynamic content
@api_router.post("/translate")
async def translate_text(text: str, target_language: str = "fr"):
    try:
        if target_language == "fr":
            return {"translated_text": text}  # Already in French
        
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