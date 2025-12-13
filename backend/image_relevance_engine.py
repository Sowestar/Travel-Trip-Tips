"""
🎯 IMAGE RELEVANCE ENGINE - Moteur de Pertinence Centralisé

SEULE porte d'entrée pour toute sélection d'image d'activité.
Garantit la cohérence entre l'image et l'activité/contexte géographique.

Auteur: Emergent AI
Date: Décembre 2025
"""

import logging
from typing import Dict, Optional, List, Tuple
import asyncio

# Import de tous les systèmes
from ultimate_image_orchestrator import get_ultimate_activity_image
from image_hard_filters import ImageHardFilters
from landmark_aliases import find_landmark_match

logger = logging.getLogger(__name__)

# 🎨 Images par défaut par catégorie (Cloudinary URLs de haute qualité)
DEFAULT_IMAGES_BY_CATEGORY = {
    "culture": "https://images.unsplash.com/photo-1564399580075-5c7d11b3aa3a?w=1200&q=80",  # Bibliothèque/centre culturel
    "parc": "https://images.unsplash.com/photo-1571863533956-01c88e79957e?w=1200&q=80",  # Parc urbain
    "nature": "https://images.unsplash.com/photo-1571863533956-01c88e79957e?w=1200&q=80",  # Nature urbaine
    "gastronomie": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=1200&q=80",  # Marché/nourriture
    "marché": "https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=1200&q=80",  # Marché urbain
    "mairie": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=1200&q=80",  # Bâtiment municipal
    "centre_culturel": "https://images.unsplash.com/photo-1564399580075-5c7d11b3aa3a?w=1200&q=80",  # Centre culturel
    "musée": "https://images.unsplash.com/photo-1564399580075-5c7d11b3aa3a?w=1200&q=80",  # Musée
    "quartier": "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=1200&q=80",  # Quartier résidentiel
    "default": "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1200&q=80"  # Voyage générique
}

# 🚫 Mots-clés d'exclusion par contexte
CONTEXT_EXCLUSIONS = {
    "banlieue": [
        "mountain", "montagne", "alpine", "alpes", "peak", "sommet",
        "desert", "désert", "tropical beach", "plage tropicale",
        "highway", "autoroute", "freeway", "traffic jam", "embouteillage",
        "jungle", "forest dense", "forêt dense", "savanna", "savane"
    ],
    "ville": [
        "mountain peak", "sommet montagneux", "alpine landscape",
        "desert dunes", "dunes de sable", "tropical island",
        "wild nature", "nature sauvage", "wilderness"
    ]
}

# 🏙️ Types de lieux urbains qui DOIVENT avoir des images urbaines
URBAN_ACTIVITY_TYPES = [
    "centre culturel", "cultural center", "centro cultural",
    "mairie", "town hall", "city hall", "ayuntamiento",
    "marché", "market", "mercado", "markt",
    "quartier", "neighborhood", "barrio", "viertel",
    "bibliothèque", "library", "biblioteca",
    "salle", "hall", "sala"
]


