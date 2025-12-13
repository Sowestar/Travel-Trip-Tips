"""
🚫 HARD FILTERS - Système de filtrage strict pour images

Ce module implémente des règles de rejet automatique AVANT le scoring IA.
Objectif : Éliminer 40-50% des mauvaises images instantanément.

Auteur: Emergent AI
Date: Décembre 2025
"""

import re
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class ImageHardFilters:
    """Filtres stricts pour rejeter automatiquement les images non pertinentes"""
    
    # 🚫 Mots-clés de rejet automatique
    REJECT_KEYWORDS = {
        # Personnes en premier plan (hors activités sociales)
        'people_closeup': ['selfie', 'portrait', 'headshot', 'face close', 'people smiling', 'group photo'],
        
        # Photos intérieures (pour monuments extérieurs)
        'interior': ['interior room', 'inside view', 'indoor space', 'ceiling view', 'floor tiles'],
        
        # Nourriture (hors gastronomie)
        'food': ['pizza', 'burger', 'sandwich', 'pasta', 'dessert', 'cake', 'ice cream'],
        
        # Véhicules et routes
        'vehicles': ['car', 'voiture', 'automobile', 'parking lot', 'garage', 'traffic jam',
                    'highway', 'autoroute', 'license plate', 'plaque immatriculation',
                    'bus stop', 'arrêt bus', 'taxi', 'uber'],
        
        # Qualité photo
        'low_quality': ['blurry', 'flou', 'pixelated', 'low resolution', 'basse résolution',
                       'dark image', 'overexposed', 'surexposé', 'underexposed', 'sous-exposé',
                       'grainy', 'noise', 'bruit numérique'],
        
        # Images génériques
        'generic': ['stock photo', 'generic landscape', 'random', 'placeholder',
                   'empty sky', 'plain grass', 'pelouse vide', 'ciel vide'],
        
        # Illustrations/AI
        'artificial': ['illustration', 'drawing', 'sketch', 'cartoon', 'dessin',
                      'ai generated', 'artificial', 'cgi', '3d render', 'digital art',
                      'anime', 'manga', 'comic']
    }
    
    # ⚠️ Mots-clés de pénalité forte (pas de rejet mais -50 points)
    PENALTY_KEYWORDS = {
        'signs_text': ['text overlay', 'texte superposé', 'watermark', 'logo visible',
                      'advertisement', 'publicité', 'banner', 'panneau'],
        
        'modern_elements': ['modern building', 'glass tower', 'tour moderne',
                           'construction site', 'chantier', 'scaffolding', 'échafaudage'],
        
        'wrong_season': ['snow', 'neige', 'winter', 'hiver']  # Contexte dépendant
    }
    
    # ✅ Bonus forts (mots-clés qui donnent +20 points)
    BONUS_KEYWORDS = {
        'professional': ['professional photography', 'high quality', 'haute qualité',
                        'award winning', 'masterpiece', 'chef-d\'œuvre'],
        
        'iconic_view': ['iconic view', 'vue emblématique', 'panorama', 'aerial view',
                       'vue aérienne', 'drone shot', 'vue drone'],
        
        'landmark_visible': ['monument visible', 'landmark', 'point de repère',
                            'famous building', 'bâtiment célèbre'],
        
        'no_people': ['empty', 'vide', 'no people', 'sans personnes', 'deserted', 'désert'],
        
        'orientation': ['landscape orientation', '16:9', 'wide angle', 'grand angle']
    }
    
    @classmethod
    def apply_hard_filters(
        cls,
        image_description: str,
        activity_title: str,
        activity_category: str
    ) -> Tuple[bool, int, str]:
        """
        Applique les filtres stricts sur une image
        
        Args:
            image_description: Description de l'image (alt text, tags, etc.)
            activity_title: Titre de l'activité
            activity_category: Catégorie (culture, gastronomie, sport, etc.)
            
        Returns:
            (accept: bool, score_adjustment: int, reason: str)
            - accept: True si image acceptée, False si rejetée
            - score_adjustment: Points à ajouter/retirer (-50 à +20)
            - reason: Raison du rejet/bonus
        """
        desc_lower = image_description.lower()
        title_lower = activity_title.lower()
        
        # 1️⃣ REJETS AUTOMATIQUES
        
        # Personnes en premier plan (sauf pour activités sociales)
        if activity_category not in ['gastronomie', 'vie nocturne', 'détente']:
            for keyword in cls.REJECT_KEYWORDS['people_closeup']:
                if keyword in desc_lower:
                    return False, -100, f"🚫 REJET: Personnes en premier plan ({keyword})"
        
        # Photos intérieures pour monuments extérieurs
        if 'monument' in title_lower or 'tour' in title_lower or 'pont' in title_lower:
            for keyword in cls.REJECT_KEYWORDS['interior']:
                if keyword in desc_lower:
                    return False, -100, f"🚫 REJET: Photo intérieure pour monument extérieur ({keyword})"
        
        # Nourriture (hors gastronomie)
        if activity_category != 'gastronomie':
            food_count = sum(1 for kw in cls.REJECT_KEYWORDS['food'] if kw in desc_lower)
            if food_count >= 2:  # Au moins 2 mots-clés food
                return False, -100, "🚫 REJET: Photo de nourriture hors contexte gastronomie"
        
        # Véhicules et routes (sauf activités transport)
        if 'transport' not in title_lower and 'vélo' not in title_lower:
            vehicle_count = sum(1 for kw in cls.REJECT_KEYWORDS['vehicles'] if kw in desc_lower)
            if vehicle_count >= 2:
                return False, -100, "🚫 REJET: Véhicules/routes en premier plan"
        
        # Qualité photo
        for keyword in cls.REJECT_KEYWORDS['low_quality']:
            if keyword in desc_lower:
                return False, -100, f"🚫 REJET: Qualité photo insuffisante ({keyword})"
        
        # Images génériques
        for keyword in cls.REJECT_KEYWORDS['generic']:
            if keyword in desc_lower:
                return False, -100, f"🚫 REJET: Image trop générique ({keyword})"
        
        # Illustrations/AI (sauf musées/art)
        if 'musée' not in title_lower and 'museum' not in title_lower:
            for keyword in cls.REJECT_KEYWORDS['artificial']:
                if keyword in desc_lower:
                    return False, -100, f"🚫 REJET: Illustration/AI ({keyword})"
        
        # 2️⃣ PÉNALITÉS FORTES (-50 points)
        
        score_adjustment = 0
        reason_parts = []
        
        for category, keywords in cls.PENALTY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    score_adjustment -= 50
                    reason_parts.append(f"⚠️ Pénalité: {keyword}")
                    break  # Une seule pénalité par catégorie
        
        # 3️⃣ BONUS FORTS (+20 points max)
        
        bonus_points = 0
        for category, keywords in cls.BONUS_KEYWORDS.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    bonus_points += 20
                    reason_parts.append(f"✅ Bonus: {keyword}")
                    break  # Un seul bonus par catégorie
        
        score_adjustment += min(bonus_points, 40)  # Max +40 points de bonus
        
        if not reason_parts:
            reason_parts.append("✅ Aucun filtre déclenché")
        
        return True, score_adjustment, " | ".join(reason_parts)
    
    @classmethod
    def check_orientation(cls, width: int, height: int) -> Tuple[bool, int, str]:
        """
        Vérifie l'orientation de l'image (préférence pour paysage 16:9)
        
        Returns:
            (is_good, score_bonus, reason)
        """
        if width == 0 or height == 0:
            return True, 0, "Dimensions inconnues"
        
        ratio = width / height
        
        # Orientation paysage 16:9 (ratio ~1.77)
        if 1.6 <= ratio <= 1.9:
            return True, 15, "✅ Orientation paysage idéale (16:9)"
        
        # Orientation paysage acceptable
        elif 1.3 <= ratio < 1.6:
            return True, 5, "✅ Orientation paysage acceptable"
        
        # Orientation portrait (moins idéal pour bannières)
        elif ratio < 0.9:
            return True, -10, "⚠️ Orientation portrait (moins idéal)"
        
        # Carré
        elif 0.9 <= ratio <= 1.1:
            return True, 0, "⚠️ Format carré (neutre)"
        
        return True, 0, "Orientation standard"
