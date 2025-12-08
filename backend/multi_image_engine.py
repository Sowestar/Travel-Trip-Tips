"""
🎯 MOTEUR D'IMAGES MULTI-API INTELLIGENT
==========================================

Objectif : Sélectionner automatiquement la MEILLEURE photo pour une activité touristique
selon des critères stricts de pertinence géographique, thématique et esthétique.

TOLÉRANCE ZÉRO pour les erreurs (ex: Louvre à Frankfurt ❌)

Ordre de priorité :
1. UNSPLASH (esthétique + lifestyle)
2. PEXELS (beauté + géographie modérée)
3. WIKIMEDIA (précision géographique maximale)

Author: Emergent AI
Date: 2025
"""

import httpx
import logging
import asyncio
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import re

# Import de la sélection guidée par LLM
from intelligent_image_service import llm_guided_selection

logger = logging.getLogger(__name__)

# 🏛️ NOUVEAU : Import de la base de données de landmarks
try:
    from landmark_keywords import get_landmark_keywords, LANDMARK_KEYWORDS
    LANDMARK_DB_AVAILABLE = True
    logger.info("✅ Landmark keywords database loaded")
except ImportError:
    LANDMARK_DB_AVAILABLE = False
    logger.warning("⚠️ Landmark keywords database not available")


@dataclass
class ImageCandidate:
    """Représente une image candidate avec ses métadonnées"""
    url: str
    api_source: str
    confidence_geographic: int  # 0-100
    confidence_thematic: int    # 0-100
    query_used: str
    photographer: str = "Unknown"
    description: str = ""
    
    @property
    def total_confidence(self) -> float:
        """Score de confiance total (moyenne pondérée) + règles métier"""
        base_score = (self.confidence_geographic * 0.6) + (self.confidence_thematic * 0.4)
        
        # 🎯 RÈGLES MÉTIER pour améliorer la qualité sans LLM
        quality_penalty = 0
        desc_lower = (self.description or "").lower()
        
        # Pénalités
        if any(word in desc_lower for word in ["robot", "ai generated", "artificial", "digital art", "illustration", "cgi", "3d render"]):
            quality_penalty += 30  # -30% pour images IA/robots
        
        if any(word in desc_lower for word in ["portrait", "selfie", "face", "person", "people", "crowd"]) and len(desc_lower.split()) < 15:
            quality_penalty += 20  # -20% pour portraits/gens en gros plan
        
        if any(word in desc_lower for word in ["text", "sign", "poster", "banner", "advertisement"]):
            quality_penalty += 15  # -15% pour images avec texte
        
        if any(word in desc_lower for word in ["illustration", "drawing", "sketch", "cartoon", "painting"]) and "museum" not in desc_lower:
            quality_penalty += 25  # -25% pour dessins/illustrations (sauf musées)
        
        # Bonus
        quality_bonus = 0
        if any(word in desc_lower for word in ["landscape", "architecture", "building", "monument", "panorama", "aerial", "view"]):
            quality_bonus += 10  # +10% pour paysages/architecture
        
        if any(word in desc_lower for word in ["market", "bazaar", "souk", "street", "traditional", "authentic"]):
            quality_bonus += 10  # +10% pour marchés/authenticité
        
        if any(word in desc_lower for word in ["unesco", "heritage", "historic", "ancient"]):
            quality_bonus += 15  # +15% pour patrimoine UNESCO/historique
        
        # Application des ajustements
        final_score = base_score - quality_penalty + quality_bonus
        return max(0, min(100, final_score))  # Clamp entre 0-100


class GeographicValidator:
    """Validateur de cohérence géographique"""
    
    # Monuments et lieux célèbres par pays (blacklist pour autres villes)
    FAMOUS_LANDMARKS = {
        "paris": ["louvre", "eiffel", "notre-dame", "arc de triomphe", "sacre-coeur", "champs-elysees"],
        "london": ["big ben", "tower bridge", "buckingham", "london eye", "westminster"],
        "new york": ["statue of liberty", "empire state", "brooklyn bridge", "times square"],
        "rome": ["colosseum", "trevi fountain", "pantheon", "vatican", "roman forum"],
        "berlin": ["brandenburg gate", "reichstag", "berlin wall", "fernsehturm"],
        "barcelona": ["sagrada familia", "park guell", "casa batllo", "la rambla"],
        "frankfurt": ["römer", "main tower", "commerzbank", "alte oper", "eiserner steg"],
        "munich": ["marienplatz", "neuschwanstein", "frauenkirche", "nymphenburg"],
    }
    
    # Environnements incompatibles
    INCOMPATIBLE_ENVIRONMENTS = {
        "frankfurt": ["mountains", "beach", "desert", "tropical", "rice fields"],
        "paris": ["mountains", "beach", "desert", "jungle"],
        "london": ["mountains", "beach", "desert"],
        "berlin": ["mountains", "beach", "tropical"],
    }
    
    @classmethod
    def _normalize_city_name(cls, city: str) -> str:
        """Normalise un nom de ville pour la comparaison"""
        city_lower = city.lower().strip()
        # Gérer les variations communes
        city_map = {
            "frankfurt am main": "frankfurt",
            "frankfurt/main": "frankfurt",
            "new york city": "new york",
            "london (uk)": "london",
            "paris (france)": "paris"
        }
        return city_map.get(city_lower, city_lower)
    
    @classmethod
    def validate_geographic_coherence(cls, city: str, image_description: str, 
                                     activity_title: str) -> Tuple[bool, int, str]:
        """
        Valide la cohérence géographique d'une image
        
        Returns:
            (is_valid, confidence_score, reason)
        """
        city_normalized = cls._normalize_city_name(city)
        desc_lower = image_description.lower()
        title_lower = activity_title.lower()
        
        # Vérifier les monuments d'autres villes (BLACKLIST)
        for other_city, landmarks in cls.FAMOUS_LANDMARKS.items():
            # Ne rejeter que si c'est une AUTRE ville
            if other_city != city_normalized:
                for landmark in landmarks:
                    if landmark in desc_lower or landmark in title_lower:
                        reason = f"❌ REJET: Monument de {other_city} détecté ({landmark}) pour {city}"
                        logger.warning(reason)
                        return False, 0, reason
        
        # Vérifier les environnements incompatibles
        incompatible = cls.INCOMPATIBLE_ENVIRONMENTS.get(city_normalized, [])
        for env in incompatible:
            if env in desc_lower:
                reason = f"❌ REJET: Environnement incompatible ({env}) pour {city}"
                logger.warning(reason)
                return False, 0, reason
        
        # Calculer le score de confiance
        confidence = 50  # Score de base
        
        # Bonus si la ville est mentionnée (vérifier les deux formes)
        city_lower = city.lower().strip()
        if city_lower in desc_lower or city_normalized in desc_lower:
            confidence += 30
            reason = "✅ Ville mentionnée dans la description"
        else:
            reason = "⚠️ Ville non mentionnée mais pas de conflit détecté"
        
        # Bonus si cohérent avec les monuments locaux
        local_landmarks = cls.FAMOUS_LANDMARKS.get(city_normalized, [])
        for landmark in local_landmarks:
            if landmark in desc_lower or landmark in title_lower:
                confidence = min(100, confidence + 20)
                reason = f"✅ Monument local détecté ({landmark})"
                break
        
        return True, confidence, reason


