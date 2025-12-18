"""
🏆 GOLDEN SET MANAGER - Gestion des images de référence par catégorie

Fournit des images de fallback ultra-pertinentes pour chaque catégorie.
En attendant un vrai Golden Set Cloudinary, utilise des placeholders Unsplash/Pexels.

Structure Cloudinary cible : 
https://res.cloudinary.com/dtzdckq9h/image/upload/v1/golden/{category}/{slug}.jpg
"""

import logging
from typing import Dict, List, Optional
from config import CLOUDINARY_CLOUD_NAME

logger = logging.getLogger(__name__)

# Cloudinary base URL
CLOUDINARY_BASE_URL = f"https://res.cloudinary.com/{CLOUDINARY_CLOUD_NAME}/image/upload/v1"

# ============================================================================
# GOLDEN SET - IMAGES DE RÉFÉRENCE PAR CATÉGORIE
# ============================================================================

# Structure : category -> List[Dict[url, description, is_placeholder]]
GOLDEN_SET: Dict[str, List[Dict]] = {
    
    "shopping": [
        {
            "url": "https://images.unsplash.com/photo-1555529669-e69e7aa0ba9a",  # Modern shopping mall
            "description": "Modern shopping mall interior with multiple storefronts and shoppers",
            "photographer": "Hanson Lu",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1567958451986-2de427a4a0be",  # Shopping street
            "description": "Shopping street with retail stores and visible signage",
            "photographer": "Artificial Photography",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1519817650390-64a93db51149",  # Shopping center
            "description": "Shopping center with boutiques and commercial displays",
            "photographer": "Artificial Photography",
            "source": "unsplash",
            "is_placeholder": True
        }
    ],
    
    "gastronomie": [
        {
            "url": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1",  # Restaurant interior
            "description": "Restaurant interior with set tables and dining atmosphere",
            "photographer": "Jay Wennington",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1504674900247-0877df9cc836",  # Food plates
            "description": "Gourmet food plates in restaurant setting",
            "photographer": "Ella Olsson",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1543086943-e0e4b8e6c8a8",  # Food market
            "description": "Traditional food market with fresh products and vendors",
            "photographer": "Peter Dawn",
            "source": "unsplash",
            "is_placeholder": True
        }
    ],
    
    "culture": [
        {
            "url": "https://images.unsplash.com/photo-1582555172866-f73bb12a2ab3",  # Museum interior
            "description": "Museum interior with exhibition halls and artworks",
            "photographer": "Birmingham Museums Trust",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1518998053901-5348d3961a04",  # Historic monument
            "description": "Historic monument with distinctive architecture",
            "photographer": "Patrick Robert Doyle",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1514905552197-0610a4d8fd73",  # Cultural building
            "description": "Cultural building facade with iconic architecture",
            "photographer": "Anne Nygård",
            "source": "unsplash",
            "is_placeholder": True
        }
    ],
    
    "nature": [
        {
            "url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e",  # Forest trail
            "description": "Forest trail with lush vegetation and natural scenery",
            "photographer": "Casey Horner",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1519331379826-f10be5486c6f",  # Urban park
            "description": "Urban park with trees, paths and green spaces",
            "photographer": "Vidar Nordli-Mathisen",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1585320806297-9794b3e4eeae",  # Botanical garden
            "description": "Botanical garden with diverse plants and flowers",
            "photographer": "Annie Spratt",
            "source": "unsplash",
            "is_placeholder": True
        }
    ],
    
    "plage": [
        {
            "url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e",  # Beach paradise
            "description": "Beautiful beach with sand, sea and clear water",
            "photographer": "Sean Oulashin",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1473496169904-658ba7c44d8a",  # Seaside
            "description": "Seaside view with beach umbrellas and ocean",
            "photographer": "Oliver Sjöström",
            "source": "unsplash",
            "is_placeholder": True
        },
        {
            "url": "https://images.unsplash.com/photo-1519046904884-53103b34b206",  # Beach coast
            "description": "Coastal beach with waves and sandy shore",
            "photographer": "Nattu Adnan",
            "source": "unsplash",
            "is_placeholder": True
        }
    ],
    
    # ============================================================================
    # 🧘 BIEN-ÊTRE & LIFESTYLE - Golden Sets
    # ============================================================================
    
    "yoga_meditation": [
        {"url": "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b", "description": "Yoga practice outdoors with mat and peaceful atmosphere", "photographer": "Kike Vega", "source": "unsplash", "is_placeholder": True},
        {"url": "https://images.unsplash.com/photo-1506126613408-eca07ce68773", "description": "Meditation in serene studio setting", "photographer": "Jared Rice", "source": "unsplash", "is_placeholder": True}
    ],
    
    "spa_thermal": [
        {"url": "https://images.unsplash.com/photo-1540555700478-4be289fbecef", "description": "Spa thermal pool with relaxing atmosphere", "photographer": "Remi Yuan", "source": "unsplash", "is_placeholder": True},
        {"url": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874", "description": "Wellness spa interior with treatment area", "photographer": "Toa Heftiba", "source": "unsplash", "is_placeholder": True}
    ],
    
    "wellness_retreat": [
        {"url": "https://images.unsplash.com/photo-1545389336-cf090694435e", "description": "Wellness retreat center in natural setting", "photographer": "The Honest Company", "source": "unsplash", "is_placeholder": True}
    ],
    
    "fitness_outdoor": [
        {"url": "https://images.unsplash.com/photo-1517836357463-d25dfeac3438", "description": "Outdoor fitness equipment in park", "photographer": "Meghan Holmes", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🎶 CULTURE & ÉVÉNEMENTS - Golden Sets
    # ============================================================================
    
    "concerts_festivals": [
        {"url": "https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3", "description": "Outdoor music festival with crowd and stage", "photographer": "Hanny Naibaho", "source": "unsplash", "is_placeholder": True},
        {"url": "https://images.unsplash.com/photo-1459749411175-04bf5292ceea", "description": "Concert stage with lights and performers", "photographer": "Marcela Laskoski", "source": "unsplash", "is_placeholder": True}
    ],
    
    "theatre_shows": [
        {"url": "https://images.unsplash.com/photo-1503095396549-807759245b35", "description": "Theatre interior with stage and seats", "photographer": "Denise Jans", "source": "unsplash", "is_placeholder": True}
    ],
    
    "live_music": [
        {"url": "https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4", "description": "Live music performance in intimate venue", "photographer": "Alexander Popov", "source": "unsplash", "is_placeholder": True}
    ],
    
    "street_performance": [
        {"url": "https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae", "description": "Street performer with audience in public space", "photographer": "Yannis H", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🍸 VIE NOCTURNE - Golden Sets
    # ============================================================================
    
    "bars_pubs": [
        {"url": "https://images.unsplash.com/photo-1572116469696-31de0f17cc34", "description": "Bar interior with counter and warm atmosphere", "photographer": "Luca Bravo", "source": "unsplash", "is_placeholder": True},
        {"url": "https://images.unsplash.com/photo-1566417713940-fe7c737a9ef2", "description": "Cozy pub with traditional ambiance", "photographer": "Ambitious Creative", "source": "unsplash", "is_placeholder": True}
    ],
    
    "cocktail_bars": [
        {"url": "https://images.unsplash.com/photo-1514933651103-005eec06c04b", "description": "Elegant cocktail bar with sophisticated drinks", "photographer": "Giovanna Gomes", "source": "unsplash", "is_placeholder": True}
    ],
    
    "nightclubs": [
        {"url": "https://images.unsplash.com/photo-1566737236500-c8ac43014a67", "description": "Nightclub with dance floor and DJ booth", "photographer": "Mauricio Mascaro", "source": "unsplash", "is_placeholder": True}
    ],
    
    "rooftop_bars": [
        {"url": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5", "description": "Rooftop bar with city skyline view", "photographer": "Dan Gold", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🧒 FAMILLE & ENFANTS - Golden Sets
    # ============================================================================
    
    "kids_workshops": [
        {"url": "https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9", "description": "Children creative workshop with activities", "photographer": "Ryan Fields", "source": "unsplash", "is_placeholder": True}
    ],
    
    "playgrounds": [
        {"url": "https://images.unsplash.com/photo-1580582932707-520aed937b7b", "description": "Outdoor playground with equipment and play area", "photographer": "Robert Collins", "source": "unsplash", "is_placeholder": True}
    ],
    
    "theme_parks": [
        {"url": "https://images.unsplash.com/photo-1509099863731-ef4bff19e808", "description": "Theme park with rides and attractions", "photographer": "Hello I'm Nik", "source": "unsplash", "is_placeholder": True}
    ],
    
    "zoos_aquariums": [
        {"url": "https://images.unsplash.com/photo-1535591273668-578e31182c4f", "description": "Aquarium with marine life and viewing area", "photographer": "David Clode", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🛍️ SHOPPING & ARTISANAT - Golden Sets
    # ============================================================================
    
    "local_shops": [
        {"url": "https://images.unsplash.com/photo-1441986300917-64674bd600d8", "description": "Local independent shop storefront", "photographer": "Mike Petrucci", "source": "unsplash", "is_placeholder": True}
    ],
    
    "artisan_markets": [
        {"url": "https://images.unsplash.com/photo-1504805572947-34fad45aed93", "description": "Artisan market with handmade crafts and stalls", "photographer": "Clark Street Mercantile", "source": "unsplash", "is_placeholder": True}
    ],
    
    "souvenirs_crafts": [
        {"url": "https://images.unsplash.com/photo-1590736969955-71cc94901144", "description": "Souvenir shop with local crafts", "photographer": "Katya Austin", "source": "unsplash", "is_placeholder": True}
    ],
    
    "luxury_fashion": [
        {"url": "https://images.unsplash.com/photo-1441984904996-e0b6ba687e04", "description": "Luxury fashion boutique interior", "photographer": "Artificial Photography", "source": "unsplash", "is_placeholder": True}
    ],
    
    "concept_stores": [
        {"url": "https://images.unsplash.com/photo-1555421689-d68471e189f2", "description": "Modern concept store with curated design", "photographer": "Annie Spratt", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🌍 EXPÉRIENCES & TOURISME ALTERNATIF - Golden Sets
    # ============================================================================
    
    "guided_local_tours": [
        {"url": "https://images.unsplash.com/photo-1526772662000-3f88f10405ff", "description": "Guided walking tour with group and guide", "photographer": "Maarten van den Heuvel", "source": "unsplash", "is_placeholder": True}
    ],
    
    "local_classes": [
        {"url": "https://images.unsplash.com/photo-1556909114-f6e7ad7d3136", "description": "Cooking class with participants", "photographer": "Conscious Design", "source": "unsplash", "is_placeholder": True}
    ],
    
    "volunteering": [
        {"url": "https://images.unsplash.com/photo-1559027615-cd4628902d4a", "description": "Volunteer community project teamwork", "photographer": "Priscilla Du Preez", "source": "unsplash", "is_placeholder": True}
    ],
    
    "sustainable_tourism": [
        {"url": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09", "description": "Sustainable eco-tourism in nature", "photographer": "Igor Son", "source": "unsplash", "is_placeholder": True}
    ],
    
    "digital_nomads": [
        {"url": "https://images.unsplash.com/photo-1556761175-4b46a572b786", "description": "Coworking space for digital nomads", "photographer": "CoWomen", "source": "unsplash", "is_placeholder": True}
    ],
    
    # ============================================================================
    # 🚐 VOYAGE & EXPLORATION - Golden Sets
    # ============================================================================
    
    "road_trips": [
        {"url": "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800", "description": "Scenic road through beautiful landscape", "photographer": "Galen Crout", "source": "unsplash", "is_placeholder": True}
    ],
    
    "van_life": [
        {"url": "https://images.unsplash.com/photo-1527786356703-4b100091cd2c", "description": "Van life interior with cozy setup", "photographer": "S Migaj", "source": "unsplash", "is_placeholder": True}
    ],
    
    "scenic_routes": [
        {"url": "https://images.unsplash.com/photo-1513836279014-a89f7a76ae86", "description": "Panoramic scenic route with mountain views", "photographer": "Dino Reichmuth", "source": "unsplash", "is_placeholder": True}
    ],
    
    "travel_photography": [
        {"url": "https://images.unsplash.com/photo-1488646953014-85cb44e25828", "description": "Iconic travel photography location", "photographer": "Joseph Barrientos", "source": "unsplash", "is_placeholder": True}
    ],
    
    "slow_travel": [
        {"url": "https://images.unsplash.com/photo-1530789253388-582c481c54b0", "description": "Peaceful slow travel destination", "photographer": "Timo Stern", "source": "unsplash", "is_placeholder": True}
    ]
}

# ============================================================================
# FONCTIONS D'ACCÈS AU GOLDEN SET
# ============================================================================

def get_golden_set_for_category(category: str) -> List[Dict]:
    """
    Récupère les images du Golden Set pour une catégorie donnée.
    
    Returns:
        Liste d'images de référence avec métadonnées
    """
    category_lower = category.lower().strip()
    
    images = GOLDEN_SET.get(category_lower, [])
    
    if images:
        # Log si on utilise un placeholder
        if images[0].get('is_placeholder', False):
            logger.warning(f"⚠️ PLACEHOLDER: Using Unsplash/Pexels reference images for category '{category}'. "
                          f"Replace with Cloudinary Golden Set when available.")
    
    return images

def get_golden_image_for_category(category: str, index: int = 0) -> Optional[Dict]:
    """
    Récupère UNE image spécifique du Golden Set.
    
    Args:
        category: Nom de la catégorie
        index: Index de l'image (0 par défaut = meilleure image)
    
    Returns:
        Dictionnaire avec url, description, etc. ou None
    """
    images = get_golden_set_for_category(category)
    
    if not images:
        return None
    
    # S'assurer que l'index est valide
    if index < 0 or index >= len(images):
        index = 0
    
    return images[index]

def get_best_golden_image(category: str) -> Optional[str]:
    """
    Récupère l'URL de la MEILLEURE image du Golden Set pour une catégorie.
    Utilisé comme fallback ultime.
    
    Returns:
        URL de l'image ou None
    """
    image = get_golden_image_for_category(category, index=0)
    return image['url'] if image else None

def has_golden_set(category: str) -> bool:
    """Vérifie si une catégorie a un Golden Set disponible."""
    return len(get_golden_set_for_category(category)) > 0

def get_supported_categories() -> List[str]:
    """Retourne la liste des catégories ayant un Golden Set."""
    return list(GOLDEN_SET.keys())

# ============================================================================
# CONVERSION VERS CLOUDINARY (FUTURE)
# ============================================================================

def get_cloudinary_golden_url(category: str, slug: str) -> str:
    """
    Construit l'URL Cloudinary pour une image du Golden Set.
    
    Args:
        category: Catégorie (ex: "shopping")
        slug: Nom du fichier (ex: "modern-mall-interior")
    
    Returns:
        URL Cloudinary complète
    
    Example:
        >>> get_cloudinary_golden_url("shopping", "modern-mall-interior")
        'https://res.cloudinary.com/dtzdckq9h/image/upload/v1/golden/shopping/modern-mall-interior.jpg'
    """
    return f"{CLOUDINARY_BASE_URL}/golden/{category}/{slug}.jpg"

def migrate_to_cloudinary_golden_set(category: str, cloudinary_images: List[Dict]):
    """
    Remplace les placeholders par des vraies URLs Cloudinary.
    À utiliser progressivement quand les images sont uploadées.
    
    Args:
        category: Catégorie à mettre à jour
        cloudinary_images: Liste de dicts avec 'slug', 'description', etc.
    
    Example:
        migrate_to_cloudinary_golden_set("shopping", [
            {
                "slug": "modern-mall-interior",
                "description": "Modern shopping mall with stores",
                "photographer": "Team",
                "source": "cloudinary"
            }
        ])
    """
    golden_images = []
    
    for img in cloudinary_images:
        golden_images.append({
            "url": get_cloudinary_golden_url(category, img['slug']),
            "description": img['description'],
            "photographer": img.get('photographer', 'Team'),
            "source": "cloudinary",
            "is_placeholder": False
        })
    
    GOLDEN_SET[category] = golden_images
    logger.info(f"✅ Golden Set for '{category}' migrated to Cloudinary ({len(golden_images)} images)")

# ============================================================================
# STATISTIQUES
# ============================================================================

def get_golden_set_stats() -> Dict:
    """Retourne des statistiques sur le Golden Set."""
    stats = {
        "total_categories": len(GOLDEN_SET),
        "total_images": sum(len(images) for images in GOLDEN_SET.values()),
        "placeholder_categories": sum(
            1 for images in GOLDEN_SET.values() 
            if images and images[0].get('is_placeholder', False)
        ),
        "cloudinary_categories": sum(
            1 for images in GOLDEN_SET.values() 
            if images and not images[0].get('is_placeholder', False)
        )
    }
    
    stats["categories"] = {}
    for category, images in GOLDEN_SET.items():
        stats["categories"][category] = {
            "count": len(images),
            "is_placeholder": images[0].get('is_placeholder', False) if images else False
        }
    
    return stats
