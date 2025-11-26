"""
Premium Fallback Service
Implements intelligent fallback logic for premium subcategory filters
to ensure users always get quality results even when specific subcategories
have limited activities in a given location.

Fallback Strategy:
1. Initial search: City center with specific subcategory
2. Geographic expansion: Nearby cities within 45-minute travel time
3. Category fallback: Parent category if still insufficient results
"""

import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timezone


class PremiumFallbackService:
    """
    Manages fallback logic for premium subcategory searches
    """
    
    # Minimum threshold for acceptable results
    MIN_RESULTS_THRESHOLD = 3
    
    # Maximum travel time in minutes
    MAX_TRAVEL_TIME_MINUTES = 45
    
    # Transport mode configurations (from server.py TRANSPORT_CONFIG)
    TRANSPORT_CONFIG = {
        "walking": {"max_distance": 3, "speed_kmh": 5},
        "cycling": {"max_distance": 15, "speed_kmh": 20},
        "driving": {"max_distance": 50, "speed_kmh": 50},
        "transit": {"max_distance": 30, "speed_kmh": 35}
    }
    
    # Subcategory to parent category mapping
    # Extracted from PREMIUM_CATEGORIES in server.py
    SUBCATEGORY_TO_PARENT = {
        # Culture & patrimoine
        "museums_exhibitions": "culture_heritage",
        "historical_monuments": "culture_heritage",
        "architecture": "culture_heritage",
        "art_design": "culture_heritage",
        "local_history": "culture_heritage",
        "religion_spirituality": "culture_heritage",
        "geek_pop_culture": "culture_heritage",
        
        # Gastronomie & boissons
        "local_restaurants": "gastronomy_drinks",
        "street_food": "gastronomy_drinks",
        "wines_vineyards": "gastronomy_drinks",
        "craft_beers_breweries": "gastronomy_drinks",
        "cooking_classes": "gastronomy_drinks",
        "traditional_markets": "gastronomy_drinks",
        
        # Nature & plein air
        "hiking_trekking": "nature_outdoors",
        "natural_parks": "nature_outdoors",
        "beaches": "nature_outdoors",
        "mountains_skiing": "nature_outdoors",
        "wildlife_safaris": "nature_outdoors",
        "gardens_botanic": "nature_outdoors",
        "ecotourism": "nature_outdoors",
        
        # Sport & aventure
        "cycling_mountain_biking": "sports_adventure",
        "surfing_water_sports": "sports_adventure",
        "diving_snorkeling": "sports_adventure",
        "climbing": "sports_adventure",
        "skiing_snowboarding": "sports_adventure",
        "kayaking_rafting": "sports_adventure",
        "paragliding_aerial": "sports_adventure",
        "running_urban_jogging": "sports_adventure",
        
        # Détente & bien-être
        "spas_thermal": "relaxation_wellness",
        "yoga_meditation": "relaxation_wellness",
        "wellness_retreats": "relaxation_wellness",
        "river_cruises": "relaxation_wellness",
        "private_beaches": "relaxation_wellness",
        
        # Vie nocturne & divertissement
        "bars_pubs": "nightlife_entertainment",
        "clubs_discotheques": "nightlife_entertainment",
        "concerts_festivals": "nightlife_entertainment",
        "theater_shows": "nightlife_entertainment",
        "casinos": "nightlife_entertainment",
        
        # Famille & enfants
        "zoos_aquariums": "family_children",
        "amusement_parks": "family_children",
        "creative_workshops": "family_children",
        "playgrounds_educational": "family_children",
        
        # Shopping & lifestyle
        "local_boutiques": "shopping_lifestyle",
        "shopping_centers": "shopping_lifestyle",
        "crafts_souvenirs": "shopping_lifestyle",
        "luxury_fashion": "shopping_lifestyle",
        
        # Expériences locales & immersives
        "traditional_villages": "local_immersive",
        "local_guided_tours": "local_immersive",
        "classes_workshops": "local_immersive",
        "volunteering_solidarity": "local_immersive",
        
        # Nouveaux profils de voyageurs
        "digital_nomads": "new_traveler_profiles",
        "sustainable_experiences": "new_traveler_profiles",
        "photography_tours": "new_traveler_profiles",
        "road_trips": "new_traveler_profiles"
    }
    
    @staticmethod
    def calculate_search_radius(transport_mode: str) -> float:
        """
        Calculate maximum search radius based on transport mode and 45-minute limit
        
        Args:
            transport_mode: Transport mode (walking, cycling, driving, transit)
            
        Returns:
            Maximum search radius in kilometers
        """
        config = PremiumFallbackService.TRANSPORT_CONFIG.get(
            transport_mode, 
            PremiumFallbackService.TRANSPORT_CONFIG["walking"]
        )
        
        speed_kmh = config["speed_kmh"]
        max_distance = config["max_distance"]
        
        # Calculate distance possible in 45 minutes
        distance_45min = (speed_kmh * PremiumFallbackService.MAX_TRAVEL_TIME_MINUTES) / 60
        
        # Use the smaller of: 45-minute distance or configured max_distance
        calculated_radius = min(distance_45min, max_distance)
        
        logging.info(
            f"🚗 Transport mode: {transport_mode} | "
            f"Speed: {speed_kmh} km/h | "
            f"45-min distance: {distance_45min:.1f} km | "
            f"Config max: {max_distance} km | "
            f"Final radius: {calculated_radius:.1f} km"
        )
        
        return calculated_radius
    
    @staticmethod
    def get_parent_category(subcategory_key: str) -> Optional[str]:
        """
        Get parent category key for a given subcategory
        
        Args:
            subcategory_key: Subcategory key (e.g., "volunteering_solidarity")
            
        Returns:
            Parent category key (e.g., "local_immersive") or None if not found
        """
        return PremiumFallbackService.SUBCATEGORY_TO_PARENT.get(subcategory_key)
    
    @staticmethod
    def should_apply_geographic_fallback(
        results_count: int,
        is_initial_search: bool = True
    ) -> bool:
        """
        Determine if geographic fallback should be applied
        
        Args:
            results_count: Number of activities found
            is_initial_search: Whether this is the first search attempt
            
        Returns:
            True if geographic fallback should be triggered
        """
        if results_count >= PremiumFallbackService.MIN_RESULTS_THRESHOLD:
            return False
            
        if is_initial_search:
            logging.warning(
                f"⚠️ Only {results_count} activities found. "
                f"Threshold: {PremiumFallbackService.MIN_RESULTS_THRESHOLD}. "
                f"Triggering GEOGRAPHIC FALLBACK..."
            )
            return True
            
        return False
    
    @staticmethod
    def should_apply_category_fallback(
        results_count: int,
        geographic_fallback_applied: bool = False
    ) -> bool:
        """
        Determine if category fallback should be applied
        
        Args:
            results_count: Number of activities found after geographic fallback
            geographic_fallback_applied: Whether geographic fallback was already tried
            
        Returns:
            True if category fallback should be triggered
        """
        if results_count >= PremiumFallbackService.MIN_RESULTS_THRESHOLD:
            return False
            
        if geographic_fallback_applied:
            logging.warning(
                f"⚠️ Still only {results_count} activities after geographic expansion. "
                f"Triggering CATEGORY FALLBACK to parent category..."
            )
            return True
            
        return False
    
    @staticmethod
    def build_fallback_prompt_addition(
        subcategory_keys: List[str],
        parent_categories: List[str],
        search_radius: float,
        destination: str,
        language: str = "fr"
    ) -> str:
        """
        Build additional prompt instructions for fallback logic
        
        Args:
            subcategory_keys: List of selected subcategory keys
            parent_categories: List of parent category keys
            search_radius: Maximum search radius in km
            destination: Destination city name
            language: User's language preference
            
        Returns:
            Additional prompt text for AI generation
        """
        translations = {
            "fr": {
                "expansion_note": "NOTE IMPORTANTE - EXPANSION GÉOGRAPHIQUE",
                "radius_info": f"Périmètre de recherche étendu : {search_radius:.1f} km autour de {destination}",
                "instruction": "Si les activités dans le centre-ville sont limitées :",
                "step1": f"1. Cherchez dans les villes avoisinantes dans un rayon de {search_radius:.1f} km",
                "step2": "2. Incluez les quartiers périphériques et banlieues",
                "step3": "3. Mentionnez clairement la distance/localisation de chaque activité",
                "fallback_note": "FALLBACK CATÉGORIE ACTIVÉ",
                "fallback_instruction": "Pas assez d'activités spécifiques trouvées. Élargissez aux catégories parentes :"
            },
            "en": {
                "expansion_note": "IMPORTANT NOTE - GEOGRAPHIC EXPANSION",
                "radius_info": f"Extended search radius: {search_radius:.1f} km around {destination}",
                "instruction": "If activities in city center are limited:",
                "step1": f"1. Search in nearby cities within {search_radius:.1f} km radius",
                "step2": "2. Include peripheral neighborhoods and suburbs",
                "step3": "3. Clearly mention distance/location of each activity",
                "fallback_note": "CATEGORY FALLBACK ENABLED",
                "fallback_instruction": "Not enough specific activities found. Expand to parent categories:"
            },
            "es": {
                "expansion_note": "NOTA IMPORTANTE - EXPANSIÓN GEOGRÁFICA",
                "radius_info": f"Radio de búsqueda ampliado: {search_radius:.1f} km alrededor de {destination}",
                "instruction": "Si las actividades en el centro son limitadas:",
                "step1": f"1. Busque en ciudades cercanas dentro de {search_radius:.1f} km",
                "step2": "2. Incluya barrios periféricos y suburbios",
                "step3": "3. Mencione claramente la distancia/ubicación de cada actividad",
                "fallback_note": "RESPALDO DE CATEGORÍA ACTIVADO",
                "fallback_instruction": "No se encontraron suficientes actividades específicas. Amplíe a categorías principales:"
            },
            "de": {
                "expansion_note": "WICHTIGER HINWEIS - GEOGRAFISCHE ERWEITERUNG",
                "radius_info": f"Erweiterter Suchradius: {search_radius:.1f} km um {destination}",
                "instruction": "Wenn Aktivitäten im Stadtzentrum begrenzt sind:",
                "step1": f"1. Suchen Sie in nahegelegenen Städten innerhalb von {search_radius:.1f} km",
                "step2": "2. Schließen Sie Randgebiete und Vororte ein",
                "step3": "3. Geben Sie deutlich Entfernung/Standort jeder Aktivität an",
                "fallback_note": "KATEGORIE-FALLBACK AKTIVIERT",
                "fallback_instruction": "Nicht genügend spezifische Aktivitäten gefunden. Erweitern Sie auf Hauptkategorien:"
            }
        }
        
        t = translations.get(language, translations["fr"])
        
        prompt_addition = f"""
        
🌍 {t['expansion_note']}:
{t['radius_info']}

{t['instruction']}
{t['step1']}
{t['step2']}
{t['step3']}
        """
        
        # Add category fallback note if applicable
        if parent_categories:
            prompt_addition += f"""
            
⚠️ {t['fallback_note']}:
{t['fallback_instruction']} {', '.join(parent_categories)}
            """
        
        return prompt_addition
    
    @staticmethod
    def log_fallback_metrics(
        destination: str,
        subcategories: List[str],
        initial_count: int,
        after_geographic: int,
        after_category: int,
        transport_mode: str,
        search_radius: float
    ):
        """
        Log detailed metrics about the fallback process for analytics
        
        Args:
            destination: Destination city
            subcategories: Selected subcategories
            initial_count: Results from initial search
            after_geographic: Results after geographic expansion
            after_category: Results after category fallback
            transport_mode: Transport mode used
            search_radius: Applied search radius
        """
        logging.info(
            f"📊 PREMIUM FALLBACK METRICS:\n"
            f"  Destination: {destination}\n"
            f"  Subcategories: {', '.join(subcategories)}\n"
            f"  Transport: {transport_mode} (radius: {search_radius:.1f} km)\n"
            f"  Results - Initial: {initial_count} | "
            f"Geographic: {after_geographic} | "
            f"Category: {after_category}\n"
            f"  Fallback triggered: {initial_count < PremiumFallbackService.MIN_RESULTS_THRESHOLD}"
        )