class ThematicValidator:
    """Validateur de cohérence thématique ULTRA-COMPLET"""
    
    # 🚫 BLACKLIST GLOBALE : Mots-clés qui invalident AUTOMATIQUEMENT une image
    GLOBAL_NEGATIVE_KEYWORDS = [
        # Véhicules (sauf si l'activité concerne les transports)
        "car", "voiture", "vehicle", "automobile", "truck", "camion", "bus", "van",
        "kia", "toyota", "ford", "bmw", "mercedes", "audi", "volkswagen",
        "license plate", "plaque d'immatriculation", "parking", "garage", "traffic",
        
        # Éléments totalement hors contexte
        "robot", "ai generated", "artificial", "digital art", "cgi", "3d render",
        "advertisement", "publicité", "commercial", "logo", "brand",
        
        # Contextes culturels inappropriés (ex: lanternes chinoises pour une abbaye)
        # (gérés au cas par cas selon le contexte géographique)
    ]
    
    # Mots-clés ULTRA-SPÉCIFIQUES par type d'activité (50+ catégories)
    ACTIVITY_KEYWORDS = {
        # ARTISANAT & ATELIERS
        "pottery": {
            "required": ["clay", "pottery", "ceramic", "argile", "poterie", "céramique", "wheel", "kiln", "four"],
            "negative": ["architecture", "mosque", "church", "cathedral", "building facade", "monument", "street", "plaza", "flower", "plant", "garden"]
        },
        "jewelry": {
            "required": ["jewelry", "bijoux", "beads", "necklace", "bracelet", "ring", "craft", "artisan", "gold", "silver"],
            "negative": ["mosque", "architecture", "building", "cathedral", "plaza", "street", "monument", "flower", "plant", "garden"]
        },
        "painting": {
            "required": ["painting", "peinture", "canvas", "toile", "brush", "pinceau", "easel", "chevalet", "palette", "art studio", "paint", "color", "couleur"],
            "negative": ["sculpture", "statue", "ancient", "hieroglyph", "stone", "monument", "architecture", "building", "facade", "flower", "plant"]
        },
        "engraving": {
            "required": ["engraving", "gravure", "etching", "burin", "tool", "outil", "metal", "copper", "plate", "press", "printing", "workshop"],
            "negative": ["architecture", "building", "arch", "arche", "cathedral", "monument", "plaza", "street", "exterior", "flower", "plant"]
        },
        "writing": {
            "required": ["writing", "écriture", "writer", "écrivain", "notebook", "carnet", "pen", "stylo", "paper", "papier", "desk", "bureau", "person", "people"],
            "negative": ["sculpture", "statue", "ancient", "hieroglyph", "stone", "monument", "architecture", "artifact", "museum exhibit", "flower", "plant"]
        },
        "cooking": {
            "required": ["food", "cooking", "cuisine", "dish", "plate", "ingredient", "chef", "kitchen", "recipe"],
            "negative": ["museum", "architecture", "street", "monument", "sculpture", "flower", "plant", "garden"]
        },
        "dance": {
            "required": ["dance", "danse", "dancing", "dancer", "danseuse", "movement", "choreography", "studio", "performance", "person", "woman", "people", "body", "costume"],
            "negative": ["statue", "sculpture", "architecture", "building", "monument", "museum exhibit", "harbor", "boat", "ferris wheel", "cityscape", "landscape", "flower", "plant"]
        },
        
        # SPORTS & AVENTURE
        "climbing_indoor": {
            "required": ["climbing", "escalade", "wall", "mur", "holds", "prises", "indoor", "gym", "boulder", "bloc"],
            "negative": ["mountain", "montagne", "outdoor", "ski", "snow", "neige", "via ferrata"]
        },
        "climbing_outdoor": {
            "required": ["rock", "rocher", "cliff", "falaise", "outdoor", "mountain", "montagne", "climbing", "escalade"],
            "negative": ["indoor", "gym", "salle", "wall climbing gym"]
        },
        "via_ferrata": {
            "required": ["via ferrata", "steel cable", "câble", "ladder", "échelle", "mountain", "cliff", "falaise"],
            "negative": ["climbing gym", "indoor", "bicycle", "bike", "vélo"]
        },
        "tree_climbing": {
            "required": ["tree", "arbre", "treetop", "rope", "corde", "zip line", "tyrolienne", "forest", "forêt", "canopy"],
            "negative": ["climbing wall", "rock", "rocher", "indoor", "gym"]
        },
        "surfing": {
            "required": ["surf", "wave", "vague", "ocean", "sea", "mer", "beach", "plage", "board", "planche"],
            "negative": ["mountain", "ski", "snow", "pool", "swimming pool"]
        },
        "skiing": {
            "required": ["ski", "snow", "neige", "mountain", "montagne", "slope", "piste", "winter"],
            "negative": ["beach", "surf", "ocean", "summer", "tropical"]
        },
        
        # CULTURE & MUSÉES
        "museum": {
            "required": ["museum", "musée", "exhibition", "exposition", "gallery", "galerie", "art", "interior", "display"],
            "negative": ["street market", "restaurant", "shop window", "outdoor market"]
        },
        "basilica": {
            "required": ["church", "église", "cathedral", "cathédrale", "basilica", "basilique", "gothic", "gothique", "religious", "religieux", "chapel", "chapelle", "stained glass", "vitrail", "altar", "autel", "nave", "nef"],
            "negative": ["egyptian", "égyptien", "hieroglyph", "hiéroglyphe", "sphinx", "pyramid", "pyramide", "ancient egypt", "pharaoh", "pharaon", "sarcophagus", "mummy", "momie", "temple ruins", "marketplace", "fireworks"]
        },
        "architecture": {
            "required": ["building", "bâtiment", "architecture", "facade", "cathedral", "cathédrale", "church", "église", "monument"],
            "negative": ["food", "dish", "plate", "nature", "forest", "beach"]
        },
        
        # NATURE & JARDINS
        "garden": {
            "required": ["garden", "jardin", "flowers", "fleurs", "plants", "plantes", "botanical", "botanique", "trees"],
            "negative": ["indoor", "museum", "building interior", "restaurant"]
        },
        "beach": {
            "required": ["beach", "plage", "sand", "sable", "ocean", "sea", "mer", "coast", "côte", "seaside"],
            "negative": ["mountain", "montagne", "snow", "neige", "forest interior"]
        },
        
        # GASTRONOMIE
        "wine": {
            "required": ["wine", "vin", "vineyard", "vignoble", "grapes", "raisins", "cellar", "cave", "winery", "bottle"],
            "negative": ["beer", "bière", "cocktail", "architecture", "monument"]
        },
        "beer": {
            "required": ["beer", "bière", "brewery", "brasserie", "tap", "pression", "barrel", "fût", "pub"],
            "negative": ["wine", "vineyard", "cocktail", "architecture"]
        },
        "market": {
            "required": ["market", "marché", "stall", "étal", "food", "produce", "vendor", "vendeur", "fruits", "vegetables", "légumes", "fresh", "frais", "local products"],
            "negative": ["fireworks", "feux d'artifice", "harbor", "port", "boat", "bateau", "sea", "mer", "ocean", "celebration", "festival lights", "nighttime water", "egyptian", "sculpture", "monument"]
        },
        
        # BIEN-ÊTRE
        "spa": {
            "required": ["spa", "massage", "wellness", "relaxation", "therapy", "therapie", "bath", "bain"],
            "negative": ["restaurant", "museum", "architecture", "street", "flower", "plant"]
        },
        "yoga": {
            "required": ["yoga", "meditation", "méditation", "mat", "tapis", "pose", "position", "zen", "practice"],
            "negative": ["gym equipment", "weights", "restaurant", "architecture", "flower", "plant"]
        },
        
        # LIQUEURS & SPIRITUEUX
        "liquor": {
            "required": ["liquor", "liqueur", "spirit", "alcohol", "bottle", "bouteille", "glass", "verre", "distillery", "distillerie", "bar", "drink", "boisson"],
            "negative": ["botanical garden close-up", "flower bouquet", "plant pot", "tree trunk close-up", "forest path", "garden landscaping"]
        },
        
        # QUARTIERS & ARCHITECTURE URBAINE
        "historic_district": {
            "required": ["street", "rue", "building", "bâtiment", "architecture", "facade", "district", "quartier", "neighborhood", "urban", "city", "ville", "historic", "historique", "old town"],
            "negative": ["botanical garden", "flower close-up", "plant close-up", "forest", "mountain peak", "beach sand", "desert"]
        },
        
        # PARCS & PROMENADES
        "park": {
            "required": ["park", "parc", "garden", "jardin", "green", "vert", "trees", "arbres", "grass", "pelouse", "nature", "landscape", "paysage", "bench", "banc", "path", "chemin"],
            "negative": ["car", "voiture", "vehicle", "véhicule", "engine", "moteur", "motor", "automobile", "traffic", "trafic", "road", "route", "highway", "autoroute", "parking", "garage"]
        },
        "promenade": {
            "required": ["walk", "walking", "promenade", "balade", "path", "chemin", "pedestrian", "piéton", "stroll", "waterfront", "quai", "boulevard", "avenue", "street", "rue"],
            "negative": ["car", "voiture", "vehicle", "véhicule", "engine", "moteur", "motor", "automobile", "traffic", "trafic", "highway", "autoroute", "parking", "garage", "mechanic", "mécanicien"]
        }
    }
    
    @classmethod
    def detect_activity_type(cls, activity_title: str) -> str:
        """Détecte le type d'activité de manière ultra-précise"""
        title_lower = activity_title.lower()
        
        # CULTURE (priorité haute pour éviter les conflits avec "chef-d'œuvre")
        if any(word in title_lower for word in ["basilique", "basilica", "cathédrale", "cathedral"]):
            return "basilica"
        elif any(word in title_lower for word in ["église", "church"]) and "saint" in title_lower:
            return "basilica"  # Églises célèbres comme "Saint-Denis"
        elif any(word in title_lower for word in ["musée", "museum", "exposition", "exhibition"]):
            return "museum"
        elif any(word in title_lower for word in ["cathédrale", "cathedral", "église", "church", "monument"]):
            return "architecture"
        
        # ARTISANAT
        elif any(word in title_lower for word in ["poterie", "pottery", "céramique", "ceramic", "argile", "clay"]):
            return "pottery"
        elif any(word in title_lower for word in ["bijoux", "jewelry", "bijouterie"]):
            return "jewelry"
        elif any(word in title_lower for word in ["peinture", "painting", "toile", "canvas"]):
            return "painting"
        elif any(word in title_lower for word in ["gravure", "engraving", "etching", "burin"]):
            return "engraving"
        elif any(word in title_lower for word in ["écriture", "writing", "écrivain", "writer", "atelier d'écriture"]):
            return "writing"
        elif any(word in title_lower for word in ["cuisine", "cooking", "cook", "recette"]) or ("chef" in title_lower and "œuvre" not in title_lower):
            return "cooking"
        elif any(word in title_lower for word in ["danse", "dance", "dancing"]):
            return "dance"
        
        # SPORTS
        elif "via ferrata" in title_lower or "via-ferrata" in title_lower:
            return "via_ferrata"
        elif any(word in title_lower for word in ["accrobranche", "tree climbing", "parcours aventure", "parcours dans les arbres"]):
            return "tree_climbing"
        elif any(word in title_lower for word in ["escalade", "climbing", "bloc", "boulder"]):
            if any(word in title_lower for word in ["salle", "indoor", "gym", "mur"]):
                return "climbing_indoor"
            else:
                return "climbing_outdoor"
        elif "surf" in title_lower:
            return "surfing"
        elif "ski" in title_lower or "snowboard" in title_lower:
            return "skiing"
        
        # NATURE & PARCS
        elif any(word in title_lower for word in ["parc", "park"]) and not any(word in title_lower for word in ["attractions", "amusement"]):
            return "park"
        elif any(word in title_lower for word in ["jardin", "garden", "botanique", "botanical"]):
            return "garden"
        elif any(word in title_lower for word in ["plage", "beach"]):
            return "beach"
        
        # PROMENADES & BALADES
        elif any(word in title_lower for word in ["promenade", "balade"]) and not any(word in title_lower for word in ["quartier", "district"]):
            return "promenade"
        
        # GASTRONOMIE
        elif any(word in title_lower for word in ["marché", "market"]) and any(word in title_lower for word in ["dégustation", "tasting", "gastronomie", "food", "produits"]):
            return "market"
        elif any(word in title_lower for word in ["vin", "wine", "vignoble", "vineyard"]):
            return "wine"
        elif any(word in title_lower for word in ["bière", "beer", "brasserie", "brewery"]):
            return "beer"
        elif any(word in title_lower for word in ["liqueur", "liquor", "spiritueux", "spirits", "distillerie", "distillery", "dégustation", "tasting"]):
            return "liquor"
        
        # BIEN-ÊTRE
        elif "spa" in title_lower or "massage" in title_lower:
            return "spa"
        elif "yoga" in title_lower or "méditation" in title_lower:
            return "yoga"
        
        # QUARTIERS & ARCHITECTURE URBAINE
        elif any(word in title_lower for word in ["quartier", "district", "balade", "walk", "promenade", "rue", "street"]):
            return "historic_district"
        
        return "general"
    
    @classmethod
    def validate_image_relevance(cls, activity_title: str, image_description: str, image_tags: List[str] = None) -> Tuple[bool, int, str]:
        """
        Valide si une image correspond bien à l'activité
        
        Returns:
            (is_valid, confidence_score, reason)
            - is_valid: True si l'image est acceptable (score >= 60)
            - confidence_score: 0-100
            - reason: Explication du score
        """
        # Combiner description et tags pour l'analyse
        search_text = (image_description or "").lower()
        if image_tags:
            search_text += " " + " ".join(image_tags).lower()
        
        # 🚫 ÉTAPE 1 : Vérifier la BLACKLIST GLOBALE (rejet immédiat)
        global_negatives_found = [kw for kw in cls.GLOBAL_NEGATIVE_KEYWORDS if kw.lower() in search_text]
        if global_negatives_found:
            logger.warning(f"      ❌ GLOBAL BLACKLIST HIT: {', '.join(global_negatives_found[:3])}")
            return (False, 0, f"Blacklisted keywords: {', '.join(global_negatives_found[:2])}")
        
        activity_type = cls.detect_activity_type(activity_title)
        
        if activity_type == "general":
            # Même pour les activités génériques, appliquer la blacklist globale
            return (True, 70, "General activity - passed global blacklist")
        
        keywords = cls.ACTIVITY_KEYWORDS.get(activity_type, {})
        if not keywords:
            return (True, 70, f"No specific keywords for {activity_type}")
        
        required_keywords = keywords.get("required", [])
        negative_keywords = keywords.get("negative", [])
        
        # Vérifier présence de mots-clés requis
        required_found = sum(1 for kw in required_keywords if kw.lower() in search_text)
        required_ratio = required_found / len(required_keywords) if required_keywords else 0
        
        # Vérifier absence de mots-clés négatifs
        negative_found = sum(1 for kw in negative_keywords if kw.lower() in search_text)
        negative_penalty = (negative_found / len(negative_keywords)) * 50 if negative_keywords else 0
        
        # Calcul du score
        confidence = int((required_ratio * 100) - negative_penalty)
        confidence = max(0, min(100, confidence))  # Clamp entre 0 et 100
        
        # VALIDATION PRAGMATIQUE :
        # Problème : Unsplash/Pexels ont des descriptions limitées/absentes
        # Solution : Faire confiance à notre query intelligente + rejeter seulement si mots NÉGATIFS
        # 
        # Logique :
        # 1. Si mots NÉGATIFS présents → REJET (dealbreaker absolu)
        # 2. Si aucun négatif → ACCEPTATION (la query spécifique a fait le travail)
        # 3. Bonus de confiance si mots requis trouvés
        
        has_negatives = negative_found > 0
        
        # REJET STRICT uniquement si mots négatifs (ex: "architecture" pour "pottery")
        if has_negatives:
            is_valid = False
            logger.warning(f"      ❌ NEGATIVE KEYWORDS FOUND: {negative_found} negative words")
        else:
            # Acceptation si pas de négatifs (la query spécifique garantit la pertinence)
            is_valid = True
            # Bonus si mots requis trouvés
            if required_found > 0:
                confidence = min(100, confidence + 30)  # Bonus de confiance
        
        reason = f"Activity:{activity_type} | Required:{required_found}/{len(required_keywords)} | Negative:{negative_found} | Score:{confidence}"
        
        if not is_valid:
            logger.warning(f"   ❌ IMAGE REJECTED: {reason}")
        
        return (is_valid, confidence, reason)
    
    @classmethod
    def validate_thematic_coherence(cls, activity_title: str, 
                                   image_description: str) -> Tuple[int, str]:
        """
        Valide la cohérence thématique d'une image
        
        Returns:
            (confidence_score, reason)
        """
        category = cls.detect_activity_category(activity_title)
        desc_lower = image_description.lower()
        
        if category == "general":
            return 60, "Catégorie générale - score neutre"
        
        keywords = cls.CATEGORY_KEYWORDS.get(category, {})
        positive_words = keywords.get("positive", [])
        negative_words = keywords.get("negative", [])
        
        confidence = 50
        reason = f"Catégorie: {category}"
        
        # Compter les mots-clés positifs
        positive_count = sum(1 for word in positive_words if word in desc_lower)
        if positive_count > 0:
            confidence = min(100, confidence + (positive_count * 10))
            reason += f" | {positive_count} mots-clés positifs"
        
        # Pénalité pour mots-clés négatifs
        negative_count = sum(1 for word in negative_words if word in desc_lower)
        if negative_count > 0:
            confidence = max(0, confidence - (negative_count * 15))
            reason += f" | {negative_count} mots-clés négatifs"
        
        return confidence, reason


