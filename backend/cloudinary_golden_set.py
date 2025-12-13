"""
⭐ CLOUDINARY GOLDEN SET - Images pré-validées de haute qualité

Ce module gère un ensemble d'images "gold standard" uploadées sur Cloudinary
pour les monuments et lieux les plus populaires.

Principe : Pour les destinations très demandées (Sydney, Paris, etc.),
on stocke 3-5 images pré-validées de très haute qualité sur Cloudinary.
Cela garantit une pertinence parfaite et des temps de chargement rapides.

Auteur: Emergent AI
Date: Décembre 2025
"""

import os
import logging
from typing import Dict, List, Optional
import cloudinary
import cloudinary.uploader
import cloudinary.api

logger = logging.getLogger(__name__)

# Configuration Cloudinary
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME', '')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY', '')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET', '')

# Configuration
if CLOUDINARY_CLOUD_NAME and CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET:
    cloudinary.config(
        cloud_name=CLOUDINARY_CLOUD_NAME,
        api_key=CLOUDINARY_API_KEY,
        api_secret=CLOUDINARY_API_SECRET,
        secure=True
    )


# 🏛️ GOLDEN SET DATABASE
# Format: {landmark_key: [{url, title, photographer, validated_date}, ...]}
GOLDEN_SET = {
    # 🇦🇺 AUSTRALIE - Sydney
    "sydney_opera_house": [
        {
            "source_url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9",
            "title": "Sydney Opera House - Iconic Sails View",
            "description": "Vue emblématique des voiles blanches de l'Opéra de Sydney",
            "photographer": "Unsplash",
            "quality_score": 100,
            "validated": True
        },
        {
            "source_url": "https://images.unsplash.com/photo-1523059623039-a9ed027e7fad",
            "title": "Sydney Opera House - Harbour View",
            "description": "Opéra de Sydney avec vue sur le port",
            "photographer": "Unsplash",
            "quality_score": 98,
            "validated": True
        },
        {
            "source_url": "https://images.unsplash.com/photo-1549180030-48bf079fb38a",
            "title": "Sydney Opera House - Sunset",
            "description": "Opéra de Sydney au coucher du soleil",
            "photographer": "Unsplash",
            "quality_score": 95,
            "validated": True
        }
    ],
    
    "sydney_harbour_bridge": [
        {
            "source_url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9",
            "title": "Sydney Harbour Bridge - Steel Arch",
            "description": "Vue panoramique du Harbour Bridge",
            "photographer": "Unsplash",
            "quality_score": 100,
            "validated": True
        }
    ],
    
    # 🇫🇷 FRANCE - Paris
    "tour_eiffel": [
        {
            "source_url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f",
            "title": "Eiffel Tower - Champ de Mars View",
            "description": "Tour Eiffel vue depuis le Champ de Mars",
            "photographer": "Unsplash",
            "quality_score": 100,
            "validated": True
        },
        {
            "source_url": "https://images.unsplash.com/photo-1543349689-9a4d426bee8e",
            "title": "Eiffel Tower - Night Lights",
            "description": "Tour Eiffel illuminée de nuit",
            "photographer": "Unsplash",
            "quality_score": 98,
            "validated": True
        }
    ],
    
    "musée_du_louvre": [
        {
            "source_url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a",
            "title": "Louvre Pyramid - Glass Architecture",
            "description": "Pyramide du Louvre en verre",
            "photographer": "Unsplash",
            "quality_score": 100,
            "validated": True
        }
    ],
    
    # 🇲🇦 MAROC - Marrakech
    "place_jemaa_el-fna": [
        {
            "source_url": "https://images.unsplash.com/photo-1597212618440-806262de4f6b",
            "title": "Jemaa el-Fna Square - Market",
            "description": "Place Jemaa el-Fna à Marrakech",
            "photographer": "Unsplash",
            "quality_score": 95,
            "validated": True
        }
    ],
    
    "jardin_majorelle": [
        {
            "source_url": "https://images.unsplash.com/photo-1558002038-1055907df827",
            "title": "Majorelle Garden - Blue Villa",
            "description": "Jardin Majorelle avec villa bleue",
            "photographer": "Unsplash",
            "quality_score": 100,
            "validated": True
        }
    ]
}


