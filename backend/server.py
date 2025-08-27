from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
from emergentintegrations.llm.chat import LlmChat, UserMessage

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

class UserProfile(BaseModel):
    travelers_count: int
    has_children: bool
    interests: List[str]

class GenerateActivitiesRequest(BaseModel):
    destination: str
    profile: UserProfile

class GenerateActivitiesResponse(BaseModel):
    activities: List[Activity]

class Favorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    activity_id: str
    user_session: str
    created_at: datetime = Field(default_factory=lambda: datetime.now())

# Initialize LLM Chat
llm_chat = LlmChat(
    api_key=os.environ.get('EMERGENT_LLM_KEY'),
    session_id="triptease-activities",
    system_message="Tu es un expert en voyage qui génère des activités touristiques personnalisées. Réponds toujours en JSON valide avec exactement le format demandé."
).with_model("openai", "gpt-4o-mini")

# Sample travel images
TRAVEL_IMAGES = [
    "https://images.unsplash.com/photo-1614088459293-5669fadc3448?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwxfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
    "https://images.unsplash.com/photo-1584467541268-b040f83be3fd?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwyfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
    "https://images.unsplash.com/photo-1525849306000-cc26ceb5c1d7?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHwzfHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
    "https://images.unsplash.com/photo-1682685797857-97de838c192e?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NjZ8MHwxfHNlYXJjaHw0fHx0cmF2ZWwlMjBkZXN0aW5hdGlvbnxlbnwwfHx8fDE3NTYzMDc1MjJ8MA&ixlib=rb-4.1.0&q=85",
    "https://images.pexels.com/photos/2662116/pexels-photo-2662116.jpeg",
    "https://images.pexels.com/photos/2166553/pexels-photo-2166553.jpeg",
    "https://images.unsplash.com/photo-1649895057636-1208a2f9d6dd?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzB8MHwxfHNlYXJjaHwyfHxzY2VuaWMlMjBsYW5kc2NhcGV8ZW58MHx8fHwxNzU2MzA3NTQ3fDA&ixlib=rb-4.1.0&q=85",
    "https://images.pexels.com/photos/33628180/pexels-photo-33628180.jpeg"
]

@api_router.get("/")
async def root():
    return {"message": "Bienvenue sur TRIPTEASE API"}

@api_router.post("/generate-activities", response_model=GenerateActivitiesResponse)
async def generate_activities(request: GenerateActivitiesRequest):
    try:
        # Build prompt based on user profile
        interests_text = ", ".join(request.profile.interests)
        children_text = "avec enfants" if request.profile.has_children else "sans enfants"
        
        prompt = f"""
        IMPORTANT: Réponds UNIQUEMENT avec du JSON valide, sans texte explicatif.

        Génère exactement 6 activités touristiques pour {request.destination}.
        Profil: {request.profile.travelers_count} voyageur(s), {children_text}
        Intérêts: {interests_text}
        
        Format JSON requis (réponds SEULEMENT avec ce JSON):
        {{
            "activities": [
                {{
                    "title": "Nom de l'activité",
                    "description": "Description courte (max 100 caractères)",
                    "category": "culture|gastronomie|sport|nature|détente|vie nocturne",
                    "coordinates": [latitude, longitude],
                    "distance_from_center": 5.2
                }}
            ]
        }}
        
        Contraintes:
        - Coordonnées réelles pour {request.destination}
        - Catégories correspondant aux intérêts: {interests_text}
        - Activités adaptées au profil (enfants: {children_text})
        - Distance en km du centre-ville
        - RÉPONSE UNIQUEMENT EN JSON, PAS DE TEXTE SUPPLÉMENTAIRE
        """
        
        message = UserMessage(text=prompt)
        response = await llm_chat.send_message(message)
        
        # Parse AI response
        import json
        ai_data = json.loads(response)
        
        activities = []
        for i, activity_data in enumerate(ai_data["activities"]):
            activity = Activity(
                title=activity_data["title"],
                description=activity_data["description"],
                category=activity_data["category"],
                image_url=TRAVEL_IMAGES[i % len(TRAVEL_IMAGES)],
                city=request.destination.split(",")[0].strip(),
                country=request.destination.split(",")[-1].strip() if "," in request.destination else request.destination,
                coordinates=activity_data["coordinates"],
                distance_from_center=activity_data["distance_from_center"]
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
        
        await db.favorites.insert_one(favorite.dict())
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