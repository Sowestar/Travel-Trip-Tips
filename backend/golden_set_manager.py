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