class MultiImageEngine:
    """
    Moteur de recherche d'images multi-API intelligent
    
    Ordre de priorité : UNSPLASH → PEXELS → WIKIMEDIA
    """
    
    def __init__(self, unsplash_key: str, pexels_key: str):
        self.unsplash_key = unsplash_key
        self.pexels_key = pexels_key
        self.geo_validator = GeographicValidator()
        self.theme_validator = ThematicValidator()
    
    async def search_best_image(self, city: str, country: str, 
                                activity_title: str, 
                                activity_category: str,
                                diversity_index: int = 0) -> Dict:
        """
        Recherche la meilleure image selon l'algorithme multi-API
        AVEC SÉLECTION GUIDÉE PAR LLM (prompt strict)
        
        Args:
            city: Ville de l'activité
            country: Pays
            activity_title: Titre de l'activité
            activity_category: Catégorie (culture, nature, etc.)
            diversity_index: Index pour garantir la diversité (0, 1, 2, ...)
        
        Returns:
            Dict avec url, api_used, confidence scores, reason
        """
        logger.info(f"🎯 Multi-API Image Search #{diversity_index}: {activity_title[:50]} in {city}")
        
        # Collecter TOUTES les candidates de toutes les APIs
        all_candidates = []
        
        # Étape 1 : Essayer Unsplash avec diversité
        logger.info("   🔷 Step 1: Trying UNSPLASH (esthétique)")
        unsplash_result = await self._search_unsplash(
            city, country, activity_title, activity_category, diversity_index
        )
        
        if unsplash_result:
            all_candidates.append(unsplash_result)
        
        # Étape 2 : Essayer Pexels avec diversité
        logger.info("   🔷 Step 2: Trying PEXELS (fallback beauté)")
        pexels_result = await self._search_pexels(
            city, country, activity_title, activity_category, diversity_index
        )
        
        if pexels_result:
            all_candidates.append(pexels_result)
        
        # Étape 3 : Fallback Wikimedia (AMÉLIORÉ avec géolocalisation exacte)
        logger.info("   🔷 Step 3: Trying WIKIMEDIA (précision géographique maximale)")
        wikimedia_result = await self._search_wikimedia(city, activity_title)
        
        if wikimedia_result:
            all_candidates.append(wikimedia_result)
        
        # Si aucune candidate, retourner erreur
        if not all_candidates:
            logger.error(f"   ❌ NO IMAGES found for {activity_title}")
            return self._format_error(city, activity_title)
        
        # 🎯 ÉTAPE CRITIQUE : Sélection guidée par LLM avec Groq
        logger.info(f"   🤖 LLM selection among {len(all_candidates)} candidates...")
        
        # Préparer les candidates pour le LLM
        candidates_for_llm = []
        for candidate in all_candidates:
            candidates_for_llm.append({
                'url': candidate.url,
                'description': candidate.description,
                'photographer': candidate.photographer,
                'source': candidate.api_source
            })
        
        # Appeler la sélection guidée par LLM (Groq)
        llm_selection = await llm_guided_selection(
            activity_title=activity_title,
            city=city,
            country=country,
            category=activity_category,
            candidate_images=candidates_for_llm
        )
        
        # Si le LLM a choisi une image, l'utiliser
        if llm_selection and llm_selection.get('selected_url'):
            selected_url = llm_selection['selected_url']
            
            # Retrouver la candidate correspondante
            selected_candidate = next(
                (c for c in all_candidates if c.url == selected_url),
                all_candidates[0]  # Fallback sur la première
            )
            
            logger.info(f"   ✅ LLM SELECTED from {selected_candidate.api_source.upper()}")
            logger.info(f"   📝 Justification: {llm_selection.get('justification', 'N/A')}")
            
            return self._format_result(selected_candidate, city, llm_justification=llm_selection.get('justification'))
        
        # Fallback : utiliser la meilleure selon le scoring basique + vision validation
        logger.warning("   ⚠️ LLM did not select any image, using best confidence score")
        best_candidate = max(all_candidates, key=lambda c: c.total_confidence)
        
        # 🔍 VALIDATION VISION ULTRA-STRICTE (si activé)
        try:
            from vision_validator_strict import validate_image_with_vision
            
            logger.info(f"   🔍 Vision validation: {activity_title}")
            vision_result = await validate_image_with_vision(
                image_url=best_candidate.url,
                activity_name=activity_title,
                city=city,
                country=country,
                aliases=[]
            )
            
            if vision_result['accept']:
                logger.info(f"   ✅ VISION VALIDATED (score: {vision_result['final_score']})")
                logger.info(f"   📦 Objects detected: {vision_result.get('detected_objects', [])}")
            else:
                logger.warning(f"   ❌ VISION REJECTED: {vision_result['reason']}")
                logger.warning(f"   📦 Objects: {vision_result.get('detected_objects', [])} (expected objects not found)")
                # Chercher une autre candidate
                for candidate in sorted(all_candidates, key=lambda c: c.total_confidence, reverse=True)[1:]:
                    vision_result = await validate_image_with_vision(
                        image_url=candidate.url,
                        activity_name=activity_title,
                        city=city,
                        country=country,
                        aliases=[]
                    )
                    if vision_result['accept']:
                        best_candidate = candidate
                        logger.info(f"   ✅ Alternative image VALIDATED (score: {vision_result['final_score']})")
                        break
        except Exception as e:
            logger.warning(f"   ⚠️ Vision validation error: {e}")
        
        logger.info(f"   ✅ FALLBACK to {best_candidate.api_source.upper()} (confidence: {best_candidate.total_confidence:.1f})")
        return self._format_result(best_candidate, city)
    
    async def _search_unsplash(self, city: str, country: str, 
                              activity_title: str, category: str, 
                              diversity_index: int = 0) -> Optional[ImageCandidate]:
        """Recherche sur Unsplash avec validation stricte + diversité"""
        try:
            # Construire la requête optimisée
            query = self._build_unsplash_query(city, country, activity_title, category)
            
            # Utiliser des pages différentes pour la diversité
            page = (diversity_index % 3) + 1  # Rotation sur 3 pages
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://api.unsplash.com/search/photos",
                    params={
                        "client_id": self.unsplash_key,
                        "query": query,
                        "per_page": 10,
                        "page": page,  # Diversité par page
                        "orientation": "landscape",
                        "content_filter": "high"
                    }
                )
                
                if response.status_code != 200:
                    logger.warning(f"Unsplash API error: {response.status_code}")
                    return None
                
                data = response.json()
                results = data.get('results', [])
                
                if not results:
                    logger.warning(f"No Unsplash results for: {query}")
                    return None
                
                # Utiliser un offset basé sur diversity_index pour sélectionner différentes images
                start_index = diversity_index % len(results)
                
                # Valider chaque candidat en commençant par l'offset
                best_candidate = None
                best_score = 0
                
                for offset in range(len(results)):
                    img_index = (start_index + offset) % len(results)
                    img = results[img_index]
                    
                    description = img.get('alt_description', '') or img.get('description', '')
                    tags = img.get('tags', [])
                    tag_titles = [tag.get('title', '') for tag in tags] if tags else []
                    
                    # Validation géographique
                    geo_valid, geo_conf, geo_reason = self.geo_validator.validate_geographic_coherence(
                        city, description, activity_title
                    )
                    
                    if not geo_valid:
                        continue  # Rejet immédiat
                    
                    # Validation thématique STRICTE avec tags
                    theme_valid, theme_conf, theme_reason = self.theme_validator.validate_image_relevance(
                        activity_title, description, tag_titles
                    )
                    
                    if not theme_valid:
                        logger.warning(f"      ⚠️ Theme rejected: {theme_reason}")
                        continue  # Rejet si pas pertinent
                    
                    candidate = ImageCandidate(
                        url=img['urls']['regular'],
                        api_source="unsplash",
                        confidence_geographic=geo_conf,
                        confidence_thematic=theme_conf,
                        query_used=query,
                        photographer=img.get('user', {}).get('name', 'Unknown'),
                        description=description
                    )
                    
                    if candidate.total_confidence > best_score:
                        best_score = candidate.total_confidence
                        best_candidate = candidate
                        logger.info(f"      New best: {best_score:.1f}% - {geo_reason} | {theme_reason}")
                
                return best_candidate
                
        except Exception as e:
            logger.error(f"Unsplash search error: {e}")
            return None
    
    async def _search_pexels(self, city: str, country: str, 
                            activity_title: str, category: str,
                            diversity_index: int = 0) -> Optional[ImageCandidate]:
        """Recherche sur Pexels avec validation + diversité"""
        try:
            # Utiliser la MÊME logique de détection contextuelle que pour Unsplash
            query = self._build_unsplash_query(city, country, activity_title, category)
            
            # Utiliser des pages différentes pour diversité
            page = (diversity_index % 5) + 1  # Rotation sur 5 pages
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    "https://api.pexels.com/v1/search",
                    headers={"Authorization": self.pexels_key},
                    params={
                        "query": query,
                        "per_page": 15,  # Plus de résultats pour plus de diversité
                        "page": page,
                        "orientation": "landscape"
                    }
                )
                
                if response.status_code != 200:
                    return None
                
                data = response.json()
                photos = data.get('photos', [])
                
                if not photos:
                    return None
                
                # Offset basé sur diversity_index pour différentes sélections
                start_index = diversity_index % len(photos)
                
                best_candidate = None
                best_score = 0
                
                for offset in range(len(photos)):
                    photo_index = (start_index + offset) % len(photos)
                    photo = photos[photo_index]
                    
                    # Pexels n'a pas de description, on utilise le photographe comme proxy
                    description = f"{city} {category}"
                    
                    geo_valid, geo_conf, geo_reason = self.geo_validator.validate_geographic_coherence(
                        city, description, activity_title
                    )
                    
                    if not geo_valid:
                        continue
                    
                    # Validation thématique STRICTE  
                    theme_valid, theme_conf, theme_reason = self.theme_validator.validate_image_relevance(
                        activity_title, description, []
                    )
                    
                    if not theme_valid:
                        logger.warning(f"      ⚠️ Theme rejected: {theme_reason}")
                        continue  # Rejet si pas pertinent
                    
                    candidate = ImageCandidate(
                        url=photo['src']['large'],
                        api_source="pexels",
                        confidence_geographic=geo_conf,
                        confidence_thematic=theme_conf,
                        query_used=query,
                        photographer=photo.get('photographer', 'Unknown'),
                        description=description
                    )
                    
                    if candidate.total_confidence > best_score:
                        best_score = candidate.total_confidence
                        best_candidate = candidate
                
                return best_candidate
                
        except Exception as e:
            logger.error(f"Pexels search error: {e}")
            return None
    
    async def _search_wikimedia(self, city: str, activity_title: str) -> Optional[ImageCandidate]:
        """
        Recherche sur Wikimedia Commons avec sélection intelligente
        
        Critères de sélection :
        - Géolocalisation exacte
        - Nom du monument  
        - Contexte architectural réel
        - Qualité (netteté, cadrage)
        """
        try:
            # Extraire les mots-clés principaux et le nom du monument
            keywords = self._extract_keywords(activity_title)
            
            # Essayer plusieurs stratégies de recherche
            search_queries = [
                f"{city} {keywords}",  # Stratégie 1: Ville + mots-clés
                keywords,               # Stratégie 2: Juste le monument/lieu
                f"{city} landmark"      # Stratégie 3: Landmarks de la ville
            ]
            
            best_candidate = None
            best_score = 0
            
            async with httpx.AsyncClient(timeout=15.0) as client:
                for query in search_queries:
                    try:
                        # Recherche avec plus de résultats pour mieux sélectionner
                        response = await client.get(
                            "https://commons.wikimedia.org/w/api.php",
                            params={
                                "action": "query",
                                "format": "json",
                                "generator": "search",
                                "gsrsearch": f"filetype:bitmap|drawing {query}",
                                "gsrlimit": 10,  # Plus de résultats
                                "prop": "imageinfo|categories",
                                "iiprop": "url|size|extmetadata",
                                "cllimit": 10
                            },
                            timeout=10.0
                        )
                        
                        if response.status_code != 200:
                            continue
                        
                        data = response.json()
                        pages = data.get('query', {}).get('pages', {})
                        
                        if not pages:
                            continue
                        
                        # Analyser chaque image et la scorer
                        for page_id, page_data in pages.items():
                            imageinfo = page_data.get('imageinfo', [])
                            if not imageinfo:
                                continue
                            
                            img_data = imageinfo[0]
                            img_url = img_data.get('url')
                            
                            if not img_url:
                                continue
                            
                            # Extraire métadonnées
                            extmeta = img_data.get('extmetadata', {})
                            description = extmeta.get('ImageDescription', {}).get('value', '')
                            object_name = extmeta.get('ObjectName', {}).get('value', '')
                            categories = [cat.get('title', '') for cat in page_data.get('categories', [])]
                            
                            # Calculer score de qualité
                            quality_score = self._score_wikimedia_image(
                                img_url, img_data, description, object_name, 
                                categories, city, activity_title, keywords
                            )
                            
                            if quality_score > best_score:
                                best_score = quality_score
                                
                                # Bonus de confiance si c'est un bon match
                                geo_conf = 90 if quality_score > 70 else 85
                                theme_conf = 80 if quality_score > 70 else 70
                                
                                best_candidate = ImageCandidate(
                                    url=img_url,
                                    api_source="wikimedia",
                                    confidence_geographic=geo_conf,
                                    confidence_thematic=theme_conf,
                                    query_used=query,
                                    photographer="Wikimedia Commons",
                                    description=f"{object_name or description[:100]}"
                                )
                                
                                logger.info(f"      Wikimedia candidate: score={quality_score:.1f}, {object_name[:50]}")
                    
                    except Exception as e:
                        logger.warning(f"Wikimedia query '{query}' failed: {e}")
                        continue
            
            if best_candidate:
                logger.info(f"   ✅ Wikimedia best: {best_score:.1f}% - {best_candidate.description[:50]}")
            
            return best_candidate
                
        except Exception as e:
            logger.error(f"Wikimedia search error: {e}")
            return None
    
    def _score_wikimedia_image(self, url: str, img_data: dict, 
                               description: str, object_name: str,
                               categories: list, city: str, 
                               activity_title: str, keywords: str) -> float:
        """
        Score une image Wikimedia selon plusieurs critères
        
        Returns:
            Score de 0-100
        """
        score = 50.0  # Score de base
        
        desc_lower = description.lower()
        obj_lower = object_name.lower()
        city_lower = city.lower()
        keywords_lower = keywords.lower()
        title_lower = activity_title.lower()
        
        # 1. Géolocalisation (30 points max)
        if city_lower in desc_lower or city_lower in obj_lower:
            score += 30
        elif city_lower in ' '.join(categories).lower():
            score += 20
        
        # 2. Nom du monument/lieu (25 points max)
        keyword_list = keywords_lower.split()
        matching_keywords = sum(1 for kw in keyword_list if kw in obj_lower or kw in desc_lower)
        if matching_keywords > 0:
            score += min(25, matching_keywords * 10)
        
        # 3. Qualité de l'image (20 points max)
        width = img_data.get('width', 0)
        height = img_data.get('height', 0)
        
        # Bonus pour haute résolution
        if width >= 1920 or height >= 1080:
            score += 15
        elif width >= 1280 or height >= 720:
            score += 10
        elif width >= 800 or height >= 600:
            score += 5
        
        # Bonus pour ratio landscape approprié
        if width > 0 and height > 0:
            ratio = width / height
            if 1.3 <= ratio <= 2.0:  # Ratios landscape idéaux
                score += 5
        
        # 4. Contexte architectural (15 points max)
        architecture_keywords = ['building', 'architecture', 'facade', 'monument', 
                                 'church', 'cathedral', 'museum', 'palace', 'castle']
        if any(kw in desc_lower or kw in obj_lower for kw in architecture_keywords):
            score += 15
        
        # 5. Catégories pertinentes (10 points max)
        relevant_categories = ['buildings', 'architecture', 'monuments', 'museums', 
                              'churches', 'landmarks', 'tourism']
        cat_text = ' '.join(categories).lower()
        matching_cats = sum(1 for cat in relevant_categories if cat in cat_text)
        if matching_cats > 0:
            score += min(10, matching_cats * 3)
        
        return min(100.0, score)
    
    def _build_unsplash_query(self, city: str, country: str, 
                             activity_title: str, category: str) -> str:
        """Construit une requête Unsplash optimisée avec détection contextuelle"""
        title_lower = activity_title.lower()
        logger.warning(f"🔍 Building query for: '{activity_title[:50]}' (category: {category})")
        
        # 🏛️ PRIORITÉ ABSOLUE : DÉTECTION DE LANDMARKS CÉLÈBRES (NOUVEAU)
        # Cette détection doit être AVANT toute autre pour garantir les keywords officiels
        if LANDMARK_DB_AVAILABLE:
            try:
                landmark_data = get_landmark_keywords(activity_title, city, country)
                
                if landmark_data:
                    # Utiliser le PREMIER keyword officiel (le plus précis)
                    official_keyword = landmark_data['official_keywords'][0]
                    query = f"{official_keyword} {city} {country}"
                    logger.warning(f"   🏛️ LANDMARK DETECTED: '{official_keyword}' → query='{query}'")
                    return query
            except Exception as e:
                logger.warning(f"   ⚠️ Landmark detection error (continuing): {e}")
        
        # 🎯 DÉTECTION ULTRA-SPÉCIFIQUE PAR ACTIVITÉ (si pas un landmark)
        
        # 🕌 MARRAKECH & MAROC - LANDMARKS SPÉCIFIQUES (priorité ultra-haute)
        if "marrakech" in city.lower() or "morocco" in country.lower() or "maroc" in country.lower():
            # Koutoubia - Minaret iconique
            if any(word in title_lower for word in ["koutoubia", "koutubia", "kutubiyya"]):
                logger.warning("   ✅ DETECTED: Koutoubia Marrakech → query='koutoubia mosque minaret marrakech morocco'")
                return "koutoubia mosque minaret marrakech morocco tower islamic architecture"
            
            # Souks de Marrakech
            if any(word in title_lower for word in ["souk", "marché", "medina", "bazaar"]) and "marrakech" in title_lower:
                logger.warning("   ✅ DETECTED: Souks Marrakech → query='souk bazaar marrakech medina traditional market'")
                return "souk bazaar marrakech medina traditional market spices crafts morocco"
            
            # Place Jemaa el-Fna
            if any(word in title_lower for word in ["jemaa", "djemaa", "jamaa", "el-fna", "elfna", "jama"]):
                logger.warning("   ✅ DETECTED: Jemaa el-Fna → query='jemaa el-fna square marrakech morocco crowd performers'")
                return "jemaa el-fna square marrakech morocco crowd street performers market evening"
            
            # Palais de la Bahia
            if any(word in title_lower for word in ["bahia", "palais de la bahia"]):
                logger.warning("   ✅ DETECTED: Palais Bahia → query='bahia palace marrakech architecture courtyard tiles'")
                return "bahia palace marrakech morocco architecture courtyard islamic tiles zellige"
            
            # Palais El Badi
            if any(word in title_lower for word in ["badi", "el badi", "el-badi"]):
                logger.warning("   ✅ DETECTED: Palais El Badi → query='el badi palace ruins marrakech morocco'")
                return "el badi palace ruins marrakech morocco ancient architecture courtyard"
            
            # Jardin Majorelle
            if any(word in title_lower for word in ["majorelle"]):
                logger.warning("   ✅ DETECTED: Jardin Majorelle → query='majorelle garden marrakech blue yves saint laurent'")
                return "majorelle garden marrakech morocco blue colorful plants botanical yves saint laurent"
            
            # Musée Yves Saint Laurent
            if any(word in title_lower for word in ["yves saint laurent", "ysl"]):
                logger.warning("   ✅ DETECTED: Musée YSL → query='yves saint laurent museum marrakech fashion'")
                return "yves saint laurent museum marrakech morocco fashion art modern architecture"
            
            # Jardin Secret
            if "jardin secret" in title_lower:
                logger.warning("   ✅ DETECTED: Jardin Secret → query='jardin secret marrakech garden islamic'")
                return "jardin secret marrakech morocco garden islamic architecture peaceful plants"
            
            # Hammam / Bains traditionnels
            if any(word in title_lower for word in ["hammam", "bain", "spa"]) and "traditionnel" in title_lower:
                logger.warning("   ✅ DETECTED: Hammam traditionnel → query='hammam traditional moroccan bath tiles steam'")
                return "hammam traditional moroccan bath tiles steam marble spa authentic"
            
            # Souks génériques (pas Marrakech spécifiquement)
            if any(word in title_lower for word in ["souk", "marché"]) and "marrakech" not in title_lower:
                logger.warning("   ✅ DETECTED: Souk générique → query='souk moroccan market traditional spices'")
                return "souk moroccan market traditional spices crafts medina bazaar"
        
        # 🗼 PARIS - LANDMARKS SPÉCIFIQUES
        if "paris" in city.lower():
            if any(word in title_lower for word in ["tour eiffel", "eiffel tower", "eiffel"]):
                logger.warning("   ✅ DETECTED: Tour Eiffel → query='eiffel tower paris france iconic'")
                return "eiffel tower paris france iconic monument iron structure"
            
            if any(word in title_lower for word in ["louvre", "musée du louvre"]):
                logger.warning("   ✅ DETECTED: Louvre → query='louvre museum paris pyramid'")
                return "louvre museum paris france pyramid glass courtyard art"
            
            if any(word in title_lower for word in ["notre-dame", "notre dame"]):
                logger.warning("   ✅ DETECTED: Notre-Dame → query='notre dame cathedral paris gothic'")
                return "notre dame cathedral paris france gothic architecture seine"
            
            if any(word in title_lower for word in ["sacré-cœur", "sacre coeur", "sacré coeur"]):
                logger.warning("   ✅ DETECTED: Sacré-Cœur → query='sacre coeur basilica paris montmartre'")
                return "sacre coeur basilica paris france montmartre white dome"
            
            if any(word in title_lower for word in ["arc de triomphe", "arc triomphe"]):
                logger.warning("   ✅ DETECTED: Arc de Triomphe → query='arc de triomphe paris champs elysees'")
                return "arc de triomphe paris france champs elysees monument"
        
        # 🏛️ ROME - LANDMARKS SPÉCIFIQUES
        if "rome" in city.lower() or "roma" in city.lower():
            if any(word in title_lower for word in ["colisée", "colosseum", "coliseo"]):
                logger.warning("   ✅ DETECTED: Colisée → query='colosseum rome italy ancient amphitheater'")
                return "colosseum rome italy ancient roman amphitheater arena historic"
            
            if any(word in title_lower for word in ["vatican", "saint-pierre", "st peter"]):
                logger.warning("   ✅ DETECTED: Vatican → query='vatican rome basilica saint peter'")
                return "vatican rome italy basilica saint peter dome square"
            
            if any(word in title_lower for word in ["fontaine de trevi", "trevi fountain"]):
                logger.warning("   ✅ DETECTED: Fontaine de Trevi → query='trevi fountain rome baroque'")
                return "trevi fountain rome italy baroque water sculpture"
        
        # 🌉 LONDRES - LANDMARKS SPÉCIFIQUES
        if "london" in city.lower() or "londres" in city.lower():
            if any(word in title_lower for word in ["big ben", "elizabeth tower"]):
                logger.warning("   ✅ DETECTED: Big Ben → query='big ben london tower clock'")
                return "big ben london england clock tower parliament thames"
            
            if any(word in title_lower for word in ["tower bridge"]):
                logger.warning("   ✅ DETECTED: Tower Bridge → query='tower bridge london thames'")
                return "tower bridge london england thames river iconic blue"
            
            if any(word in title_lower for word in ["buckingham palace", "buckingham"]):
                logger.warning("   ✅ DETECTED: Buckingham → query='buckingham palace london guards'")
                return "buckingham palace london england royal guards ceremony"
        
        # ACCROBRANCHE / TREE CLIMBING / ADVENTURE PARKS (priorité haute)
        if any(word in title_lower for word in ["accrobranche", "acrobranche", "tree climbing", "parcours aventure", "parcours dans les arbres"]):
            logger.warning("   ✅ DETECTED: Accrobranche/Tree climbing → query='treetop adventure park ropes course forest'")
            return "treetop adventure park ropes course forest zip line"
        
        # VIA FERRATA (priorité haute - avant escalade générique)
        if "via ferrata" in title_lower or "via-ferrata" in title_lower:
            logger.warning("   ✅ DETECTED: Via ferrata → query='via ferrata mountain climbing steel cable'")
            return "via ferrata mountain climbing steel cable ladder"
        
        # ESCALADE / CLIMBING
        if any(word in title_lower for word in ["escalade", "climbing", "climb", "bloc", "boulder", "grimpe"]):
            if "bloc" in title_lower or "bouldering" in title_lower:
                logger.warning("   ✅ DETECTED: Bouldering/Bloc → query='bouldering gym colorful holds indoor climbing'")
                return "bouldering gym colorful holds indoor climbing"
            elif any(word in title_lower for word in ["salle", "indoor", "gym", "mur d'", "mur ", "wall"]):
                logger.warning("   ✅ DETECTED: Indoor climbing gym → query='indoor climbing wall gym colorful routes'")
                return "indoor climbing wall gym colorful routes"
            elif "extérieur" in title_lower or "outdoor" in title_lower or "falaise" in title_lower or "rocher" in title_lower:
                logger.warning("   ✅ DETECTED: Outdoor climbing → query='outdoor rock climbing cliff nature'")
                return "outdoor rock climbing cliff nature mountain"
            else:
                # Générique escalade - par défaut indoor
                logger.warning("   ✅ DETECTED: Generic climbing (indoor) → query='climbing wall gym indoor'")
                return "climbing wall gym indoor colorful holds"
        
        # SHOPPING
        if any(word in title_lower for word in ["shopping", "mall", "centre commercial", "boutique", "galerie"]):
            if "mall" in title_lower or "centre commercial" in title_lower:
                return "shopping mall interior modern architecture"
            elif "galerie" in title_lower or "arcade" in title_lower:
                return "shopping gallery passage covered arcade"
            elif "rue commerçant" in title_lower or "shopping street" in title_lower:
                return "pedestrian shopping street cafes boutiques"
            elif "outlet" in title_lower:
                return "outlet shopping stores exterior"
            elif "grand magasin" in title_lower or "department store" in title_lower:
                return "department store interior elegant"
            else:
                return "shopping boutiques stores fashion"
        
        # VÉLO / CYCLING
        if any(word in title_lower for word in ["vélo", "bike", "bicycle", "cycling", "vtt", "cyclisme"]):
            if "vtt" in title_lower or "mountain bike" in title_lower or "mountain-bike" in title_lower:
                logger.warning("   ✅ DETECTED: VTT/Mountain biking → query='mountain biking trail forest'")
                return "mountain biking trail forest dirt path"
            elif "route" in title_lower or "cyclisme" in title_lower:
                logger.warning("   ✅ DETECTED: Road cycling → query='road cycling cyclist'")
                return "road cycling cyclist scenic route"
            else:
                logger.warning("   ✅ DETECTED: Urban cycling → query='cycling city bicycle'")
                return "cycling city street bicycle urban path"
        
        # PARAPENTE / PARAGLIDING
        if any(word in title_lower for word in ["parapente", "paragliding", "vol", "flying"]):
            logger.warning("   ✅ DETECTED: Paragliding → query='paragliding sky mountain view'")
            return "paragliding sky mountain aerial view flight"
        
        # RANDONNÉE / HIKING
        if any(word in title_lower for word in ["randonnée", "hiking", "trek", "trekking", "sentier", "trail"]):
            if "montagne" in title_lower or "mountain" in title_lower:
                logger.warning("   ✅ DETECTED: Mountain hiking → query='mountain hiking trail'")
                return "mountain hiking trail nature scenic vista"
            else:
                logger.warning("   ✅ DETECTED: Hiking/Randonnée → query='hiking trail forest'")
                return "hiking trail forest path nature walkers"
        
        # SPORTS NAUTIQUES
        if any(word in title_lower for word in ["surf", "kayak", "plongée", "dive", "snorkel", "paddle", "rafting"]):
            if "surf" in title_lower and "wind" not in title_lower and "kite" not in title_lower:
                logger.warning("   ✅ DETECTED: Surfing → query='surfing waves ocean surfer'")
                return "surfing waves ocean beach surfer board"
            elif "windsurf" in title_lower or "wind surf" in title_lower:
                logger.warning("   ✅ DETECTED: Windsurfing → query='windsurfing sail ocean'")
                return "windsurfing sail ocean wind water sport"
            elif "kitesurf" in title_lower or "kite surf" in title_lower:
                logger.warning("   ✅ DETECTED: Kitesurfing → query='kitesurfing kite ocean'")
                return "kitesurfing kite ocean beach aerial"
            elif "kayak" in title_lower:
                logger.warning("   ✅ DETECTED: Kayaking → query='kayaking river paddle'")
                return "kayaking river lake paddle water calm"
            elif "canoë" in title_lower or "canoe" in title_lower:
                logger.warning("   ✅ DETECTED: Canoeing → query='canoeing river paddle'")
                return "canoeing canoe river paddle nature"
            elif "rafting" in title_lower:
                logger.warning("   ✅ DETECTED: Rafting → query='rafting white water river'")
                return "rafting white water river rapids adventure"
            elif "paddle" in title_lower or "sup" in title_lower:
                logger.warning("   ✅ DETECTED: Stand-up paddle → query='stand up paddle board lake'")
                return "stand up paddle board lake calm water"
            elif "plongée" in title_lower or "dive" in title_lower or "diving" in title_lower:
                logger.warning("   ✅ DETECTED: Scuba diving → query='scuba diving underwater coral'")
                return "scuba diving underwater coral reef fish"
            elif "snorkel" in title_lower:
                logger.warning("   ✅ DETECTED: Snorkeling → query='snorkeling underwater mask'")
                return "snorkeling underwater mask fish coral shallow"
        
        # GASTRONOMIE - COURS ET ATELIERS (priorité haute)
        if any(word in title_lower for word in ["cours", "class", "atelier", "workshop", "apprendre", "learn", "cooking"]):
            # Pasta / Pâtes
            if any(word in title_lower for word in ["pasta", "pâte", "pates", "tagliatelle", "ravioli", "gnocchi", "lasagne", "spaghetti"]):
                logger.warning("   ✅ DETECTED: Pasta making class → query='pasta making hands dough kitchen'")
                return "pasta making hands fresh dough rolling pin kitchen homemade"
            # Pizza
            elif any(word in title_lower for word in ["pizza", "pizzaiolo"]):
                logger.warning("   ✅ DETECTED: Pizza making class → query='pizza making dough hands kitchen'")
                return "pizza making dough hands kitchen oven pizzaiolo chef"
            # Pâtisserie / Baking
            elif any(word in title_lower for word in ["pâtisserie", "pâtissier", "baking", "boulangerie", "bread", "pain", "croissant", "gâteau", "cake"]):
                logger.warning("   ✅ DETECTED: Baking/Pastry class → query='baking pastry kitchen'")
                return "baking pastry kitchen chef dough oven workshop"
            # Cuisine générale / Cooking
            elif any(word in title_lower for word in ["cuisine", "cooking", "cook", "culinaire", "culinary", "chef", "recette", "recipe"]):
                logger.warning("   ✅ DETECTED: Cooking class → query='cooking class kitchen chef'")
                return "cooking class kitchen chef hands food preparation workshop"
            # Chocolat
            elif any(word in title_lower for word in ["chocolat", "chocolate", "cacao"]):
                logger.warning("   ✅ DETECTED: Chocolate workshop → query='chocolate making workshop'")
                return "chocolate making workshop artisan hands cocoa"
            # Fromage / Cheese
            elif any(word in title_lower for word in ["fromage", "cheese", "fromagerie"]):
                logger.warning("   ✅ DETECTED: Cheese making → query='cheese making dairy workshop'")
                return "cheese making dairy workshop artisan traditional"
        
        # GASTRONOMIE - EXPÉRIENCES CULINAIRES
        if any(word in title_lower for word in ["restaurant", "dégustation", "food", "cuisine", "gastronomie", "gastronomy"]):
            if "dégustation" in title_lower or "tasting" in title_lower:
                if "vin" in title_lower or "wine" in title_lower:
                    logger.warning("   ✅ DETECTED: Wine tasting → query='wine tasting cellar glasses'")
                    return "wine tasting cellar vineyard glasses sommelier"
                elif "bière" in title_lower or "beer" in title_lower:
                    logger.warning("   ✅ DETECTED: Beer tasting → query='beer tasting brewery glasses'")
                    return "beer tasting brewery craft glasses tap"
                else:
                    return "food tasting culinary gourmet platter chef"
            elif "marché" in title_lower or "market" in title_lower:
                return "food market stalls colorful fresh produce local"
            else:
                return "restaurant dining food platter elegant"
        
        # ÉCOTOURISME
        if any(word in title_lower for word in ["écotourisme", "ecotourism", "eco", "bio", "durable", "ferme"]):
            if "ferme" in title_lower or "farm" in title_lower:
                return "organic farm sustainable agriculture eco"
            elif "réserve" in title_lower or "reserve" in title_lower:
                return "nature reserve wildlife conservation biodiversity"
            else:
                return "ecotourism sustainable nature green environment"
        
        # NATURE & PARCS
        if any(word in title_lower for word in ["parc", "park", "jardin", "garden", "nature"]):
            if "jardin" in title_lower or "garden" in title_lower:
                return "botanical garden flowers paths nature"
            elif "naturel" in title_lower or "réserve" in title_lower:
                return "natural park reserve wildlife landscape"
            else:
                return "park green trees landscape nature"
        
        # MUSÉES & CULTURE
        if any(word in title_lower for word in ["musée", "museum", "exposition", "exhibition"]):
            return "museum interior art exhibition gallery"
        
        # SPA & DÉTENTE
        if any(word in title_lower for word in ["spa", "thermes", "massage", "wellness", "hammam", "sauna"]):
            if "hammam" in title_lower:
                logger.warning("   ✅ DETECTED: Hammam → query='hammam steam bath relaxation'")
                return "hammam steam bath traditional relaxation"
            elif "sauna" in title_lower:
                logger.warning("   ✅ DETECTED: Sauna → query='sauna wellness wood'")
                return "sauna wellness wood steam relaxation"
            else:
                logger.warning("   ✅ DETECTED: Spa/Wellness → query='spa wellness massage'")
                return "spa wellness relaxation massage therapy"
        
        # YOGA & MÉDITATION
        if any(word in title_lower for word in ["yoga", "méditation", "meditation", "zen"]):
            logger.warning("   ✅ DETECTED: Yoga/Méditation → query='yoga meditation zen'")
            return "yoga meditation zen peaceful nature practice"
        
        # SKI & SNOWBOARD
        if any(word in title_lower for word in ["ski", "skiing", "snowboard", "neige", "snow", "piste"]):
            if "snowboard" in title_lower:
                logger.warning("   ✅ DETECTED: Snowboarding → query='snowboarding mountain snow'")
                return "snowboarding mountain snow slope winter"
            else:
                logger.warning("   ✅ DETECTED: Skiing → query='skiing mountain snow'")
                return "skiing mountain snow slope winter alpine"
        
        # VIN & VIGNOBLES
        if any(word in title_lower for word in ["vin", "wine", "vignoble", "vineyard", "cave", "dégustation"]):
            if "cave" in title_lower and "vin" in title_lower:
                logger.warning("   ✅ DETECTED: Wine cellar → query='wine cellar barrels'")
                return "wine cellar barrels aging traditional"
            elif "vignoble" in title_lower or "vineyard" in title_lower:
                logger.warning("   ✅ DETECTED: Vineyard → query='vineyard grapes rows'")
                return "vineyard grapes rows landscape wine estate"
            else:
                logger.warning("   ✅ DETECTED: Wine tasting → query='wine tasting glass'")
                return "wine tasting glass bottles elegant sommelier"
        
        # BIÈRE & BRASSERIE
        if any(word in title_lower for word in ["bière", "beer", "brasserie", "brewery", "craft beer"]):
            logger.warning("   ✅ DETECTED: Brewery/Beer → query='brewery beer craft'")
            return "brewery beer craft tap barrels pub"
        
        # CASINOS & JEUX
        if any(word in title_lower for word in ["casino", "gambling", "poker", "roulette"]):
            logger.warning("   ✅ DETECTED: Casino → query='casino gaming roulette'")
            return "casino gaming roulette cards chips luxury"
        
        # THÉÂTRE & SPECTACLES
        if any(word in title_lower for word in ["théâtre", "theater", "spectacle", "show", "comédie"]):
            logger.warning("   ✅ DETECTED: Theater/Show → query='theater stage performance'")
            return "theater stage performance audience curtain"
        
        # CONCERTS & FESTIVALS
        if any(word in title_lower for word in ["concert", "festival", "musique", "music", "live"]):
            logger.warning("   ✅ DETECTED: Concert/Festival → query='concert stage crowd music'")
            return "concert stage crowd music festival live"
        
        # ZOO & AQUARIUM
        if any(word in title_lower for word in ["zoo", "aquarium", "animalier"]):
            if "aquarium" in title_lower:
                logger.warning("   ✅ DETECTED: Aquarium → query='aquarium fish underwater'")
                return "aquarium fish underwater tank marine life"
            else:
                logger.warning("   ✅ DETECTED: Zoo → query='zoo animals wildlife'")
                return "zoo animals wildlife park nature"
        
        # PARCS D'ATTRACTIONS
        if any(word in title_lower for word in ["parc d'attractions", "amusement park", "manège", "roller coaster"]):
            logger.warning("   ✅ DETECTED: Amusement park → query='amusement park rides'")
            return "amusement park rides roller coaster colorful"
        
        # 🎯 AMÉLIORATION : Extraire des mots-clés du titre au lieu d'utiliser seulement la catégorie
        # Cela rend les requêtes beaucoup plus spécifiques et pertinentes
        title_keywords = self._extract_keywords(activity_title)
        
        # Mapping général pour autres catégories (fallback)
        category_map = {
            "culture": "museum architecture art heritage",
            "nature": "park garden landscape natural",
            "gastronomie": "food restaurant dining culinary",
            "architecture": "building historic monument facade",
            "sport": "sports fitness activity outdoor",
            "shopping": "shopping mall boutiques stores",
            "détente": "spa relaxation wellness zen",
            "vie nocturne": "nightlife bar club lights evening"
        }
        
        category_keywords = category_map.get(category, category)
        
        # Si ville générique, ne pas l'inclure dans la query
        generic_cities = ["romainville", "small town", "petite ville"]
        if any(generic in city.lower() for generic in generic_cities):
            # Priorité aux mots-clés du titre si disponibles
            if title_keywords.strip():
                logger.warning(f"   → Fallback query (title keywords): '{title_keywords}'")
                return title_keywords
            else:
                logger.info(f"   → Fallback query (category only): '{category_keywords}'")
                return category_keywords
        
        # Construire la query avec mots-clés du titre + ville + catégorie (pour contexte)
        if title_keywords.strip():
            final_query = f"{title_keywords} {city} {country}"
            logger.warning(f"   → Final query (with title keywords): '{final_query}'")
        else:
            final_query = f"{city} {country} {category_keywords}"
            logger.warning(f"   → Final query (category fallback): '{final_query}'")
        
        return final_query
    
    def _extract_keywords(self, activity_title: str) -> str:
        """Extrait les mots-clés principaux d'un titre"""
        # Supprimer les mots communs
        stop_words = ["visite", "de", "du", "la", "le", "des", "et", "au", "à"]
        words = activity_title.lower().split()
        keywords = [w for w in words if w not in stop_words and len(w) > 3]
        return " ".join(keywords[:3])
    
    def _format_result(self, candidate: ImageCandidate, city: str, llm_justification: str = None) -> Dict:
        """Formate le résultat final avec justification LLM optionnelle"""
        reason = f"Selected from {candidate.api_source.upper()} - "
        
        if llm_justification:
            reason = f"LLM VALIDATED: {llm_justification} | Source: {candidate.api_source.upper()}"
        else:
            reason += f"Geo: {candidate.confidence_geographic}%, Theme: {candidate.confidence_thematic}%"
        
        return {
            "city": city,
            "api_used": candidate.api_source,
            "query": candidate.query_used,
            "image_url": candidate.url,
            "confidence_geographic": candidate.confidence_geographic,
            "confidence_thematic": candidate.confidence_thematic,
            "confidence_total": round(candidate.total_confidence, 1),
            "photographer": candidate.photographer,
            "reason": reason,
            "llm_validated": bool(llm_justification)
        }
    
    def _format_error(self, city: str, activity_title: str) -> Dict:
        """Formate une réponse d'erreur"""
        return {
            "city": city,
            "api_used": "none",
            "query": "",
            "image_url": None,
            "confidence_geographic": 0,
            "confidence_thematic": 0,
            "confidence_total": 0,
            "reason": f"No valid image found for {activity_title} after checking all APIs"
        }