class ImageRelevanceEngine:
    """
    Moteur centralisé de pertinence d'images
    SEULE entrée pour toute sélection d'image d'activité
    """
    
    @staticmethod
    def _detect_context_type(city: str, country: str, title: str, description: str) -> str:
        """
        Détecte le type de contexte géographique
        Returns: "banlieue", "ville", "montagne", "plage", "campagne"
        """
        title_lower = title.lower()
        desc_lower = description.lower()
        city_lower = city.lower()
        
        # Banlieues connues de Paris
        banlieues_paris = ["romainville", "montreuil", "pantin", "bagnolet", "noisy", "bobigny", 
                          "bondy", "saint-denis", "aubervilliers", "drancy"]
        
        if any(b in city_lower for b in banlieues_paris):
            return "banlieue"
        
        # Villes moyennes/petites
        if "romainville" in city_lower or "ville" in title_lower:
            return "ville"
        
        # Si c'est une capitale ou grande ville connue
        grandes_villes = ["paris", "london", "rome", "barcelona", "berlin", "madrid", "sydney"]
        if any(v in city_lower for v in grandes_villes):
            return "ville"
        
        # Par défaut, considérer comme ville
        return "ville"
    
    @staticmethod
    def _is_urban_activity(title: str, description: str, tags: List[str]) -> bool:
        """
        Détermine si l'activité est de type urbain
        (centre culturel, mairie, marché, etc.)
        """
        title_lower = title.lower()
        desc_lower = description.lower()
        
        for urban_type in URBAN_ACTIVITY_TYPES:
            if urban_type in title_lower or urban_type in desc_lower:
                return True
        
        for tag in tags:
            if tag.lower() in URBAN_ACTIVITY_TYPES:
                return True
        
        return False
    
    @staticmethod
    def _check_context_coherence(
        image_description: str,
        context_type: str,
        activity_type: str
    ) -> Tuple[bool, int, str]:
        """
        Vérifie la cohérence entre l'image et le contexte
        
        Returns:
            (is_coherent: bool, penalty_score: int, reason: str)
        """
        desc_lower = image_description.lower()
        
        # Récupérer les exclusions pour ce contexte
        exclusions = CONTEXT_EXCLUSIONS.get(context_type, [])
        
        # Vérifier si l'image contient des éléments exclus
        for exclusion in exclusions:
            if exclusion in desc_lower:
                return False, -100, f"❌ Contexte incohérent: '{exclusion}' détecté pour contexte '{context_type}'"
        
        # Bonus si c'est cohérent
        if context_type == "banlieue" or context_type == "ville":
            if any(word in desc_lower for word in ["urban", "urbain", "city", "ville", "street", "rue", "building", "bâtiment"]):
                return True, 15, "✅ Contexte urbain cohérent"
        
        return True, 0, "✅ Pas d'incohérence détectée"
    
    @staticmethod
    async def select_best_image(
        title: str,
        description: str,
        city: str,
        country: str,
        category: str,
        tags: List[str] = None,
        diversity_index: int = 0
    ) -> Dict:
        """
        FONCTION PRINCIPALE - Seule entrée pour sélection d'image
        
        Args:
            title: Titre de l'activité
            description: Description de l'activité
            city: Ville
            country: Pays
            category: Catégorie (culture, nature, gastronomie, etc.)
            tags: Tags spécifiques (parc, marché, centre culturel, etc.)
            diversity_index: Index pour diversité (0, 1, 2...)
            
        Returns:
            {
                "url": str,  # URL finale de l'image
                "cloudinary_url": str,  # URL Cloudinary (même si pas uploadée)
                "source": str,  # "golden_set", "ultimate_pipeline", "default_fallback"
                "confidence": int,  # Score 0-100
                "quality_score": int,  # Score qualité 0-100
                "relevance_score": int,  # Score pertinence 0-100
                "reason": str,  # Raison de la sélection
                "is_default": bool  # True si image par défaut utilisée
            }
        """
        if tags is None:
            tags = []
        
        logger.info(f"\n{'='*100}")
        logger.info(f"🎯 IMAGE RELEVANCE ENGINE - Sélection pour:")
        logger.info(f"   Titre: {title}")
        logger.info(f"   Lieu: {city}, {country}")
        logger.info(f"   Catégorie: {category}")
        logger.info(f"   Tags: {tags}")
        logger.info(f"{'='*100}\n")
        
        # 1️⃣ Détection du contexte géographique
        context_type = ImageRelevanceEngine._detect_context_type(city, country, title, description)
        is_urban = ImageRelevanceEngine._is_urban_activity(title, description, tags)
        
        logger.info(f"📍 Contexte détecté: {context_type}")
        logger.info(f"🏙️ Activité urbaine: {is_urban}")
        
        # 2️⃣ Appel au moteur complet (Golden Set + Vision AI + LLM)
        try:
            result = await get_ultimate_activity_image(
                activity_title=title,
                city=city,
                country=country,
                activity_category=category,
                diversity_index=diversity_index
            )
            
            # 3️⃣ Vérification de la cohérence contextuelle
            image_desc = result.get('reason', '') + ' ' + title
            is_coherent, penalty, reason = ImageRelevanceEngine._check_context_coherence(
                image_description=image_desc,
                context_type=context_type,
                activity_type=category
            )
            
            if not is_coherent:
                logger.warning(f"⚠️ Image rejetée pour incohérence contextuelle: {reason}")
                # Utiliser image par défaut
                result = ImageRelevanceEngine._get_default_image(category, tags, city, country)
                result['reason'] = f"Contexte incohérent (rejet): {reason}"
            else:
                # Ajuster le score avec la pénalité/bonus
                result['quality_score'] = min(100, result.get('quality_score', 70) + penalty)
                result['relevance_score'] = result['quality_score']
            
            # 4️⃣ Vérification du seuil minimum
            if result.get('quality_score', 0) < 75:
                logger.warning(f"⚠️ Score trop faible ({result.get('quality_score', 0)}) - Utilisation image par défaut")
                result = ImageRelevanceEngine._get_default_image(category, tags, city, country)
            
        except Exception as e:
            logger.error(f"❌ Erreur dans le moteur: {e}")
            result = ImageRelevanceEngine._get_default_image(category, tags, city, country)
        
        # 5️⃣ Logs finaux
        logger.info(f"\n{'='*100}")
        logger.info(f"✅ IMAGE SÉLECTIONNÉE:")
        logger.info(f"   URL: {result.get('url', 'N/A')[:100]}")
        logger.info(f"   Source: {result.get('source', 'N/A')}")
        logger.info(f"   Score qualité: {result.get('quality_score', 0)}/100")
        logger.info(f"   Score pertinence: {result.get('relevance_score', 0)}/100")
        logger.info(f"   Raison: {result.get('reason', 'N/A')[:150]}")
        logger.info(f"   Est défaut: {result.get('is_default', False)}")
        logger.info(f"{'='*100}\n")
        
        return result
    
    @staticmethod
    def _get_default_image(category: str, tags: List[str], city: str, country: str) -> Dict:
        """
        Retourne une image par défaut appropriée pour la catégorie
        """
        logger.info(f"🎨 Sélection image par défaut pour: {category}")
        
        # Essayer de matcher avec les tags d'abord
        for tag in tags:
            tag_lower = tag.lower()
            if tag_lower in DEFAULT_IMAGES_BY_CATEGORY:
                url = DEFAULT_IMAGES_BY_CATEGORY[tag_lower]
                logger.info(f"   ✅ Image par défaut trouvée pour tag '{tag}': {url[:80]}")
                return {
                    "url": url,
                    "cloudinary_url": url,
                    "source": "default_fallback",
                    "confidence": 60,
                    "quality_score": 75,  # Score minimum acceptable
                    "relevance_score": 75,
                    "reason": f"Image par défaut de catégorie (tag: {tag})",
                    "is_default": True
                }
        
        # Sinon, utiliser la catégorie
        category_key = category.lower().replace(" ", "_")
        url = DEFAULT_IMAGES_BY_CATEGORY.get(category_key, DEFAULT_IMAGES_BY_CATEGORY["default"])
        
        logger.info(f"   ✅ Image par défaut pour catégorie '{category}': {url[:80]}")
        
        return {
            "url": url,
            "cloudinary_url": url,
            "source": "default_fallback",
            "confidence": 60,
            "quality_score": 75,
            "relevance_score": 75,
            "reason": f"Image par défaut de catégorie '{category}'",
            "is_default": True
        }


# 🧪 Test unitaire
async def test_engine():
    """Test le moteur avec un cas problématique"""
    
    # Cas 1 : Centre culturel Romainville (doit éviter autoroutes)
    result = await ImageRelevanceEngine.select_best_image(
        title="Centre culturel Jean-Pierre Timbaud - Activités culturelles",
        description="Participez à des événements ou expositions proposés dans ce centre dynamique.",
        city="Romainville",
        country="France",
        category="culture",
        tags=["centre culturel", "exposition"]
    )
    
    print(f"\n✅ Test Romainville:")
    print(f"   URL: {result['url'][:100]}")
    print(f"   Source: {result['source']}")
    print(f"   Score: {result['quality_score']}/100")
    print(f"   Raison: {result['reason'][:100]}")


if __name__ == "__main__":
    asyncio.run(test_engine())
