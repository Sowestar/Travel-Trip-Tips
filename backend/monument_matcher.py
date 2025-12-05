"""
🎯 MONUMENT MATCHER - Système d'Appariement Intelligent
=========================================================

Apparie les activités générées avec la base de données interne de monuments
pour utiliser des données de haute qualité (images, descriptions, coords GPS).

Méthodes d'appariement:
1. Exact name match (100%)
2. Keyword similarity (cosine/jaccard)
3. Geographic proximity + name fuzzy match
4. Vision keywords matching

Si match > 70% → Utilise données internes
Sinon → Fallback sur pipeline standard (Groq → Pexels/Unsplash)

Author: Emergent AI Architecture Team
"""

import logging
from typing import Dict, List, Optional, Tuple
import re
from difflib import SequenceMatcher

try:
    from data.monuments_db import (
        MONUMENTS_DB,
        Monument,
        search_monuments_by_name,
        search_monuments_by_city,
        search_monuments_by_keywords
    )
    MONUMENTS_DB_AVAILABLE = True
except ImportError:
    MONUMENTS_DB_AVAILABLE = False
    logging.warning("⚠️ Monuments database not available")

logger = logging.getLogger(__name__)


class MonumentMatcher:
    """Système intelligent de matching activity ↔ monument"""
    
    def __init__(self):
        self.available = MONUMENTS_DB_AVAILABLE
        if self.available:
            logger.info(f"✅ MonumentMatcher initialized with {len(MONUMENTS_DB)} monuments")
        
    def normalize_name(self, name: str) -> str:
        """Normalise un nom pour comparaison"""
        # Retirer accents
        import unicodedata
        name = unicodedata.normalize('NFKD', name).encode('ASCII', 'ignore').decode('utf-8')
        
        # Minuscules, retirer ponctuation
        name = re.sub(r'[^\w\s]', '', name.lower())
        
        # Retirer mots communs
        stop_words = ['de', 'la', 'le', 'du', 'des', 'et', 'the', 'of', 'a', 'an']
        words = [w for w in name.split() if w not in stop_words]
        
        return ' '.join(words)
    
    def string_similarity(self, str1: str, str2: str) -> float:
        """Calcule similarité entre 2 strings (0-1)"""
        return SequenceMatcher(None, str1, str2).ratio()
    
    def keyword_overlap_score(self, keywords1: List[str], keywords2: List[str]) -> float:
        """Calcule score de overlap entre 2 listes de keywords"""
        if not keywords1 or not keywords2:
            return 0.0
        
        kw1_lower = set(k.lower() for k in keywords1)
        kw2_lower = set(k.lower() for k in keywords2)
        
        intersection = len(kw1_lower & kw2_lower)
        union = len(kw1_lower | kw2_lower)
        
        # Jaccard similarity
        return intersection / union if union > 0 else 0.0
    
    def geographic_distance(self, lat1: float, lng1: float, 
                          lat2: float, lng2: float) -> float:
        """Calcule distance géographique en km (formule haversine simplifiée)"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Rayon Terre en km
        
        dlat = radians(lat2 - lat1)
        dlng = radians(lng2 - lng1)
        
        a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def match_activity_to_monument(
        self,
        activity_title: str,
        city: str,
        country: str,
        activity_keywords: Optional[List[str]] = None,
        activity_lat: Optional[float] = None,
        activity_lng: Optional[float] = None
    ) -> Tuple[Optional[Monument], float, str]:
        """
        Apparie une activité à un monument de la base
        
        Args:
            activity_title: Titre de l'activité (ex: "Pyramides de Gizeh - Merveilles")
            city: Ville
            country: Pays
            activity_keywords: Keywords extraits (optionnel)
            activity_lat/lng: Coordonnées GPS (optionnel)
        
        Returns:
            (monument, score, method) où score ∈ [0, 1]
            method: "exact", "keywords", "geographic", "none"
        """
        if not self.available:
            return None, 0.0, "db_unavailable"
        
        # Nettoyer le titre (retirer descriptions après tiret)
        clean_title = activity_title.split('-')[0].strip()
        normalized_title = self.normalize_name(clean_title)
        
        best_match = None
        best_score = 0.0
        best_method = "none"
        
        # ========================================
        # MÉTHODE 1: EXACT NAME MATCH (priorité absolue)
        # ========================================
        for monument in MONUMENTS_DB.values():
            # Vérifier correspondance ville/pays
            if city.lower() not in monument.city.lower():
                continue
            if country.lower() not in monument.country.lower():
                continue
            
            # Normaliser noms du monument
            norm_name_fr = self.normalize_name(monument.name_fr)
            norm_name_en = self.normalize_name(monument.name_en)
            
            # Score de similarité string
            score_fr = self.string_similarity(normalized_title, norm_name_fr)
            score_en = self.string_similarity(normalized_title, norm_name_en)
            score = max(score_fr, score_en)
            
            # Si similarité > 85% → Match fort
            if score >= 0.85:
                if score > best_score:
                    best_match = monument
                    best_score = score
                    best_method = "exact_name"
        
        # Si match exact trouvé, retourner immédiatement
        if best_score >= 0.85:
            logger.info(f"   🎯 EXACT MATCH: {activity_title} → {best_match.name_en} (score: {best_score:.2f})")
            return best_match, best_score, best_method
        
        # ========================================
        # MÉTHODE 2: KEYWORD SIMILARITY
        # ========================================
        if activity_keywords:
            monuments_in_city = search_monuments_by_city(city, country)
            
            for monument in monuments_in_city:
                # Combiner tous les keywords du monument
                monument_all_keywords = (
                    monument.keywords + 
                    monument.vision_keywords +
                    [monument.name_en, monument.name_fr]
                )
                
                # Score overlap
                score = self.keyword_overlap_score(activity_keywords, monument_all_keywords)
                
                # Bonus si titre similaire
                title_sim = max(
                    self.string_similarity(normalized_title, self.normalize_name(monument.name_fr)),
                    self.string_similarity(normalized_title, self.normalize_name(monument.name_en))
                )
                
                # Score combiné (80% keywords, 20% title)
                combined_score = score * 0.8 + title_sim * 0.2
                
                if combined_score > best_score:
                    best_match = monument
                    best_score = combined_score
                    best_method = "keywords"
        
        # Si bon match keywords trouvé
        if best_score >= 0.70:
            logger.info(f"   🎯 KEYWORD MATCH: {activity_title} → {best_match.name_en} (score: {best_score:.2f})")
            return best_match, best_score, best_method
        
        # ========================================
        # MÉTHODE 3: GEOGRAPHIC PROXIMITY + NAME
        # ========================================
        if activity_lat and activity_lng:
            monuments_in_city = search_monuments_by_city(city, country)
            
            for monument in monuments_in_city:
                # Distance géographique
                distance_km = self.geographic_distance(
                    activity_lat, activity_lng,
                    monument.lat, monument.lng
                )
                
                # Score géographique (inverse distance, max 5km)
                geo_score = max(0, 1 - (distance_km / 5.0))
                
                # Score titre
                title_sim = max(
                    self.string_similarity(normalized_title, self.normalize_name(monument.name_fr)),
                    self.string_similarity(normalized_title, self.normalize_name(monument.name_en))
                )
                
                # Score combiné (60% geo, 40% title)
                combined_score = geo_score * 0.6 + title_sim * 0.4
                
                if combined_score > best_score:
                    best_match = monument
                    best_score = combined_score
                    best_method = "geographic"
        
        # Retourner le meilleur match trouvé (si > 70%)
        if best_score >= 0.70:
            logger.info(f"   🎯 GEO MATCH: {activity_title} → {best_match.name_en} (score: {best_score:.2f})")
            return best_match, best_score, best_method
        
        # Aucun match suffisant
        logger.info(f"   ⚠️ NO MATCH: {activity_title} (best score: {best_score:.2f}) → Using fallback")
        return None, best_score, "none"
    
    def enrich_activity_with_monument(
        self,
        activity: Dict,
        monument: Monument
    ) -> Dict:
        """
        Enrichit une activité avec les données du monument
        
        Args:
            activity: Dict de l'activité générée
            monument: Monument matché
        
        Returns:
            Activity enrichie avec données monument
        """
        # Copier l'activité
        enriched = activity.copy()
        
        # Remplacer/enrichir avec données monument
        enriched['monument_matched'] = True
        enriched['monument_id'] = monument.id
        enriched['coordinates'] = {
            'lat': monument.lat,
            'lng': monument.lng
        }
        
        # Utiliser images de haute qualité de la base
        if monument.images:
            enriched['image_url'] = monument.images[0]
            enriched['images'] = monument.images[:3]  # Max 3 images
        
        # Enrichir keywords
        if 'keywords' not in enriched:
            enriched['keywords'] = []
        enriched['keywords'].extend(monument.keywords[:5])
        
        # Ajouter catégories
        enriched['categories'] = monument.categories
        
        # Priorité booking
        enriched['booking_priority'] = monument.booking_priority
        
        logger.info(f"   ✅ Activity enriched with monument data: {monument.name_en}")
        
        return enriched


# ============================================================================
# 🧪 TESTS ET VALIDATION
# ============================================================================

def test_monument_matcher():
    """Tests du système de matching"""
    matcher = MonumentMatcher()
    
    if not matcher.available:
        print("❌ Cannot test: Monuments DB not available")
        return
    
    print("\n" + "="*70)
    print("🧪 TESTING MONUMENT MATCHER")
    print("="*70)
    
    # Test 1: Exact match
    print("\n📍 Test 1: Exact Name Match")
    monument, score, method = matcher.match_activity_to_monument(
        activity_title="Pyramides de Gizeh - Merveilles ancestrales",
        city="Cairo",
        country="Egypt"
    )
    print(f"   Result: {monument.name_en if monument else 'None'} | Score: {score:.2f} | Method: {method}")
    assert score >= 0.85, "Should have high exact match score"
    
    # Test 2: Keywords match
    print("\n📍 Test 2: Keyword Match")
    monument, score, method = matcher.match_activity_to_monument(
        activity_title="Tour Eiffel - Monument emblématique",
        city="Paris",
        country="France",
        activity_keywords=["eiffel", "tower", "paris", "iron", "landmark"]
    )
    print(f"   Result: {monument.name_en if monument else 'None'} | Score: {score:.2f} | Method: {method}")
    assert monument is not None and score >= 0.70, f"Should match Eiffel Tower (got score: {score:.2f})"
    
    # Test 3: No match (fallback)
    print("\n📍 Test 3: No Match (Fallback)")
    monument, score, method = matcher.match_activity_to_monument(
        activity_title="Restaurant local authentique",
        city="Paris",
        country="France"
    )
    print(f"   Result: {monument.name_en if monument else 'None'} | Score: {score:.2f} | Method: {method}")
    assert monument is None, "Should not match (restaurant not in monument DB)"
    
    print("\n" + "="*70)
    print("✅ ALL TESTS PASSED")
    print("="*70)


if __name__ == "__main__":
    test_monument_matcher()