def get_golden_image(landmark_key: str, index: int = 0) -> Optional[Dict]:
    """
    Récupère une image du Golden Set pour un landmark
    
    Args:
        landmark_key: Clé du landmark (ex: "sydney_opera_house")
        index: Index de l'image (0 = meilleure, 1 = deuxième meilleure, etc.)
        
    Returns:
        Dict avec url, title, description ou None
    """
    landmark_key_normalized = landmark_key.lower().replace(" ", "_").replace("-", "_")
    
    if landmark_key_normalized in GOLDEN_SET:
        images = GOLDEN_SET[landmark_key_normalized]
        if 0 <= index < len(images):
            image_data = images[index]
            logger.info(f"  ⭐ Using Golden Set image for {landmark_key} (quality: {image_data['quality_score']})")
            return {
                "url": image_data["source_url"],
                "title": image_data["title"],
                "description": image_data["description"],
                "photographer": image_data["photographer"],
                "quality_score": image_data["quality_score"],
                "source": "golden_set",
                "validated": True
            }
    
    return None


def has_golden_images(landmark_key: str) -> bool:
    """Vérifie si un landmark a des images dans le Golden Set"""
    landmark_key_normalized = landmark_key.lower().replace(" ", "_").replace("-", "_")
    return landmark_key_normalized in GOLDEN_SET


def get_all_golden_images(landmark_key: str) -> List[Dict]:
    """Récupère toutes les images disponibles pour un landmark"""
    landmark_key_normalized = landmark_key.lower().replace(" ", "_").replace("-", "_")
    
    if landmark_key_normalized in GOLDEN_SET:
        return [
            {
                "url": img["source_url"],
                "title": img["title"],
                "description": img["description"],
                "photographer": img["photographer"],
                "quality_score": img["quality_score"],
                "source": "golden_set",
                "validated": True
            }
            for img in GOLDEN_SET[landmark_key_normalized]
        ]
    
    return []


async def upload_to_cloudinary(source_url: str, public_id: str) -> Optional[str]:
    """
    Upload une image sur Cloudinary pour mise en cache permanente
    
    Args:
        source_url: URL source de l'image
        public_id: ID public pour Cloudinary (ex: "landmarks/sydney_opera_house_1")
        
    Returns:
        URL Cloudinary ou None si échec
    """
    if not CLOUDINARY_CLOUD_NAME:
        logger.warning("Cloudinary not configured, skipping upload")
        return None
    
    try:
        result = cloudinary.uploader.upload(
            source_url,
            public_id=public_id,
            folder="golden_set",
            overwrite=False,
            resource_type="image",
            quality="auto:best",
            fetch_format="auto"
        )
        
        cloudinary_url = result.get('secure_url')
        logger.info(f"  ☁️ Uploaded to Cloudinary: {public_id}")
        return cloudinary_url
        
    except Exception as e:
        logger.error(f"Error uploading to Cloudinary: {e}")
        return None


def get_golden_set_stats() -> Dict:
    """Retourne des statistiques sur le Golden Set"""
    total_images = sum(len(images) for images in GOLDEN_SET.values())
    total_landmarks = len(GOLDEN_SET)
    
    landmarks_by_city = {}
    for landmark_key, images in GOLDEN_SET.items():
        # Extraire la ville (simplifié)
        if "sydney" in landmark_key:
            city = "Sydney"
        elif "paris" in landmark_key or "eiffel" in landmark_key or "louvre" in landmark_key:
            city = "Paris"
        elif "marrakech" in landmark_key or "jemaa" in landmark_key or "majorelle" in landmark_key:
            city = "Marrakech"
        else:
            city = "Other"
        
        if city not in landmarks_by_city:
            landmarks_by_city[city] = 0
        landmarks_by_city[city] += len(images)
    
    return {
        "total_landmarks": total_landmarks,
        "total_images": total_images,
        "average_images_per_landmark": round(total_images / total_landmarks, 1),
        "landmarks_by_city": landmarks_by_city
    }


# Pour debug/admin
if __name__ == "__main__":
    stats = get_golden_set_stats()
    print("\n⭐ GOLDEN SET STATISTICS")
    print(f"Total Landmarks: {stats['total_landmarks']}")
    print(f"Total Images: {stats['total_images']}")
    print(f"Avg Images/Landmark: {stats['average_images_per_landmark']}")
    print(f"\nBy City:")
    for city, count in stats['landmarks_by_city'].items():
        print(f"  {city}: {count} images")
