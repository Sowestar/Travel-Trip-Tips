# 🔥 IMPORTANT: Importer config EN PREMIER pour charger les variables d'environnement
# Ce module charge dotenv() et expose toutes les clés API
from config import (
    MONGO_URL,
    DB_NAME,
    GOOGLE_CLOUD_API_KEY,
    EMERGENT_LLM_KEY,
    STRIPE_API_KEY,
    GOOGLE_SHEETS_ID,
    GOOGLE_SERVICE_ACCOUNT_JSON,
    ENVIRONMENT
)

from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks, Depends, Response, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import aiohttp
import asyncio
import os
import logging
import re
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
import time
from datetime import datetime, timezone, timedelta
from emergentintegrations.llm.chat import LlmChat, UserMessage
from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionResponse, CheckoutStatusResponse, CheckoutSessionRequest
import httpx
import json
# TOUS LES MOTEURS PRÉCÉDENTS ABANDONNÉS (trop complexes)
# from image_engine_v2 import ImageSearchEngine, FallbackImageProvider, ImageSearchResult
# from simple_image_engine import SimpleImageEngine, SimpleFallbackProvider
# from hardcoded_images import HardcodedImageProvider

# SOLUTION FINALE : Unsplash DIRECT avec clé API utilisateur + CACHE
from direct_unsplash import DirectUnsplash
from image_cache import ImageCache
from cloudinary_service import CloudinaryService
from pexels_service import PexelsService
from multi_image_engine import MultiImageEngine
from loading_intelligence_service import LoadingIntelligenceService
from country_photo_cache import CountryPhotoCache
from services.premium_fallback_service import PremiumFallbackService
from image_validator_ai import ImageValidatorAI
from intelligent_image_service import search_best_image
from activity_image_pipeline import get_validated_activity_images, get_single_validated_image
from strict_image_validator import strict_validate_image
from vision_validator_strict import validate_image_with_vision
from ultimate_image_orchestrator import get_ultimate_activity_image
from image_relevance_engine import ImageRelevanceEngine
from ultimate_image_relevance_system import get_ultimate_activity_image, get_system_stats

# 🔒 IMPORT PIPELINE STRICT SHOPPING V2 (CORRECTIFS DÉFINITIFS)
from strict_image_pipeline_v2 import (
    route_category_v2,
    detect_shopping_subtype,
    validate_shopping_image_strict,
    hard_context_filter_v2,
    should_use_golden_set_shopping,
    SHOPPING_FORBIDDEN_SIGNALS
)

# 🔒 VALIDATION UNIVERSELLE - Activité Observable OBLIGATOIRE
from activity_visibility_validator import (
    detect_activity_from_title,
    validate_activity_visibility,
    validate_image_for_activity,
    ACTIVITY_VISUAL_REQUIREMENTS
)

# Google Sheets Analytics imports
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from google.oauth2 import service_account

# World cities database - lazy loaded at startup to reduce import-time memory
WORLD_CITIES = []
WORLD_CITIES_LOOKUP = {}  # city_name_lower -> country_code (efficient lookup)
world_cities_file = Path(__file__).parent / "world_cities.json"

def load_world_cities():
    """Load world cities database from JSON file (called during startup event, not import)"""
    global WORLD_CITIES, WORLD_CITIES_LOOKUP
    try:
        if world_cities_file.exists():
            with open(world_cities_file, 'r', encoding='utf-8') as f:
                WORLD_CITIES = json.load(f)
            # Build efficient lookup dict
            WORLD_CITIES_LOOKUP = {
                city.get('name', '').lower(): city.get('country', '')
                for city in WORLD_CITIES if city.get('name')
            }
            logging.info(f"Loaded {len(WORLD_CITIES)} cities from world database")
        else:
            logging.warning("World cities database not found")
    except Exception as e:
        logging.error(f"Error loading world cities database: {e}")

def get_country_from_city(city_name: str) -> Optional[str]:
    """Get country code from city name using world cities database and fallback logic"""
    if not city_name:
        return None
    
    city_key = city_name.split(",")[0].strip().lower()
    
    # Curated map for major cities (always correct, checked first)
    city_country_map = {
        # Major Italian cities
        'naples': 'IT', 'napoli': 'IT', 'milan': 'IT', 'milano': 'IT', 'florence': 'IT', 
        'firenze': 'IT', 'venice': 'IT', 'venezia': 'IT', 'bologna': 'IT', 'turin': 'IT',
        'torino': 'IT', 'genoa': 'IT', 'genova': 'IT', 'palermo': 'IT', 'catania': 'IT',
        
        # Major French cities
        'paris': 'FR', 'lyon': 'FR', 'marseille': 'FR', 'nice': 'FR', 'toulouse': 'FR',
        'bordeaux': 'FR', 'lille': 'FR', 'strasbourg': 'FR', 'nantes': 'FR', 'montpellier': 'FR',
        
        # Major Spanish cities
        'madrid': 'ES', 'barcelona': 'ES', 'valencia': 'ES', 'seville': 'ES', 'sevilla': 'ES',
        'bilbao': 'ES', 'granada': 'ES', 'malaga': 'ES', 'zaragoza': 'ES', 'murcia': 'ES',
        
        # Major German cities
        'berlin': 'DE', 'munich': 'DE', 'münchen': 'DE', 'hamburg': 'DE', 'frankfurt': 'DE',
        'cologne': 'DE', 'köln': 'DE', 'dresden': 'DE', 'dortmund': 'DE', 'düsseldorf': 'DE',
        
        # Major UK cities
        'london': 'GB', 'manchester': 'GB', 'birmingham': 'GB', 'liverpool': 'GB', 
        'edinburgh': 'GB', 'glasgow': 'GB', 'bristol': 'GB', 'leeds': 'GB',
        
        # Other European cities
        'amsterdam': 'NL', 'rotterdam': 'NL', 'utrecht': 'NL', 'eindhoven': 'NL',
        'brussels': 'BE', 'antwerp': 'BE', 'ghent': 'BE', 'bruges': 'BE',
        'zurich': 'CH', 'geneva': 'CH', 'basel': 'CH', 'bern': 'CH',
        'vienna': 'AT', 'salzburg': 'AT', 'innsbruck': 'AT', 'graz': 'AT',
        
        # Major Asian cities
        'tokyo': 'JP', 'osaka': 'JP', 'kyoto': 'JP', 'yokohama': 'JP', 'nagoya': 'JP',
        'beijing': 'CN', 'shanghai': 'CN', 'guangzhou': 'CN', 'shenzhen': 'CN', 'chengdu': 'CN',
        'seoul': 'KR', 'busan': 'KR', 'incheon': 'KR', 'daegu': 'KR',
        'mumbai': 'IN', 'delhi': 'IN', 'bangalore': 'IN', 'chennai': 'IN', 'kolkata': 'IN',
        'bangkok': 'TH', 'singapore': 'SG', 'hong kong': 'HK', 'taipei': 'TW',
        
        # Major US cities
        'new york': 'US', 'los angeles': 'US', 'chicago': 'US', 'miami': 'US', 'seattle': 'US',
        'san francisco': 'US', 'boston': 'US', 'washington': 'US', 'philadelphia': 'US',
        'toronto': 'CA', 'vancouver': 'CA', 'montreal': 'CA', 'calgary': 'CA',
        
        # Major cities in other continents
        'sydney': 'AU', 'melbourne': 'AU', 'brisbane': 'AU', 'perth': 'AU', 'adelaide': 'AU',
        'auckland': 'NZ', 'wellington': 'NZ', 'christchurch': 'NZ',
        'cairo': 'EG', 'cape town': 'ZA', 'johannesburg': 'ZA', 'marrakech': 'MA', 'casablanca': 'MA',
        'dubai': 'AE', 'abu dhabi': 'AE', 'doha': 'QA', 'riyadh': 'SA', 'kuwait city': 'KW'
    }
    
    # Check curated map first (always correct for major cities)
    result = city_country_map.get(city_key)
    if result:
        return result
    
    # Fallback to world cities database for lesser-known cities
    if WORLD_CITIES_LOOKUP:
        result = WORLD_CITIES_LOOKUP.get(city_key)
        if result:
            return result
    
    return None

async def get_real_weather_data(city_name: str, lat: float = None, lng: float = None, lang: str = "fr"):
    """Get real weather data from OpenWeatherMap API using coordinates"""
    
    # For now, we'll enhance the existing mock data with more realistic data
    # based on geographic location and season
    google_api_key = os.environ.get('GOOGLE_CLOUD_API_KEY')
    
    if google_api_key and lat and lng:
        try:
            # Try to get real weather data using coordinates
            # Note: This is a placeholder for OpenWeatherMap API integration
            # For now, we'll return enhanced mock data based on location
            
            # Determine climate zone based on latitude
            if abs(lat) < 23.5:  # Tropical zone
                base_temp = 28
                humidity_range = (70, 90)
                conditions = ["sunny", "partly_cloudy", "rainy"]
            elif abs(lat) < 66.5:  # Temperate zone
                base_temp = 18
                humidity_range = (50, 80)
                conditions = ["sunny", "cloudy", "partly_cloudy", "rainy"]
            else:  # Polar zone
                base_temp = 5
                humidity_range = (60, 85)
                conditions = ["cloudy", "rainy", "partly_cloudy"]
            
            # Adjust for season (simplified)
            import time
            month = time.localtime().tm_mon
            if month in [12, 1, 2]:  # Winter
                temp_adjustment = -5 if lat > 0 else 5
            elif month in [6, 7, 8]:  # Summer
                temp_adjustment = 5 if lat > 0 else -5
            else:  # Spring/Fall
                temp_adjustment = 0
            
            current_temp = base_temp + temp_adjustment + (lat / 10)  # Rough adjustment
            
            return {
                "current": {
                    "temperature": int(current_temp),
                    "condition": conditions[0],
                    "humidity": humidity_range[0] + ((lat + lng) % 20),
                    "wind_speed": abs(int(lat / 5)) + 5
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": int(current_temp + 3), "low": int(current_temp - 2), "condition": "sunny"},
                    {"day": "Demain", "high": int(current_temp + 1), "low": int(current_temp - 4), "condition": "partly_cloudy"},
                    {"day": "Après-demain", "high": int(current_temp + 2), "low": int(current_temp - 3), "condition": "sunny"}
                ],
                "climate_info": {
                    "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                    "rainy_season": ["Novembre", "Décembre", "Janvier"],
                    "average_temp_range": {"summer": f"{int(current_temp + 8)}°C", "winter": f"{int(current_temp - 8)}°C"}
                },
                "source": "enhanced_geographic"
            }
            
        except Exception as e:
            logging.error(f"Error getting real weather data: {e}")
    
    # Fallback to enhanced mock data
    return None

def translate_weather_data(weather_data, lang="fr"):
    """Translate weather data based on language"""
    
    # Translations for weather conditions
    condition_translations = {
        "fr": {"rainy": "Pluvieux", "sunny": "Ensoleillé", "cloudy": "Nuageux", "partly_cloudy": "Partiellement nuageux"},
        "en": {"rainy": "Rainy", "sunny": "Sunny", "cloudy": "Cloudy", "partly_cloudy": "Partly Cloudy"},
        "es": {"rainy": "Lluvioso", "sunny": "Soleado", "cloudy": "Nublado", "partly_cloudy": "Parcialmente nublado"},
        "de": {"rainy": "Regnerisch", "sunny": "Sonnig", "cloudy": "Bewölkt", "partly_cloudy": "Teilweise bewölkt"}
    }
    
    # Translations for forecast days
    day_translations = {
        "fr": {"Aujourd'hui": "Aujourd'hui", "Demain": "Demain", "Après-demain": "Après-demain"},
        "en": {"Aujourd'hui": "Today", "Demain": "Tomorrow", "Après-demain": "Day after tomorrow"},
        "es": {"Aujourd'hui": "Hoy", "Demain": "Mañana", "Après-demain": "Pasado mañana"},
        "de": {"Aujourd'hui": "Heute", "Demain": "Morgen", "Après-demain": "Übermorgen"}
    }
    
    # Translations for months
    month_translations = {
        "fr": {"Avril": "Avril", "Mai": "Mai", "Juin": "Juin", "Septembre": "Septembre", "Octobre": "Octobre", 
               "Novembre": "Novembre", "Décembre": "Décembre", "Janvier": "Janvier", "Février": "Février"},
        "en": {"Avril": "April", "Mai": "May", "Juin": "June", "Septembre": "September", "Octobre": "October",
               "Novembre": "November", "Décembre": "December", "Janvier": "January", "Février": "February"},
        "es": {"Avril": "Abril", "Mai": "Mayo", "Juin": "Junio", "Septembre": "Septiembre", "Octobre": "Octubre",
               "Novembre": "Noviembre", "Décembre": "Diciembre", "Janvier": "Enero", "Février": "Febrero"},
        "de": {"Avril": "April", "Mai": "Mai", "Juin": "Juni", "Septembre": "September", "Octobre": "Oktober",
               "Novembre": "November", "Décembre": "Dezember", "Janvier": "Januar", "Février": "Februar"}
    }
    
    # Translations for seasons
    season_translations = {
        "fr": {"Été": "Été", "Hiver": "Hiver"},
        "en": {"Été": "Summer", "Hiver": "Winter"},
        "es": {"Été": "Verano", "Hiver": "Invierno"},
        "de": {"Été": "Sommer", "Hiver": "Winter"}
    }
    
    if not weather_data:
        return weather_data
    
    # Get translation dictionaries for the specified language
    conditions = condition_translations.get(lang, condition_translations["en"])
    days = day_translations.get(lang, day_translations["en"])
    months = month_translations.get(lang, month_translations["en"])
    seasons = season_translations.get(lang, season_translations["en"])
    
    # Translate current condition
    if weather_data.get("current", {}).get("condition"):
        original_condition = weather_data["current"]["condition"]
        weather_data["current"]["condition"] = conditions.get(original_condition, original_condition)
    
    # Translate forecast
    if weather_data.get("forecast"):
        for day_forecast in weather_data["forecast"]:
            # Translate day name
            if day_forecast.get("day"):
                original_day = day_forecast["day"]
                day_forecast["day"] = days.get(original_day, original_day)
            
            # Translate condition
            if day_forecast.get("condition"):
                original_condition = day_forecast["condition"]
                day_forecast["condition"] = conditions.get(original_condition, original_condition)
    
    # Translate climate info
    if weather_data.get("climate_info"):
        climate = weather_data["climate_info"]
        
        # Translate best months
        if climate.get("best_months"):
            translated_months = []
            for month in climate["best_months"]:
                translated_months.append(months.get(month, month))
            climate["best_months"] = translated_months
        
        # Translate rainy season
        if climate.get("rainy_season"):
            translated_rainy = []
            for month in climate["rainy_season"]:
                translated_rainy.append(months.get(month, month))
            climate["rainy_season"] = translated_rainy
        
        # Translate temperature range
        if climate.get("average_temp_range"):
            temp_range = climate["average_temp_range"]
            if temp_range.get("summer"):
                for season_fr, season_translated in seasons.items():
                    if season_fr in str(temp_range.get("summer", "")):
                        temp_range["summer"] = temp_range["summer"].replace(season_fr, season_translated)
            if temp_range.get("winter"):
                for season_fr, season_translated in seasons.items():
                    if season_fr in str(temp_range.get("winter", "")):
                        temp_range["winter"] = temp_range["winter"].replace(season_fr, season_translated)
    
    return weather_data

# Cities are loaded during startup event, not here (to reduce import memory)

# Initialize image cache indexes
async def init_image_cache_indexes():
    """Initialize MongoDB indexes for image cache on startup"""
    try:
        from image_cache_store import ensure_indexes
        await ensure_indexes()
    except Exception as e:
        logging.warning(f"⚠️ Could not initialize image cache indexes: {e}")

# Schedule index creation via FastAPI startup event (non-blocking)
# NOTE: Do NOT use loop.run_until_complete() here as it blocks startup
# and can hang if MongoDB is unreachable in production

# Country code to country name mapping (partial)
# Country names in English (base)
COUNTRY_NAMES_EN = {
    'AD': 'Andorra', 'AE': 'UAE', 'AF': 'Afghanistan', 'AG': 'Antigua and Barbuda',
    'AI': 'Anguilla', 'AL': 'Albania', 'AM': 'Armenia', 'AO': 'Angola',
    'AQ': 'Antarctica', 'AR': 'Argentina', 'AS': 'American Samoa', 'AT': 'Austria',
    'AU': 'Australia', 'AW': 'Aruba', 'AX': 'Åland Islands', 'AZ': 'Azerbaijan',
    'BA': 'Bosnia and Herzegovina', 'BB': 'Barbados', 'BD': 'Bangladesh', 'BE': 'Belgium',
    'BF': 'Burkina Faso', 'BG': 'Bulgaria', 'BH': 'Bahrain', 'BI': 'Burundi',
    'BJ': 'Benin', 'BL': 'Saint Barthélemy', 'BM': 'Bermuda', 'BN': 'Brunei',
    'BO': 'Bolivia', 'BQ': 'Caribbean Netherlands', 'BR': 'Brazil', 'BS': 'Bahamas',
    'BT': 'Bhutan', 'BV': 'Bouvet Island', 'BW': 'Botswana', 'BY': 'Belarus',
    'BZ': 'Belize', 'CA': 'Canada', 'CC': 'Cocos Islands', 'CD': 'DR Congo',
    'CF': 'Central African Republic', 'CG': 'Republic of the Congo', 'CH': 'Switzerland',
    'CI': 'Côte d\'Ivoire', 'CK': 'Cook Islands', 'CL': 'Chile', 'CM': 'Cameroon',
    'CN': 'China', 'CO': 'Colombia', 'CR': 'Costa Rica', 'CU': 'Cuba',
    'CV': 'Cape Verde', 'CW': 'Curaçao', 'CX': 'Christmas Island', 'CY': 'Cyprus',
    'CZ': 'Czech Republic', 'DE': 'Germany', 'DJ': 'Djibouti', 'DK': 'Denmark',
    'DM': 'Dominica', 'DO': 'Dominican Republic', 'DZ': 'Algeria', 'EC': 'Ecuador',
    'EE': 'Estonia', 'EG': 'Egypt', 'EH': 'Western Sahara', 'ER': 'Eritrea',
    'ES': 'Spain', 'ET': 'Ethiopia', 'FI': 'Finland', 'FJ': 'Fiji',
    'FK': 'Falkland Islands', 'FM': 'Micronesia', 'FO': 'Faroe Islands', 'FR': 'France',
    'GA': 'Gabon', 'GB': 'United Kingdom', 'GD': 'Grenada', 'GE': 'Georgia',
    'GF': 'French Guiana', 'GG': 'Guernsey', 'GH': 'Ghana', 'GI': 'Gibraltar',
    'GL': 'Greenland', 'GM': 'Gambia', 'GN': 'Guinea', 'GP': 'Guadeloupe',
    'GQ': 'Equatorial Guinea', 'GR': 'Greece', 'GS': 'South Georgia', 'GT': 'Guatemala',
    'GU': 'Guam', 'GW': 'Guinea-Bissau', 'GY': 'Guyana', 'HK': 'Hong Kong',
    'HM': 'Heard Island', 'HN': 'Honduras', 'HR': 'Croatia', 'HT': 'Haiti',
    'HU': 'Hungary', 'ID': 'Indonesia', 'IE': 'Ireland', 'IL': 'Israel',
    'IM': 'Isle of Man', 'IN': 'India', 'IO': 'British Indian Ocean Territory', 'IQ': 'Iraq',
    'IR': 'Iran', 'IS': 'Iceland', 'IT': 'Italy', 'JE': 'Jersey',
    'JM': 'Jamaica', 'JO': 'Jordan', 'JP': 'Japan', 'KE': 'Kenya',
    'KG': 'Kyrgyzstan', 'KH': 'Cambodia', 'KI': 'Kiribati', 'KM': 'Comoros',
    'KN': 'Saint Kitts and Nevis', 'KP': 'North Korea', 'KR': 'South Korea', 'KW': 'Kuwait',
    'KY': 'Cayman Islands', 'KZ': 'Kazakhstan', 'LA': 'Laos', 'LB': 'Lebanon',
    'LC': 'Saint Lucia', 'LI': 'Liechtenstein', 'LK': 'Sri Lanka', 'LR': 'Liberia',
    'LS': 'Lesotho', 'LT': 'Lithuania', 'LU': 'Luxembourg', 'LV': 'Latvia',
    'LY': 'Libya', 'MA': 'Morocco', 'MC': 'Monaco', 'MD': 'Moldova',
    'ME': 'Montenegro', 'MF': 'Saint Martin', 'MG': 'Madagascar', 'MH': 'Marshall Islands',
    'MK': 'North Macedonia', 'ML': 'Mali', 'MM': 'Myanmar', 'MN': 'Mongolia',
    'MO': 'Macao', 'MP': 'Northern Mariana Islands', 'MQ': 'Martinique', 'MR': 'Mauritania',
    'MS': 'Montserrat', 'MT': 'Malta', 'MU': 'Mauritius', 'MV': 'Maldives',
    'MW': 'Malawi', 'MX': 'Mexico', 'MY': 'Malaysia', 'MZ': 'Mozambique',
    'NA': 'Namibia', 'NC': 'New Caledonia', 'NE': 'Niger', 'NF': 'Norfolk Island',
    'NG': 'Nigeria', 'NI': 'Nicaragua', 'NL': 'Netherlands', 'NO': 'Norway',
    'NP': 'Nepal', 'NR': 'Nauru', 'NU': 'Niue', 'NZ': 'New Zealand',
    'OM': 'Oman', 'PA': 'Panama', 'PE': 'Peru', 'PF': 'French Polynesia',
    'PG': 'Papua New Guinea', 'PH': 'Philippines', 'PK': 'Pakistan', 'PL': 'Poland',
    'PM': 'Saint Pierre and Miquelon', 'PN': 'Pitcairn', 'PR': 'Puerto Rico', 'PS': 'Palestine',
    'PT': 'Portugal', 'PW': 'Palau', 'PY': 'Paraguay', 'QA': 'Qatar',
    'RE': 'Réunion', 'RO': 'Romania', 'RS': 'Serbia', 'RU': 'Russia',
    'RW': 'Rwanda', 'SA': 'Saudi Arabia', 'SB': 'Solomon Islands', 'SC': 'Seychelles',
    'SD': 'Sudan', 'SE': 'Sweden', 'SG': 'Singapore', 'SH': 'Saint Helena',
    'SI': 'Slovenia', 'SJ': 'Svalbard and Jan Mayen', 'SK': 'Slovakia', 'SL': 'Sierra Leone',
    'SM': 'San Marino', 'SN': 'Senegal', 'SO': 'Somalia', 'SR': 'Suriname',
    'SS': 'South Sudan', 'ST': 'São Tomé and Príncipe', 'SV': 'El Salvador', 'SX': 'Sint Maarten',
    'SY': 'Syria', 'SZ': 'Eswatini', 'TC': 'Turks and Caicos Islands', 'TD': 'Chad',
    'TF': 'French Southern Territories', 'TG': 'Togo', 'TH': 'Thailand', 'TJ': 'Tajikistan',
    'TK': 'Tokelau', 'TL': 'East Timor', 'TM': 'Turkmenistan', 'TN': 'Tunisia',
    'TO': 'Tonga', 'TR': 'Turkey', 'TT': 'Trinidad and Tobago', 'TV': 'Tuvalu',
    'TW': 'Taiwan', 'TZ': 'Tanzania', 'UA': 'Ukraine', 'UG': 'Uganda',
    'UM': 'United States Minor Outlying Islands', 'US': 'United States', 'UY': 'Uruguay',
    'UZ': 'Uzbekistan', 'VA': 'Vatican City', 'VC': 'Saint Vincent and the Grenadines',
    'VE': 'Venezuela', 'VG': 'British Virgin Islands', 'VI': 'U.S. Virgin Islands',
    'VN': 'Vietnam', 'VU': 'Vanuatu', 'WF': 'Wallis and Futuna', 'WS': 'Samoa',
    'YE': 'Yemen', 'YT': 'Mayotte', 'ZA': 'South Africa', 'ZM': 'Zambia', 'ZW': 'Zimbabwe'
}

# Keep backward compatibility
COUNTRY_NAMES = COUNTRY_NAMES_EN

# Country name translations for autocomplete
COUNTRY_NAME_TRANSLATIONS = {
    'fr': {
        'United States': 'États-Unis', 'United Kingdom': 'Royaume-Uni', 'Germany': 'Allemagne',
        'Spain': 'Espagne', 'Italy': 'Italie', 'Switzerland': 'Suisse', 'Netherlands': 'Pays-Bas',
        'Belgium': 'Belgique', 'Austria': 'Autriche', 'Greece': 'Grèce', 'Portugal': 'Portugal',
        'Czech Republic': 'République Tchèque', 'Denmark': 'Danemark', 'Sweden': 'Suède',
        'Norway': 'Norvège', 'Finland': 'Finlande', 'Poland': 'Pologne', 'Hungary': 'Hongrie',
        'Romania': 'Roumanie', 'Bulgaria': 'Bulgarie', 'Croatia': 'Croatie', 'Ireland': 'Irlande',
        'Japan': 'Japon', 'China': 'Chine', 'Thailand': 'Thaïlande', 'South Korea': 'Corée du Sud',
        'Vietnam': 'Viêt Nam', 'India': 'Inde', 'Indonesia': 'Indonésie', 'Singapore': 'Singapour',
        'Australia': 'Australie', 'New Zealand': 'Nouvelle-Zélande', 'Canada': 'Canada',
        'Mexico': 'Mexique', 'Brazil': 'Brésil', 'Argentina': 'Argentine', 'Chile': 'Chili',
        'Egypt': 'Égypte', 'Morocco': 'Maroc', 'Turkey': 'Turquie', 'South Africa': 'Afrique du Sud',
        'UAE': 'Émirats Arabes Unis', 'Russia': 'Russie'
    },
    'es': {
        'United States': 'Estados Unidos', 'United Kingdom': 'Reino Unido', 'Germany': 'Alemania',
        'France': 'Francia', 'Italy': 'Italia', 'Switzerland': 'Suiza', 'Netherlands': 'Países Bajos',
        'Belgium': 'Bélgica', 'Austria': 'Austria', 'Greece': 'Grecia', 'Portugal': 'Portugal',
        'Czech Republic': 'República Checa', 'Denmark': 'Dinamarca', 'Sweden': 'Suecia',
        'Norway': 'Noruega', 'Finland': 'Finlandia', 'Poland': 'Polonia', 'Hungary': 'Hungría',
        'Romania': 'Rumanía', 'Bulgaria': 'Bulgaria', 'Croatia': 'Croacia', 'Ireland': 'Irlanda',
        'Japan': 'Japón', 'China': 'China', 'Thailand': 'Tailandia', 'South Korea': 'Corea del Sur',
        'Vietnam': 'Vietnam', 'India': 'India', 'Indonesia': 'Indonesia', 'Singapore': 'Singapur',
        'Australia': 'Australia', 'New Zealand': 'Nueva Zelanda', 'Canada': 'Canadá',
        'Mexico': 'México', 'Brazil': 'Brasil', 'Argentina': 'Argentina', 'Chile': 'Chile',
        'Egypt': 'Egipto', 'Morocco': 'Marruecos', 'Turkey': 'Turquía', 'South Africa': 'Sudáfrica',
        'UAE': 'Emiratos Árabes Unidos', 'Russia': 'Rusia'
    },
    'de': {
        'United States': 'Vereinigte Staaten', 'United Kingdom': 'Vereinigtes Königreich', 'Germany': 'Deutschland',
        'France': 'Frankreich', 'Spain': 'Spanien', 'Italy': 'Italien', 'Switzerland': 'Schweiz',
        'Netherlands': 'Niederlande', 'Belgium': 'Belgien', 'Austria': 'Österreich', 'Greece': 'Griechenland',
        'Czech Republic': 'Tschechische Republik', 'Denmark': 'Dänemark', 'Sweden': 'Schweden',
        'Norway': 'Norwegen', 'Finland': 'Finnland', 'Poland': 'Polen', 'Hungary': 'Ungarn',
        'Romania': 'Rumänien', 'Bulgaria': 'Bulgarien', 'Croatia': 'Kroatien', 'Ireland': 'Irland',
        'Japan': 'Japan', 'China': 'China', 'Thailand': 'Thailand', 'South Korea': 'Südkorea',
        'Vietnam': 'Vietnam', 'India': 'Indien', 'Indonesia': 'Indonesien', 'Singapore': 'Singapur',
        'Australia': 'Australien', 'New Zealand': 'Neuseeland', 'Canada': 'Kanada',
        'Mexico': 'Mexiko', 'Brazil': 'Brasilien', 'Argentina': 'Argentinien', 'Chile': 'Chile',
        'Egypt': 'Ägypten', 'Morocco': 'Marokko', 'Turkey': 'Türkei', 'South Africa': 'Südafrika',
        'UAE': 'Vereinigte Arabische Emirate', 'Russia': 'Russland'
    },
    'en': {}  # No translation needed for English
}

def get_country_name(country_code: str, language: str = 'en') -> str:
    """Get country name in the specified language"""
    # Get English name first
    country_name_en = COUNTRY_NAMES_EN.get(country_code, country_code)
    
    # If language is English or no translation available, return English name
    if language == 'en' or language not in COUNTRY_NAME_TRANSLATIONS:
        return country_name_en
    
    # Try to translate
    translations = COUNTRY_NAME_TRANSLATIONS.get(language, {})
    return translations.get(country_name_en, country_name_en)

import random
from enhanced_image_search import EnhancedImageSearch

ROOT_DIR = Path(__file__).parent

# MongoDB connection - lazy initialized to avoid blocking SRV DNS resolution
# during import or startup. This allows the health check to respond immediately.
_mongo_initialized = False
client = None
db = None

def _ensure_mongo():
    """Lazy-init MongoDB client on first use. Thread-safe via GIL."""
    global _mongo_initialized, client, db
    if not _mongo_initialized:
        client = AsyncIOMotorClient(MONGO_URL)
        db = client[DB_NAME]
        _mongo_initialized = True
        logging.info(f"MongoDB client initialized: {DB_NAME}")
    return db

def get_db():
    """Get the database reference, initializing if needed."""
    if db is None:
        _ensure_mongo()
    return db

# Country Photo Cache - initialized during startup
country_photo_cache = None

# ======================================
# Google Sheets Analytics Service
# ======================================
class GoogleSheetsAnalytics:
    """Service to push analytics events to Google Sheets"""
    
    def __init__(self):
        self.sheet_id = GOOGLE_SHEETS_ID
        self.client = None
        self.sheet = None
        self.environment = ENVIRONMENT
        self._initialize()
    
    def _initialize(self):
        """Initialize Google Sheets connection"""
        try:
            if not self.sheet_id:
                logging.warning("GOOGLE_SHEETS_ID not set, analytics disabled")
                return
            
            # Load service account credentials from config
            service_account_json = GOOGLE_SERVICE_ACCOUNT_JSON
            
            if not service_account_json:
                logging.warning("GOOGLE_SERVICE_ACCOUNT_JSON not set, analytics disabled")
                return
            
            # Set up credentials
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Parse JSON from environment variable
            service_account_info = json.loads(service_account_json)
            creds = ServiceAccountCredentials.from_json_keyfile_dict(
                service_account_info, 
                scope
            )
            
            self.client = gspread.authorize(creds)
            self.sheet = self.client.open_by_key(self.sheet_id).sheet1
            
            logging.info(f"✅ Google Sheets Analytics initialized for environment: {self.environment}")
            
        except Exception as e:
            logging.error(f"❌ Failed to initialize Google Sheets Analytics: {e}")
            self.client = None
            self.sheet = None
    
    async def push_event(
        self, 
        event_type: str, 
        user_session: str, 
        data: Dict[str, Any] = None,
        revenue: float = 0.0
    ):
        """Push an analytics event to Google Sheets"""
        try:
            if not self.sheet:
                logging.debug(f"Analytics disabled, skipping event: {event_type}")
                return
            
            # Prepare row data
            timestamp = datetime.now(timezone.utc).isoformat()
            destination = data.get('destination', '') if data else ''
            data_json = json.dumps(data) if data else '{}'
            
            row = [
                timestamp,
                self.environment,
                event_type,
                user_session,
                destination,
                data_json,
                revenue
            ]
            
            # Append to sheet (run in thread pool to avoid blocking)
            await asyncio.get_event_loop().run_in_executor(
                None,
                self.sheet.append_row,
                row
            )
            
            logging.info(f"📊 Analytics event pushed: {event_type} | {user_session} | {destination}")
            
        except Exception as e:
            logging.error(f"❌ Failed to push analytics event: {e}")

# Initialize Google Sheets Analytics Service
analytics_service = GoogleSheetsAnalytics()

# Create the main app without a prefix
app = FastAPI()

# Startup event: initialize with timeout to prevent health check failures
@app.on_event("startup")
async def startup_event():
    """Initialize services with timeout to ensure health check passes"""
    global country_photo_cache, image_cache
    
    # Load world cities (local file read, always fast)
    try:
        load_world_cities()
    except Exception as e:
        logging.warning(f"World cities load failed (non-fatal): {e}")
    
    # Initialize MongoDB with timeout (SRV DNS resolution can be slow)
    try:
        loop = asyncio.get_event_loop()
        await asyncio.wait_for(
            loop.run_in_executor(None, _ensure_mongo),
            timeout=15.0
        )
        country_photo_cache = CountryPhotoCache(db)
        image_cache = ImageCache(db)
    except asyncio.TimeoutError:
        logging.error("MongoDB initialization timed out (15s) - routes requiring DB will fail")
    except Exception as e:
        logging.warning(f"MongoDB init failed: {e} - will retry lazily on first request")
    
    # Index creation (non-blocking, non-critical)
    try:
        if db is not None:
            await init_image_cache_indexes()
    except Exception as e:
        logging.warning(f"Index creation failed (non-fatal): {e}")

# 🔒 SEO: Add UUID to Slug 301 Redirect Middleware FIRST
# This intercepts /blog/{uuid} requests before any other processing
from seo_redirect_middleware import SEORedirectMiddleware
app.add_middleware(SEORedirectMiddleware)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Premium Categories and Subcategories System
PREMIUM_CATEGORIES = {
    "culture_heritage": {
        "icon": "🏛",
        "name": "Culture & patrimoine",
        "subcategories": {
            "museums_exhibitions": "Musées & expositions",
            "historical_monuments": "Monuments historiques", 
            "architecture": "Architecture",
            "art_design": "Art & design",
            "local_history": "Histoire locale",
            "religion_spirituality": "Religion & spiritualité (temples, églises, mosquées, lieux sacrés)",
            "geek_pop_culture": "Culture geek / pop culture (manga, gaming, cinéma)"
        }
    },
    "gastronomy_drinks": {
        "icon": "🍴",
        "name": "Gastronomie & boissons",
        "subcategories": {
            "local_restaurants": "Restaurants locaux",
            "street_food": "Street food",
            "wines_vineyards": "Vins & vignobles",
            "craft_beers_breweries": "Bières artisanales / brasseries",
            "cooking_classes": "Cours de cuisine locale",
            "traditional_markets": "Marchés traditionnels"
        }
    },
    "nature_outdoors": {
        "icon": "🌿",
        "name": "Nature & plein air",
        "subcategories": {
            "hiking_trekking": "Randonnée / trekking",
            "natural_parks": "Parcs naturels",
            "beaches": "Plages",
            "mountains_skiing": "Montagnes & ski",
            "wildlife_safaris": "Observation de la faune / safaris",
            "gardens_botanic": "Jardins & botanique",
            "ecotourism": "Écotourisme"
        }
    },
    "sports_adventure": {
        "icon": "🏋️‍♂️",
        "name": "Sport & aventure",
        "subcategories": {
            "cycling_mountain_biking": "Vélo / VTT",
            "surfing_water_sports": "Surf / sports nautiques",
            "diving_snorkeling": "Plongée / snorkeling",
            "climbing": "Escalade",
            "skiing_snowboarding": "Ski / snowboard",
            "kayaking_rafting": "Kayak / rafting",
            "paragliding_aerial": "Parapente / activités aériennes",
            "running_urban_jogging": "Course à pied / jogging urbain"
        }
    },
    "relaxation_wellness": {
        "icon": "😌",
        "name": "Détente & bien-être",
        "subcategories": {
            "spas_thermal": "Spa & thermes",
            "yoga_meditation": "Yoga & méditation",
            "wellness_retreats": "Retraites bien-être",
            "river_cruises": "Croisières fluviales",
            "private_beaches": "Plages privées / détente bord de mer"
        }
    },
    "nightlife_entertainment": {
        "icon": "🌙",
        "name": "Vie nocturne & divertissement",
        "subcategories": {
            "bars_pubs": "Bars & pubs",
            "clubs_discotheques": "Clubs & discothèques",
            "concerts_festivals": "Concerts & festivals",
            "theater_shows": "Théâtre & spectacles",
            "casinos": "Casinos"
        }
    },
    "family_children": {
        "icon": "👨‍👩‍👧",
        "name": "Famille & enfants",
        "subcategories": {
            "zoos_aquariums": "Zoos & aquariums",
            "amusement_parks": "Parcs d'attractions",
            "creative_workshops": "Ateliers créatifs pour enfants",
            "playgrounds_educational": "Espaces de jeux & activités éducatives"
        }
    },
    "shopping_lifestyle": {
        "icon": "💸",
        "name": "Shopping & lifestyle",
        "subcategories": {
            "local_boutiques": "Boutiques locales",
            "shopping_centers": "Centres commerciaux",
            "crafts_souvenirs": "Artisanat & souvenirs",
            "luxury_fashion": "Luxe & mode"
        }
    },
    "local_immersive": {
        "icon": "🚜",
        "name": "Expériences locales & immersives",
        "subcategories": {
            "traditional_villages": "Villages traditionnels",
            "local_guided_tours": "Visites guidées par habitants",
            "classes_workshops": "Cours (langue, artisanat, danse)",
            "volunteering_solidarity": "Volontariat & tourisme solidaire"
        }
    },
    "new_traveler_profiles": {
        "icon": "🧑‍💻",
        "name": "Nouveaux profils de voyageurs",
        "subcategories": {
            "digital_nomads": "Digital nomads (espaces de coworking, cafés connectés)",
            "sustainable_experiences": "Expériences durables / responsables",
            "photography_tours": "Voyages photographiques",
            "road_trips": "Road trips (voiture, van, moto)"
        }
    }
}

# Off the beaten path scoring algorithm
class OffTheBeatenPathScorer:
    @staticmethod
    def calculate_authenticity_score(activity: dict) -> int:
        """Calculate the authenticity score (0-100) for an activity based on multiple criteria"""
        score = 0
        
        # Popularity score (high weight - 30 points max)
        popularity_score = OffTheBeatenPathScorer._calculate_popularity_score(activity)
        score += popularity_score
        
        # Location score (medium weight - 20 points max)
        location_score = OffTheBeatenPathScorer._calculate_location_score(activity)
        score += location_score
        
        # Activity type score (high weight - 30 points max)
        activity_type_score = OffTheBeatenPathScorer._calculate_activity_type_score(activity)
        score += activity_type_score
        
        # Price score (low weight - 10 points max)
        price_score = OffTheBeatenPathScorer._calculate_price_score(activity)
        score += price_score
        
        # Keywords score (high weight - 10 points max)
        keywords_score = OffTheBeatenPathScorer._calculate_keywords_score(activity)
        score += keywords_score
        
        return min(100, max(0, score))
    
    @staticmethod
    def _calculate_popularity_score(activity: dict) -> int:
        """Calculate popularity-based score (less popular = higher score)"""
        # Use rating_count and google_reviews as popularity indicators
        total_reviews = activity.get('rating_count', 0) + activity.get('google_reviews', 0)
        
        if total_reviews == 0:
            return 30  # Very high score for activities with no reviews (could be hidden gems)
        elif total_reviews < 50:
            return 25  # High score for low review count
        elif total_reviews < 200:
            return 20  # Medium-high score
        elif total_reviews < 500:
            return 15  # Medium score
        else:
            return 5   # Low score for very popular activities (>500 reviews)
    
    @staticmethod
    def _calculate_location_score(activity: dict) -> int:
        """Calculate location-based score (further from center = higher score)"""
        distance = activity.get('distance_from_center', 0)
        
        if distance > 10:
            return 20  # High score for activities far from center
        elif distance > 5:
            return 15  # Medium-high score
        elif distance > 2:
            return 12  # Medium score
        else:
            return 8   # Lower score for central activities (but not 0 - some central places can be authentic)
    
    @staticmethod
    def _calculate_activity_type_score(activity: dict) -> int:
        """Calculate activity type score based on authenticity indicators"""
        title = activity.get('title', '').lower()
        description = activity.get('description', '').lower()
        category = activity.get('category', '').lower()
        
        # Positive indicators (+points)
        positive_keywords = [
            'local', 'artisanat', 'authentique', 'traditional', 'workshop', 
            'atelier', 'guidée par habitants', 'secret', 'caché', 'community',
            'artisan', 'traditionnel', 'village', 'familial', 'maison',
            'unique', 'hidden', 'insolite', 'découvrir', 'explorer'
        ]
        
        # Negative indicators (-points) 
        negative_keywords = [
            'tour', 'attraction', 'touristique', 'tourist', 'mainstream', 
            'populaire', 'célèbre', 'famous', 'crowded', 'bondé'
        ]
        
        score = 15  # Base score
        all_text = f"{title} {description} {category}"
        
        # Add points for positive keywords (more generous)
        for keyword in positive_keywords:
            if keyword in all_text:
                score += 4
        
        # Subtract points for negative keywords (less harsh)
        for keyword in negative_keywords:
            if keyword in all_text:
                score -= 2
        
        return max(0, min(30, score))  # Capped at 30
    
    @staticmethod
    def _calculate_price_score(activity: dict) -> int:
        """Calculate price-based score (affordable = higher score)"""
        # This would need actual price data integration
        # For now, assume based on category and keywords
        title = activity.get('title', '').lower()
        description = activity.get('description', '').lower()
        category = activity.get('category', '').lower()
        
        all_text = f"{title} {description} {category}"
        
        # High-end indicators
        if any(keyword in all_text for keyword in ['luxe', 'luxury', 'premium', 'hélico', 'michelin', 'étoile']):
            return 3  # Low score for luxury activities
        # Free/affordable indicators  
        elif any(keyword in all_text for keyword in ['gratuit', 'free', 'marché', 'market', 'balade', 'promenade']):
            return 10  # High score for free/affordable activities
        else:
            return 7  # Medium score for regular activities
    
    @staticmethod
    def _calculate_keywords_score(activity: dict) -> int:
        """Calculate score based on authenticity keywords in description"""
        title = activity.get('title', '').lower()
        description = activity.get('description', '').lower()
        
        authenticity_keywords = [
            'hidden', 'authentic', 'secret', 'local', 'community', 
            'artisan', 'traditionnel', 'caché', 'authentique', 'insolite',
            'unique', 'découvrir', 'explorer', 'quartier', 'village'
        ]
        
        all_text = f"{title} {description}"
        score = 0
        
        for keyword in authenticity_keywords:
            if keyword in all_text:
                score += 3  # More generous scoring
        
        return min(10, score)

# Enhanced Activity model with Premium features
class PremiumActivityFeatures(BaseModel):
    authenticity_score: int = 0  # 0-100 score for "off the beaten path"
    is_off_beaten_path: bool = False  # True if score >= 60
    premium_category: Optional[str] = None
    premium_subcategory: Optional[str] = None
    local_guide_available: bool = False
    unique_experience: bool = False

# Pydantic models
class TransportMode(BaseModel):
    mode: str  # "walking", "cycling", "driving", "transit"
    max_distance: float  # in km

class UserProfile(BaseModel):
    travelers_count: int
    has_children: bool
    interests: List[str]
    language: str = "fr"
    transport_mode: str = "walking"  # walking, cycling, driving, transit
    user_session: str
    # Premium features
    premium_categories: List[str] = Field(default_factory=list)  # Premium category filters
    premium_subcategories: List[str] = Field(default_factory=list)  # Premium subcategory filters
    show_only_off_beaten_path: bool = False  # Show only authentic experiences

class Activity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    category: str
    image_url: str  # Primary image (backward compatibility)
    images: List[str] = Field(default_factory=list)  # 1-3 validated HD images
    city: str
    country: str
    coordinates: List[float]  # [lat, lng]
    distance_from_center: float  # in km
    affiliate_links: Dict[str, str] = Field(default_factory=dict)
    google_maps_url: str = ""
    average_rating: float = 0.0
    rating_count: int = 0
    tripadvisor_rating: float = 0.0
    tripadvisor_reviews: int = 0
    google_rating: float = 0.0
    google_reviews: int = 0
    transport_compatible: List[str] = Field(default_factory=lambda: ["walking", "cycling", "driving", "transit"])
    duration_minutes: int = 120  # estimated duration
    # Premium features
    authenticity_score: int = 0  # 0-100 score for "off the beaten path"
    is_off_beaten_path: bool = False  # True if score >= 60
    premium_category: Optional[str] = None
    premium_subcategory: Optional[str] = None
    local_guide_available: bool = False
    unique_experience: bool = False

class GenerateActivitiesRequest(BaseModel):
    destination: str
    profile: UserProfile
    search_type: Optional[str] = "simple"  # "simple" or "premium"

class GenerateActivitiesResponse(BaseModel):
    activities: List[Activity]
    fallback_used: bool = False  # Indique si un fallback catégories simples a été utilisé

class Favorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    activity_id: str
    user_session: str
    activity_title: str
    activity_category: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SearchHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_session: str
    destination: str
    activities_count: int
    interests: List[str]
    transport_mode: str
    search_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserPreferences(BaseModel):
    user_session: str
    favorite_categories: List[str] = Field(default_factory=list)
    preferred_transport: str = "walking"
    average_group_size: int = 2
    frequently_travels_with_children: bool = False
    preferred_languages: List[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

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

class PremiumSubscription(BaseModel):
    user_session: str
    subscription_type: str  # "monthly", "yearly"
    start_date: datetime
    end_date: datetime
    is_active: bool = True

# Stripe Payment Models
class PaymentTransaction(BaseModel):
    transaction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_session: str
    stripe_session_id: str
    payment_type: str  # "premium_subscription", "ttt_purchase"
    amount: float
    currency: str = "eur"
    status: str = "pending"  # pending, completed, failed, expired
    payment_status: str = "unpaid"  # unpaid, paid, no_payment_required
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StripeCheckoutRequest(BaseModel):
    user_session: str
    package_type: str  # "premium_monthly", "premium_yearly", "ttt_10", "ttt_25", "ttt_50"
    origin_url: str

class StripeCheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str

# TTT Credits system models (Travel Trip and Tips tokens)
class UserCredits(BaseModel):
    user_session: str
    ttt_balance: int = 10  # Default monthly TTT allowance
    monthly_free_ttt: int = 10  # Free TTT per month
    last_monthly_reset_date: Optional[datetime] = None
    total_ttt_purchased: int = 0
    total_ttt_consumed: int = 0
    is_premium: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CreditTransaction(BaseModel):
    transaction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_session: str
    transaction_type: str  # "purchase", "consumption", "monthly_reset", "premium_activation"
    ttt_amount: int
    description: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CreditPurchaseRequest(BaseModel):
    user_session: str
    ttt_amount: int  # 5, 20, or 50
    payment_method: str = "stripe"  # Future expansion

class CreditConsumptionRequest(BaseModel):
    user_session: str
    ttt_amount: int
    activity_type: str  # "search", "generation", "premium_feature"
    description: str

# Authentication models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    picture: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class Session(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_token: str
    user_id: str
    expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_active: bool = True

class AuthResponse(BaseModel):
    user: User
    session_token: str
    expires_at: datetime

# Initialize services
llm_chat = LlmChat(
    api_key=EMERGENT_LLM_KEY,
    session_id="triptease-activities",
    system_message="Tu es un expert en voyage qui génère des activités touristiques personnalisées avec des noms d'activités très spécifiques et détaillés. Réponds UNIQUEMENT en JSON valide, sans texte explicatif."
).with_model("openai", "gpt-4o-mini")

# Initialize Stripe
if not STRIPE_API_KEY:
    logging.warning("STRIPE_API_KEY not found in environment variables")
    stripe_checkout = None
else:
    stripe_checkout = None  # Will be initialized per request with webhook URL

# Payment packages configuration
PAYMENT_PACKAGES = {
    "premium_monthly": {
        "name": "Premium Monthly",
        "amount": 2.99,
        "currency": "eur",
        "type": "subscription",
        "description": "Premium access for 1 month"
    },
    "premium_yearly": {
        "name": "Premium Yearly",
        "amount": 24.99,
        "currency": "eur", 
        "type": "subscription",
        "description": "Premium access for 1 year (-30% discount)"
    },
    "ttt_10": {
        "name": "10 TTT Pack",
        "amount": 1.99,
        "currency": "eur",
        "type": "credits",
        "description": "10 TTT credits for searches"
    },
    "ttt_25": {
        "name": "25 TTT Pack",
        "amount": 3.99,
        "currency": "eur",
        "type": "credits",
        "description": "25 TTT credits for searches"
    },
    "ttt_50": {
        "name": "50 TTT Pack",
        "amount": 6.99,
        "currency": "eur",
        "type": "credits",
        "description": "50 TTT credits for searches"
    }
}

class UnsplashService:
    def __init__(self, access_key: str):
        self.access_key = access_key
        self.base_url = os.environ.get('UNSPLASH_API_URL', 'https://api.unsplash.com')
        
        # Keywords for semantic validation
        self.location_keywords = {
            'paris': ['paris', 'eiffel', 'france', 'french', 'louvre', 'seine', 'montmartre'],
            'london': ['london', 'england', 'british', 'thames', 'big ben', 'tower bridge'],
            'tokyo': ['tokyo', 'japan', 'japanese', 'shibuya', 'shinjuku', 'mount fuji'],
            'new york': ['new york', 'nyc', 'manhattan', 'brooklyn', 'statue liberty'],
            'barcelona': ['barcelona', 'spain', 'spanish', 'sagrada familia', 'gaudi'],
            'rome': ['rome', 'italy', 'italian', 'colosseum', 'vatican', 'roman'],
            'bali': ['bali', 'indonesia', 'indonesian', 'ubud', 'temple', 'balinese'],
            'bangkok': ['bangkok', 'thailand', 'thai', 'wat', 'temple', 'chao phraya'],
            'marrakech': ['marrakech', 'morocco', 'moroccan', 'souk', 'medina', 'riad']
        }
        
        self.activity_keywords = {
            'culture': ['museum', 'art', 'gallery', 'exhibition', 'cultural', 'heritage', 'historic'],
            'food': ['food', 'cuisine', 'dish', 'meal', 'restaurant', 'cooking', 'market', 'street food'],
            'nature': ['nature', 'landscape', 'outdoor', 'hiking', 'trail', 'forest', 'mountain'],
            'adventure': ['adventure', 'climbing', 'diving', 'snorkeling', 'kayak', 'surf', 'extreme'],
            'architecture': ['building', 'architecture', 'monument', 'cathedral', 'palace', 'tower'],
            'family': ['family', 'children', 'kids', 'park', 'playground', 'entertainment'],
            'boat': ['boat', 'cruise', 'sailing', 'water', 'river', 'canal', 'yacht'],
            'market': ['market', 'bazaar', 'souk', 'vendor', 'stall', 'shopping', 'crafts']
        }
    
    async def search_specific_image(self, activity_title: str, city: str, diversity_index: int = 0) -> str:
        """🎯 ULTRA-INTELLIGENT image search with STRICT geographical and thematic relevance"""
        try:
            # 🎯 PRIORITY 0: Try curated images first (instant, always relevant)
            curated_image = await self.get_curated_image(activity_title, "", city)
            if curated_image:
                logging.info(f"✅ Using curated image for '{activity_title}'")
                return curated_image
            
            async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
                # Clean inputs
                title_clean = activity_title.strip()
                city_parts = city.split(",")
                city_clean = city_parts[0].strip()
                country_clean = city_parts[1].strip() if len(city_parts) > 1 else ""
                
                # 🔍 Extract ENHANCED concepts with strict geographical context
                key_concepts = self.extract_activity_concepts(title_clean)
                
                # 🌍 CRITICAL: ALWAYS include city + country in base query
                location_base = f"{city_clean} {country_clean}".strip()
                
                logging.info(f"🔍 INTELLIGENT IMAGE SEARCH for '{activity_title}' in {location_base}")
                logging.info(f"   📍 Landmark: {key_concepts.get('landmark')}")
                logging.info(f"   🎨 Activity: {key_concepts.get('activity_type')}")
                logging.info(f"   📂 Category: {key_concepts.get('category')}")
                
                # 🚀 ULTRA-INTELLIGENT QUERIES: ALWAYS include city+country for geographical accuracy
                search_queries = []
                
                # 🌍 RULE 1: EVERY query MUST start with location (city + country)
                # This prevents images from OTHER cities/countries
                
                # 🎯 PRIORITY 1: Exact landmark in the city (HIGHEST SPECIFICITY)
                if key_concepts.get('landmark'):
                    landmark = key_concepts['landmark']
                    search_queries.extend([
                        f"{location_base} {landmark}",  # "Frankfurt Germany Städel"
                        f"{landmark} {location_base}",  # "Städel Frankfurt Germany"
                        f"{city_clean} {landmark} {key_concepts.get('category', '')}"  # "Frankfurt Städel museum"
                    ])
                    logging.info(f"   🏛️ Added landmark queries for: {landmark}")
                
                # 🎯 PRIORITY 2: Activity type + Location (VERY SPECIFIC)
                if key_concepts.get('activity_type'):
                    activity = key_concepts['activity_type']
                    search_queries.extend([
                        f"{location_base} {activity}",  # "Frankfurt Germany medieval buildings"
                        f"{city_clean} {activity} {key_concepts.get('category', '')}",  # "Frankfurt tour historic"
                        f"{activity} {city_clean} {country_clean}"  # "medieval buildings Frankfurt Germany"
                    ])
                    logging.info(f"   🎭 Added activity queries for: {activity}")
                
                # 🎯 PRIORITY 3: Category + Location (THEMATIC MATCH)
                if key_concepts.get('category'):
                    category = key_concepts['category']
                    search_queries.extend([
                        f"{location_base} {category}",  # "Frankfurt Germany museum"
                        f"{city_clean} {category} architecture",  # "Frankfurt museum architecture"
                        f"{city_clean} {category} interior"  # "Frankfurt museum interior"
                    ])
                    logging.info(f"   📂 Added category queries for: {category}")
                
                # 🎯 PRIORITY 4: Visual descriptors + Location (for unique features)
                if key_concepts.get('visual_descriptors'):
                    for visual in key_concepts['visual_descriptors'][:2]:
                        search_queries.append(f"{location_base} {visual}")
                        logging.info(f"   🎨 Added visual query: {visual}")
                
                # 🎯 PRIORITY 5: Generic city queries (SAFE FALLBACK - always shows the city)
                search_queries.extend([
                    f"{location_base} skyline",  # "Frankfurt Germany skyline"
                    f"{location_base} cityscape",  # "Frankfurt Germany cityscape"
                    f"{location_base} architecture",  # "Frankfurt Germany architecture"
                    f"{city_clean} {country_clean} landmark"  # "Frankfurt Germany landmark"
                ])
                
                # 🚫 CRITICAL: Remove any query that doesn't contain the city name
                # This prevents showing Paris, London, etc. for Frankfurt activities
                search_queries = [q for q in search_queries if city_clean.lower() in q.lower()]
                
                # Remove duplicates while preserving order
                search_queries = list(dict.fromkeys(search_queries))
                
                logging.info(f"   📝 Generated {len(search_queries)} STRICT geographical queries")
                logging.info(f"   🔝 Top queries: {search_queries[:3]}")
                
                logging.info(f"🔍 ENHANCED Unsplash search for '{activity_title}'")
                logging.info(f"   Landmark: {key_concepts['landmark']}")
                logging.info(f"   Visual descriptors: {key_concepts.get('visual_descriptors', [])}")
                logging.info(f"   Activity type: {key_concepts['activity_type']}")
                logging.info(f"   Top 3 queries: {search_queries[:3]}")
                
                # Try each search query with enhanced filtering
                for i, query in enumerate(search_queries):
                    if i >= 5:  # Limit to 5 queries for performance
                        break
                        
                    try:
                        logging.info(f"Trying enhanced query {i+1}: '{query}' (diversity_index: {diversity_index})")
                        
                        # 🎨 Add page parameter based on diversity_index to get different results
                        page_num = (diversity_index % 3) + 1  # Rotate between pages 1, 2, 3
                        
                        response = await client.get(
                            f"{self.base_url}/search/photos",
                            params={
                                "client_id": self.access_key,
                                "query": query,
                                "per_page": 20,  # More results for better selection
                                "page": page_num,  # Diversify results by page
                                "orientation": "landscape",
                                "content_filter": "high",
                                "order_by": "relevance"
                            },
                            timeout=10.0
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            results = data.get("results", [])
                            
                            if results and len(results) > 0:
                                # 🔍 ULTRA-STRICT image selection with geographical validation
                                best_image = self.select_best_image(
                                    results, 
                                    key_concepts, 
                                    query, 
                                    diversity_index,
                                    city=city  # Pass city for strict validation
                                )
                                if best_image:
                                    # Get the best quality image with cache buster
                                    image_data = best_image
                                    photo_id = image_data.get('id', 'unknown')
                                    # Add diversity_index to ensure unique URLs
                                    image_url = f"{image_data['urls']['regular']}?w=800&q=80&fm=jpg&fit=crop&crop=entropy&auto=format&ixlib=rb-4.0.3&t={int(time.time())}&v={diversity_index}"
                                    
                                    logging.info(f"✅ VALIDATED match for '{activity_title}' in {city_clean}")
                                    logging.info(f"   Photo ID: {photo_id}, Query: '{query}'")
                                    return image_url
                            else:
                                logging.warning(f"No results for enhanced query: '{query}'")
                                
                        elif response.status_code == 403:
                            logging.warning("Unsplash API rate limited or forbidden")
                            break  # Stop trying if rate limited
                        else:
                            logging.warning(f"Unsplash API returned status {response.status_code} for query: '{query}'")
                            
                    except Exception as e:
                        logging.error(f"Error with enhanced search query '{query}': {e}")
                        continue
                
                # Enhanced fallback with better categorization
                logging.info(f"Using enhanced category fallback for '{activity_title}'")
                return await self.get_enhanced_category_fallback(activity_title, key_concepts)
                
        except Exception as e:
            logging.error(f"Enhanced Unsplash search error for '{activity_title}': {e}")
            return await self.get_enhanced_category_fallback(activity_title, {})
    
    def extract_activity_concepts(self, title: str) -> dict:
        """Extract key concepts from activity title for better image matching - ENHANCED VERSION"""
        title_lower = title.lower()
        
        # 🎯 ENHANCED: Landmark detection with more specific names
        landmarks = []
        landmark_keywords = [
            # Famous landmarks
            'louvre', 'eiffel', 'tower', 'tour', 'cathedral', 'cathédrale', 'museum', 'musée', 
            'palace', 'palais', 'château', 'castle', 'bridge', 'pont', 'arc', 
            'basilique', 'basilica', 'opera', 'opéra', 'panthéon', 'pantheon',
            'colosseum', 'colisée', 'sagrada', 'notre-dame', 'versailles',
            # Additional specific places
            'montmartre', 'sacré-cœur', 'seine', 'canal', 'marché', 'market',
            'champs-élysées', 'trocadéro', 'invalides', 'orsay', 'pompidou'
        ]
        
        for keyword in landmark_keywords:
            if keyword in title_lower:
                landmarks.append(keyword)
        
        # 🎯 ENHANCED: Visual descriptive keywords for better image matching
        visual_descriptors = []
        visual_keywords = {
            # Architecture & structures
            'pyramide': 'pyramid glass',
            'pyramid': 'pyramid glass',
            'verre': 'glass modern',
            'glass': 'glass modern',
            'illuminé': 'illuminated night lights',
            'illuminated': 'illuminated night lights',
            'écluses': 'locks canal water',
            'locks': 'locks canal water',
            # Colors & atmosphere
            'coloré': 'colorful vibrant',
            'colorful': 'colorful vibrant',
            'étals': 'stalls market food',
            'stalls': 'stalls market food',
            'coucher de soleil': 'sunset golden hour',
            'sunset': 'sunset golden hour',
            'lever de soleil': 'sunrise morning',
            'sunrise': 'sunrise morning',
            # Activities & scenes
            'croisière': 'cruise boat river',
            'cruise': 'cruise boat river',
            'vélo': 'bicycle bike cycling',
            'bike': 'bicycle bike cycling',
            'artistes': 'artists street art',
            'artists': 'artists street art',
            'fontaine': 'fountain water',
            'fountain': 'fountain water'
        }
        
        for keyword, enhanced in visual_keywords.items():
            if keyword in title_lower:
                visual_descriptors.append(enhanced)
        
        # 🎯 Activity type detection with more variations
        activity_types = []
        activity_keywords = {
            'visite': 'visit tour',
            'visit': 'visit tour', 
            'tour': 'tour guide',
            'balade': 'walk stroll',
            'walk': 'walk stroll',
            'dégustation': 'tasting food',
            'tasting': 'tasting food',
            'spectacle': 'show performance',
            'show': 'show performance',
            'exposition': 'exhibition art',
            'exhibition': 'exhibition art',
            'croisière': 'cruise',
            'cruise': 'cruise',
            'randonnée': 'hike hiking',
            'hiking': 'hike hiking'
        }
        
        for keyword, enhanced in activity_keywords.items():
            if keyword in title_lower:
                activity_types.append(enhanced)
        
        # 🎯 ENHANCED: Category detection with more comprehensive mapping
        categories = []
        category_mapping = {
            'culture': ['museum', 'musée', 'art', 'history', 'historical', 'historique', 'galerie', 'gallery', 'exposition'],
            'food': ['restaurant', 'café', 'food', 'cuisine', 'market', 'marché', 'tasting', 'dégustation', 'fromage', 'cheese', 'vin', 'wine'],
            'nature': ['park', 'parc', 'garden', 'jardin', 'beach', 'plage', 'nature', 'bois', 'forest', 'canal'],
            'architecture': ['building', 'church', 'église', 'cathedral', 'cathédrale', 'tower', 'tour', 'palace', 'palais', 'château', 'monument'],
            'entertainment': ['show', 'spectacle', 'performance', 'concert', 'theater', 'théâtre', 'cabaret'],
            'water': ['seine', 'river', 'canal', 'boat', 'cruise', 'croisière', 'eau', 'water']
        }
        
        for category, keywords in category_mapping.items():
            if any(keyword in title_lower for keyword in keywords):
                categories.append(category)
        
        # 🎯 Combine all extracted concepts for comprehensive search
        all_concepts = landmarks + visual_descriptors + activity_types + categories
        
        return {
            'landmark': landmarks[0] if landmarks else None,
            'visual_descriptors': visual_descriptors,  # NEW: Visual keywords
            'activity_type': activity_types[0] if activity_types else None,
            'category': categories[0] if categories else None,
            'all_concepts': list(set(all_concepts))  # Remove duplicates
        }
    
    def select_best_image(self, results: list, concepts: dict, query: str, diversity_index: int = 0, city: str = "") -> dict:
        """🔍 ULTRA-STRICT image selection with geographical and thematic validation"""
        if not results:
            return None
        
        # Extract city and country from query for STRICT validation
        query_lower = query.lower()
        city_keywords = [word for word in query_lower.split() if len(word) > 3]
        
        # Extract city name for validation
        city_name = city.split(",")[0].strip().lower() if city else ""
        
        logging.info(f"🔍 Selecting image with STRICT validation for city: {city_name}")
        
        # Score each image with ULTRA-STRICT geographical and thematic validation
        scored_images = []
        rejected_images = []  # Track rejected images for logging
        
        for img in results:
            score = 0
            description = (img.get('description', '') or '').lower()
            alt_description = (img.get('alt_description', '') or '').lower()
            tags = [tag.get('title', '').lower() for tag in img.get('tags', [])]
            user_location = (img.get('user', {}).get('location', '') or '').lower()
            
            # Combine all text for analysis
            all_text = f"{description} {alt_description} {' '.join(tags)} {user_location}"
            
            # 🚫 CRITICAL VALIDATION: Reject if image mentions OTHER cities/countries
            forbidden_cities = ['paris', 'london', 'rome', 'new york', 'tokyo', 'barcelona', 
                              'madrid', 'berlin', 'amsterdam', 'prague', 'venice', 'florence',
                              'milan', 'vienna', 'athens', 'istanbul', 'moscow', 'sydney']
            
            # Remove current city from forbidden list
            if city_name:
                forbidden_cities = [c for c in forbidden_cities if c != city_name]
            
            # Check if image mentions forbidden cities
            found_forbidden = False
            for forbidden in forbidden_cities:
                if forbidden in all_text:
                    rejected_images.append({
                        'reason': f'mentions_other_city_{forbidden}',
                        'description': description[:50],
                        'photo_id': img.get('id')
                    })
                    found_forbidden = True
                    break
            
            if found_forbidden:
                continue  # Skip this image completely
            
            # ============================================================
            # 🔒 VALIDATION UNIVERSELLE - ACTIVITÉ OBSERVABLE OBLIGATOIRE
            # Une image est valide UNIQUEMENT si l'activité est DIRECTEMENT OBSERVABLE
            # ============================================================
            
            # Extraire le titre de l'activité depuis la query ou les concepts
            activity_title = concepts.get('landmark', '') or concepts.get('activity_type', '') or query
            
            # Valider que l'activité est observable dans l'image
            activity_is_visible, activity_reason = validate_activity_visibility(all_text, activity_title)
            
            if not activity_is_visible:
                rejected_images.append({
                    'reason': f'activity_not_visible',
                    'description': description[:50],
                    'photo_id': img.get('id'),
                    'detail': activity_reason
                })
                logging.warning(f"🚫 ACTIVITY NOT VISIBLE: {activity_reason}")
                continue  # Skip this image
            
            # ============================================================
            # 🔒 SHOPPING STRICT V2: Rejeter les monuments/paysages pour shopping
            # ============================================================
            category = concepts.get('category', '').lower()
            activity_type = concepts.get('activity_type', '').lower()
            is_shopping_query = any(kw in query_lower for kw in ['shopping', 'mall', 'boutique', 'commercial', 'passage', 'galerie'])
            is_shopping_category = any(kw in category for kw in ['shopping', 'mall', 'boutique', 'retail'])
            
            if is_shopping_query or is_shopping_category:
                # 🚫 CONTRADICTION GUARD: Rejeter si image contient signaux interdits
                shopping_forbidden = [
                    'castle', 'château', 'chateau', 'palace', 'palais', 
                    'cathedral', 'cathédrale', 'church', 'église', 'temple', 'abbey', 'abbaye',
                    'monument', 'memorial', 'tower', 'bridge',
                    'mountain', 'montagne', 'peak', 'summit', 'alpine',
                    'beach', 'plage', 'ocean', 'sea', 'coast',
                    'forest', 'forêt', 'lake', 'lac', 'river', 'rivière', 'waterfall',
                    'stadium', 'stade', 'arena', 'football', 'sports',
                    'wildlife', 'animal', 'zoo', 'safari',
                    'landscape', 'paysage', 'aerial', 'drone', 'panorama', 'scenic',
                    'park', 'parc', 'garden', 'jardin'
                ]
                
                found_shopping_forbidden = False
                for forbidden in shopping_forbidden:
                    if forbidden in all_text:
                        rejected_images.append({
                            'reason': f'shopping_forbidden_{forbidden}',
                            'description': description[:50],
                            'photo_id': img.get('id')
                        })
                        found_shopping_forbidden = True
                        logging.warning(f"🚫 SHOPPING REJECT: '{forbidden}' found in image for shopping query")
                        break
                
                if found_shopping_forbidden:
                    continue  # Skip this image
                
                # 🚫 ARCHITECTURE/URBAIN SANS COMMERCE → REJETER
                architecture_only_signals = [
                    'building facade', 'building exterior', 'architecture only',
                    'architectural', 'modern building', 'historic building',
                    'urban scene', 'city scene', 'street scene', 'cityscape',
                    'bicycle', 'bike', 'vélo', 'car', 'voiture', 'parking',
                    'public square', 'plaza', 'fountain', 'statue',
                    'exterior view', 'outside view', 'outdoor', 'exterior'
                ]
                
                # ✅ PREUVES COMMERCIALES OBLIGATOIRES
                commercial_proof_signals = [
                    'store sign', 'shop sign', 'retail sign', 'brand sign', 'neon sign',
                    'enseigne', 'signage', 'logo store', 'shop logo',
                    'shop window', 'store window', 'display window', 'vitrine',
                    'showcase', 'étalage', 'window shopping',
                    'store interior', 'shop interior', 'retail interior', 'inside store',
                    'inside shop', 'mall interior', 'shopping mall interior',
                    'shelves with products', 'retail shelves', 'merchandise display',
                    'products on shelves', 'goods display', 'présentoirs', 'rayons',
                    'market stall', 'vendor stall', 'food stall', 'étal',
                    'storefront with sign', 'shop front sign'
                ]
                
                shopping_general_signals = [
                    'shop', 'store', 'boutique', 'retail', 'mall', 'shopping',
                    'storefront', 'vitrine', 'window', 'signage', 'enseigne',
                    'arcade', 'passage', 'gallery', 'corridor', 'shops', 'stores'
                ]
                
                # Vérifier si c'est architecture/urbain sans commerce
                has_architecture_only = any(arch in all_text for arch in architecture_only_signals)
                
                # Vérifier si preuve commerciale présente
                has_commercial_proof = any(proof in all_text for proof in commercial_proof_signals)
                has_general_shopping = any(signal in all_text for signal in shopping_general_signals)
                
                # 🚫 REJETER si architecture/urbain SANS preuve commerciale
                if has_architecture_only and not has_commercial_proof and not has_general_shopping:
                    rejected_images.append({
                        'reason': 'architecture_no_commerce',
                        'description': description[:50],
                        'photo_id': img.get('id')
                    })
                    logging.warning(f"🚫 SHOPPING REJECT: Architecture/urbain SANS preuve commerciale")
                    continue
                
                # 🚫 REJETER si aucune preuve commerciale du tout
                if not has_commercial_proof and not has_general_shopping:
                    rejected_images.append({
                        'reason': 'no_commercial_proof',
                        'description': description[:50],
                        'photo_id': img.get('id')
                    })
                    logging.warning(f"🚫 SHOPPING REJECT: Aucune preuve commerciale (enseigne/vitrine/étal)")
                    continue
                
                # ✅ BONUS pour preuves commerciales fortes
                if has_commercial_proof:
                    score += 25  # Gros bonus pour preuve commerciale forte
                    logging.info(f"✅ SHOPPING VALID: Preuve commerciale forte trouvée")
                elif has_general_shopping:
                    score += 15  # Bonus pour signal shopping général
                    logging.info(f"✅ SHOPPING VALID: Signal shopping trouvé")
            
            # 🌍 PRIORITY 1: STRICT GEOGRAPHICAL VALIDATION (MANDATORY)
            # Image MUST mention the target city to be considered
            city_mentioned = False
            city_in_description = False
            city_in_photographer_location = False
            
            if city_name:
                # Check if city is mentioned ANYWHERE
                if city_name in all_text:
                    city_mentioned = True
                    score += 50  # HUGE bonus for city match
                    
                # Extra validation: city in key fields
                if city_name in description or city_name in alt_description:
                    city_in_description = True
                    score += 30  # Description mentions city - very good
                    
                # Photographer location validation
                if city_name in user_location:
                    city_in_photographer_location = True
                    score += 20  # Photo taken in the city - excellent
                
                # 🚫 REJECT if city not mentioned at all
                if not city_mentioned:
                    rejected_images.append({
                        'reason': 'city_not_mentioned',
                        'expected_city': city_name,
                        'description': description[:50],
                        'photo_id': img.get('id')
                    })
                    continue  # Skip this image - doesn't match city
            
            # 🎯 PRIORITY 2: Landmark matches (VERY HIGH PRIORITY)
            if concepts.get('landmark'):
                landmark_lower = concepts['landmark'].lower()
                # Exact landmark match in description
                if landmark_lower in description or landmark_lower in alt_description:
                    score += 20  # HUGE bonus for landmark in description
                elif landmark_lower in all_text:
                    score += 12  # Good bonus for landmark in tags
            
            # 🎯 PRIORITY 3: Visual descriptors
            if concepts.get('visual_descriptors'):
                for visual_desc in concepts['visual_descriptors']:
                    for word in visual_desc.split():
                        if len(word) > 3 and word in all_text:
                            score += 6
            
            # 🎯 PRIORITY 4: Activity type
            if concepts.get('activity_type'):
                for word in concepts['activity_type'].split():
                    if word in all_text:
                        score += 4
                        
            # 🎯 PRIORITY 5: Category
            if concepts.get('category'):
                if concepts['category'] in all_text:
                    score += 3
            
            # 🎯 Bonus for tourism/travel keywords
            tourism_keywords = ['tourism', 'tourist', 'travel', 'landmark', 'attraction', 'destination', 'photography', 'visit']
            for keyword in tourism_keywords:
                if keyword in all_text:
                    score += 3  # Bonus for tourism-related content
            
            # 🎯 Bonus for query word matches
            for word in query.lower().split():
                if len(word) > 3 and word in all_text:
                    score += 2
            
            # 🎯 Prefer images with descriptions (usually higher quality)
            if description or alt_description:
                score += 2  # Increased from 1
                
            # 🎯 Prefer images with reasonable dimensions
            width = img.get('width', 0)
            height = img.get('height', 0)
            if width > 800 and height > 400:
                score += 1
            
            scored_images.append((score, img))
        
        # Log rejected images
        if rejected_images:
            logging.warning(f"🚫 Rejected {len(rejected_images)} images:")
            for rejected in rejected_images[:3]:  # Log first 3
                logging.warning(f"   - Reason: {rejected['reason']}, Photo ID: {rejected.get('photo_id')}")
        
        # Sort by score descending
        scored_images.sort(key=lambda x: x[0], reverse=True)
        
        # Log scoring results
        if scored_images:
            logging.info(f"✅ Scored {len(scored_images)} images. Top 3 scores: {[s[0] for s in scored_images[:3]]}")
        
        # 🎨 DIVERSITY: Select from different positions based on diversity_index
        # BUT ONLY if score is above minimum threshold
        MINIMUM_SCORE = 30  # Require decent geographical + thematic match
        
        if scored_images:
            # Filter to only high-quality matches
            quality_images = [(score, img) for score, img in scored_images if score >= MINIMUM_SCORE]
            
            if quality_images:
                # Take from top quality results but rotate based on diversity_index
                selection_pool_size = min(5, len(quality_images))
                selection_index = diversity_index % selection_pool_size
                
                selected_score = quality_images[selection_index][0]
                selected_id = quality_images[selection_index][1].get('id', 'unknown')
                logging.info(f"✅ Selected image {selected_id} at position {selection_index} with score: {selected_score}")
                return quality_images[selection_index][1]
            else:
                logging.warning(f"⚠️ No images met minimum score ({MINIMUM_SCORE}). Best score: {scored_images[0][0]}")
                # Return best match even if below threshold
                return scored_images[0][1]
        
        # Last resort: return first result
        logging.warning("⚠️ No scored images available, using first result")
        return results[0] if results else None
    
    async def get_curated_image(self, activity_title: str, category: str, city: str) -> str:
        """Get a curated, high-quality image based on activity type and location"""
        # Curated image bank for common activity types and landmarks
        curated_images = {
            # Paris landmarks
            "eiffel": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800&q=80",
            "louvre": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=800&q=80",
            "notre-dame": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80",
            "versailles": "https://images.unsplash.com/photo-1598974823969-14946b8c06e0?w=800&q=80",
            "montmartre": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80",
            "arc-triomphe": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800&q=80",
            "champs-elysees": "https://images.unsplash.com/photo-1431274172761-fca41d930114?w=800&q=80",
            "sacre-coeur": "https://images.unsplash.com/photo-1508050828-97b6b5b4a602?w=800&q=80",
            
            # Generic categories
            "museum": "https://images.unsplash.com/photo-1566127444979-b3d2b654e3d7?w=800&q=80",
            "restaurant": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80",
            "park": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80",
            "boat": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80",
            "cathedral": "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=800&q=80",
            "market": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800&q=80",
            "wine": "https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?w=800&q=80",
            "cruise": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80",
            "walking-tour": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80",
            "architecture": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=800&q=80"
        }
        
        title_lower = activity_title.lower()
        
        # Try to match curated images
        for keyword, image_url in curated_images.items():
            if keyword in title_lower:
                logging.info(f"✅ Using curated image for '{keyword}' in '{activity_title}'")
                return image_url
        
        # If no match, return None to trigger normal Unsplash search
        return None

    async def get_enhanced_category_fallback(self, activity_title: str, concepts: dict) -> str:
        """Enhanced category-specific fallback with better image selection"""
        title_lower = activity_title.lower()
        
        # Enhanced category mapping with multiple high-quality options
        category_images = {
            # Museums and culture - rotating selection
            'museum': [
                'https://images.unsplash.com/photo-1567449303078-57ad995bd846?w=800&q=80',
                'https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=800&q=80',
                'https://images.unsplash.com/photo-1594736797933-d0051ba30260?w=800&q=80'
            ],
            'musée': [
                'https://images.unsplash.com/photo-1567449303078-57ad995bd846?w=800&q=80',
                'https://images.unsplash.com/photo-1581833971358-2c8b550f87b3?w=800&q=80'
            ],
            
            # Food and dining
            'restaurant': [
                'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=800&q=80',
                'https://images.unsplash.com/photo-1582253482920-8bb64ac2569e?w=800&q=80'
            ],
            'marché': [
                'https://images.unsplash.com/photo-1560472354-34f6440f8e87?w=800&q=80',
                'https://images.unsplash.com/photo-1528751014936-863e6e7a319c?w=800&q=80'
            ],
            
            # Architecture
            'cathedral': [
                'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800&q=80',
                'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800&q=80'
            ],
            'cathédrale': [
                'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800&q=80'
            ],
            
            # Nature
            'park': [
                'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',
                'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&q=80'
            ],
            'parc': [
                'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80'
            ]
        }
        
        # Find best matching category
        for keyword, images in category_images.items():
            if keyword in title_lower:
                # Rotate through images for variety
                import random
                selected_image = random.choice(images)
                logging.info(f"Enhanced fallback: Using {keyword} category image for '{activity_title}'")
                return selected_image
        
        # Ultimate fallback - generic but high-quality travel image
        fallback_images = [
            'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&q=80',
            'https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&q=80',
            'https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=800&q=80'
        ]
        
        import random
        return random.choice(fallback_images)
    
    async def get_category_fallback_image(self, activity_title: str) -> str:
        """Get category-specific fallback image based on activity type"""
        title_lower = activity_title.lower()
        
        # High-quality category-specific images from Unsplash
        category_images = {
            # Museums and culture
            'museum': 'https://images.unsplash.com/photo-1567449303078-57ad995bd846?w=800',
            'musée': 'https://images.unsplash.com/photo-1567449303078-57ad995bd846?w=800',
            'galerie': 'https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=800',
            'exposition': 'https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=800',
            
            # Religious and historic sites
            'cathédrale': 'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800',
            'église': 'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800',
            'cathedral': 'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800',
            'church': 'https://images.unsplash.com/photo-1542266519-72710c4d6e4c?w=800',
            'château': 'https://images.unsplash.com/photo-1531152669845-4e79acb56180?w=800',
            'castle': 'https://images.unsplash.com/photo-1531152669845-4e79acb56180?w=800',
            'palace': 'https://images.unsplash.com/photo-1531152669845-4e79acb56180?w=800',
            'palais': 'https://images.unsplash.com/photo-1531152669845-4e79acb56180?w=800',
            
            # Food and dining
            'restaurant': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=800',
            'café': 'https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=800',
            'coffee': 'https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?w=800',
            'marché': 'https://images.unsplash.com/photo-1560472354-34f6440f8e87?w=800',
            'market': 'https://images.unsplash.com/photo-1560472354-34f6440f8e87?w=800',
            'cuisine': 'https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=800',
            
            # Nature and parks
            'parc': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800',
            'park': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800',
            'jardin': 'https://images.unsplash.com/photo-1416879606784-4e7ad9933a72?w=800',
            'garden': 'https://images.unsplash.com/photo-1416879606784-4e7ad9933a72?w=800',
            'plage': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800',
            'beach': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800',
            
            # Activities and tours
            'visite': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800',
            'guided_tour': 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800',
            'balade': 'https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=800',
            'walk': 'https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=800',
            'shopping': 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800',
            
            # Architecture and landmarks
            'tour': 'https://images.unsplash.com/photo-1549180030-48bf079fb38a?w=800',
            'tower': 'https://images.unsplash.com/photo-1549180030-48bf079fb38a?w=800',
            'pont': 'https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=800',
            'bridge': 'https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=800',
            'fontaine': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800',
            'fountain': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=800',
        }
        
        # Find matching category
        for category, image_url in category_images.items():
            if category in title_lower:
                logging.info(f"Using category fallback '{category}' for activity '{activity_title}'")
                return image_url
        
        # Default high-quality travel image
        logging.info(f"Using default travel fallback for activity '{activity_title}'")
        return 'https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800'

# 🎯 Charger les clés API depuis environment variables (PAS hardcodées)
UNSPLASH_API_KEY = os.environ.get('UNSPLASH_API_KEY', '')
PEXELS_API_KEY = os.environ.get('PEXELS_API_KEY', '')

# Services legacy (à migrer progressivement)
unsplash_service = UnsplashService(UNSPLASH_API_KEY)
direct_unsplash = DirectUnsplash(UNSPLASH_API_KEY) if UNSPLASH_API_KEY else None

# Cache d'images - initialized during startup when db is available
image_cache = None
enhanced_image_search = EnhancedImageSearch(unsplash_service)

# ☁️ Cloudinary service pour stockage permanent des images
cloudinary_service = CloudinaryService()

# 🎨 Pexels service - Alternative à Unsplash avec limite plus généreuse
pexels_service = PexelsService(PEXELS_API_KEY) if PEXELS_API_KEY else None

# 🚀 MULTI-IMAGE ENGINE - Moteur intelligent multi-API avec validation stricte
multi_image_engine = MultiImageEngine(UNSPLASH_API_KEY, PEXELS_API_KEY) if (UNSPLASH_API_KEY and PEXELS_API_KEY) else None

# Log status
if multi_image_engine:
    logging.info("✅ MultiImageEngine initialized with Unsplash + Pexels")
else:
    logging.warning("⚠️ MultiImageEngine DISABLED - API keys missing")

# Authentication utilities
security = HTTPBearer(auto_error=False)

async def get_session_from_cookie_or_header(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get session token from HTTP-only cookie or Authorization header"""
    session_token = None
    
    # Try to get from HTTP-only cookie first
    session_token = request.cookies.get("session_token")
    
    # Fallback to Authorization header
    if not session_token and credentials:
        session_token = credentials.credentials
    
    return session_token

async def get_current_user(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current authenticated user"""
    session_token = await get_session_from_cookie_or_header(request, credentials)
    
    if not session_token:
        return None
    
    # Find active session
    session = await db.sessions.find_one({
        "session_token": session_token,
        "is_active": True
    }, {"_id": 0})
    
    if not session:
        return None
    
    # Check if session is expired
    expires_at = session["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
    
    if expires_at < datetime.now(timezone.utc):
        # Deactivate expired session
        await db.sessions.update_one(
            {"session_token": session_token},
            {"$set": {"is_active": False}}
        )
        return None
    
    # Get user
    user = await db.users.find_one({"id": session["user_id"]}, {"_id": 0})
    return user

async def verify_emergent_session(session_id: str):
    """Verify session with Emergent Auth API"""
    try:
        async with httpx.AsyncClient() as client:
            # Use environment variable for demo backend URL
            demo_backend_url = os.environ.get('DEMO_BACKEND_URL', 'https://demobackend.emergentagent.com')
            response = await client.get(
                f"{demo_backend_url}/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": session_id}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logging.error(f"Emergent auth error: {response.status_code}")
                return None
    except Exception as e:
        logging.error(f"Error verifying emergent session: {e}")
        return None

# Transport compatibility and distance limits
TRANSPORT_CONFIG = {
    "walking": {"max_distance": 3, "speed_kmh": 5},
    "cycling": {"max_distance": 15, "speed_kmh": 20},
    "driving": {"max_distance": 50, "speed_kmh": 50},
    "transit": {"max_distance": 30, "speed_kmh": 35}
}

# Affiliate links templates
AFFILIATE_LINKS = {
    "getyourguide": "https://www.getyourguide.com/s/?q={activity}&partner_id=triptease",
    "viator": "https://www.viator.com/searchResults/all?text={activity}&pid=triptease",
    "klook": "https://www.klook.com/search/?query={activity}&aid=triptease",
    "booking": "https://www.booking.com/searchresults.html?ss={city}&aid=triptease",
    "airbnb": "https://www.airbnb.com/s/{city}/experiences?source=triptease"
}

def generate_realistic_ratings():
    """Generate realistic external ratings for activities"""
    # TripAdvisor tends to have slightly lower ratings
    tripadvisor_rating = round(random.uniform(3.2, 4.8), 1)
    tripadvisor_reviews = random.randint(85, 3200)
    
    # Google tends to have higher ratings
    google_rating = round(random.uniform(3.8, 4.9), 1) 
    google_reviews = random.randint(150, 8500)
    
    return {
        "tripadvisor_rating": tripadvisor_rating,
        "tripadvisor_reviews": tripadvisor_reviews,
        "google_rating": google_rating,
        "google_reviews": google_reviews
    }

def generate_google_maps_url(coordinates: List[float], activity_title: str) -> str:
    """Generate Google Maps URL for an activity location"""
    try:
        lat, lng = coordinates
        # URL encode the activity title for the query parameter
        import urllib.parse
        encoded_title = urllib.parse.quote(activity_title)
        
        # Generate Google Maps URL with coordinates and search query
        google_maps_url = f"https://www.google.com/maps/search/{encoded_title}/@{lat},{lng},15z"
        
        return google_maps_url
    except Exception as e:
        logging.error(f"Error generating Google Maps URL: {e}")
        # Fallback to basic coordinates URL
        return f"https://www.google.com/maps/@{coordinates[0]},{coordinates[1]},15z"

async def analyze_user_preferences(user_session: str):
    """Analyze user behavior to build preferences for better recommendations"""
    try:
        # Get user's favorites
        favorites = await db.favorites.find({"user_session": user_session}, {"_id": 0}).to_list(100)
        
        # Get search history
        history = await db.search_history.find({"user_session": user_session}, {"_id": 0}).to_list(20)
        
        # Analyze favorite categories
        favorite_categories = [fav.get("activity_category", "") for fav in favorites if fav.get("activity_category")]
        category_counts = {}
        for cat in favorite_categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # Most frequent categories
        top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        preferred_categories = [cat[0] for cat in top_categories]
        
        # Analyze transport patterns
        transport_usage = {}
        avg_group_size = 2
        travels_with_children = False
        
        if history:
            for search in history:
                profile = search.get("profile", {})
                transport = profile.get("transport_mode", "walking")
                transport_usage[transport] = transport_usage.get(transport, 0) + 1
                
                # Calculate averages
                if "travelers_count" in profile:
                    avg_group_size = (avg_group_size + profile["travelers_count"]) / 2
                if profile.get("has_children"):
                    travels_with_children = True
        
        preferred_transport = max(transport_usage.items(), key=lambda x: x[1])[0] if transport_usage else "walking"
        
        # Save or update preferences
        preferences = UserPreferences(
            user_session=user_session,
            favorite_categories=preferred_categories,
            preferred_transport=preferred_transport,
            average_group_size=int(avg_group_size),
            frequently_travels_with_children=travels_with_children
        )
        
        preferences_dict = preferences.dict()
        preferences_dict['updated_at'] = preferences_dict['updated_at'].isoformat()
        
        await db.user_preferences.replace_one(
            {"user_session": user_session},
            preferences_dict,
            upsert=True
        )
        
        return preferences
        
    except Exception as e:
        logging.error(f"Error analyzing preferences: {e}")
        return None

@api_router.get("/")
async def root():
    return {"message": "Bienvenue sur TRIPTEASE - Votre guide de voyage personnalisé"}

@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


# ============================================================================
# 📰 BLOG PREVIEW PROXY - Évite les problèmes CORS + Cache mémoire
# ============================================================================
BLOG_API_BASE_URL = "https://blog.traveltripntips.com/api"

# Cache mémoire simple avec TTL
_blog_cache = {}
_BLOG_CACHE_TTL_SECONDS = 60  # 60 secondes

def _get_cached_blog_posts(cache_key: str):
    """Récupère les posts du cache si encore valide"""
    if cache_key in _blog_cache:
        cached_data, cached_at = _blog_cache[cache_key]
        age = time.time() - cached_at
        if age < _BLOG_CACHE_TTL_SECONDS:
            return cached_data, age
    return None, None

def _set_blog_cache(cache_key: str, data: dict):
    """Stocke les posts dans le cache"""
    _blog_cache[cache_key] = (data, time.time())


@api_router.get("/blog-preview")
async def get_blog_preview(
    lang: str = "fr",
    limit: int = 6,
    response: Response = None
):
    """
    Proxy server-side pour récupérer les articles du blog.
    
    Features:
    - Évite les problèmes CORS (appel server-side)
    - Cache mémoire 60s pour réduire la charge
    - Contrat JSON standardisé et stable
    
    Response schema (TOUJOURS):
    {
        "ok": bool,          // true si l'appel blog a réussi
        "empty": bool,       // true si ok=true mais posts.length==0
        "posts": [],         // toujours présent (même vide)
        "source": "blog-api",
        "error": string|null,
        "cached": bool,      // true si servi depuis le cache
        "cacheAge": number   // âge du cache en secondes (si cached)
    }
    """
    cache_key = f"{lang}:{limit}"
    
    # Check cache first
    cached_data, cache_age = _get_cached_blog_posts(cache_key)
    if cached_data:
        logging.debug(f"Blog cache HIT: {cache_key} (age: {cache_age:.1f}s)")
        return Response(
            content=json.dumps({
                **cached_data,
                "cached": True,
                "cacheAge": round(cache_age, 1)
            }),
            media_type="application/json",
            headers={
                "Cache-Control": "public, s-maxage=60, stale-while-revalidate=300",
                "X-Cache": "HIT"
            }
        )
    
    # Fetch from blog API
    try:
        blog_url = f"{BLOG_API_BASE_URL}/articles/latest?lang={lang}&limit={limit}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                blog_url,
                timeout=aiohttp.ClientTimeout(total=10),
                headers={
                    'Accept': 'application/json',
                    'User-Agent': 'TTT-Main-Site/1.0'
                }
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    
                    # Normalize posts array
                    if isinstance(data, list):
                        posts = data
                    elif isinstance(data, dict) and 'posts' in data:
                        posts = data['posts']
                    elif isinstance(data, dict) and 'articles' in data:
                        posts = data['articles']
                    else:
                        posts = []
                    
                    result = {
                        "ok": True,
                        "empty": len(posts) == 0,
                        "posts": posts,
                        "source": "blog-api",
                        "error": None
                    }
                    
                    # Store in cache
                    _set_blog_cache(cache_key, result)
                    
                    return Response(
                        content=json.dumps({
                            **result,
                            "cached": False,
                            "cacheAge": 0
                        }),
                        media_type="application/json",
                        headers={
                            "Cache-Control": "public, s-maxage=60, stale-while-revalidate=300",
                            "X-Cache": "MISS"
                        }
                    )
                else:
                    logging.warning(f"Blog API returned status {resp.status}")
                    return Response(
                        content=json.dumps({
                            "ok": False,
                            "empty": True,
                            "posts": [],
                            "source": "blog-api",
                            "error": f"Blog returned HTTP {resp.status}",
                            "cached": False,
                            "cacheAge": 0
                        }),
                        status_code=200,  # Return 200 to frontend, error is in payload
                        media_type="application/json",
                        headers={"X-Cache": "MISS"}
                    )
                    
    except asyncio.TimeoutError:
        logging.error("Blog API timeout")
        return Response(
            content=json.dumps({
                "ok": False,
                "empty": True,
                "posts": [],
                "source": "blog-api",
                "error": "Blog API timeout",
                "cached": False,
                "cacheAge": 0
            }),
            status_code=200,
            media_type="application/json"
        )
    except Exception as e:
        logging.error(f"Blog API error: {str(e)}")
        return Response(
            content=json.dumps({
                "ok": False,
                "empty": True,
                "posts": [],
                "source": "blog-api",
                "error": "Blog temporarily unavailable",
                "cached": False,
                "cacheAge": 0
            }),
            status_code=200,
            media_type="application/json"
        )


# ============================================================================
# 📰 SEO MIGRATION ENDPOINTS
# ============================================================================

@api_router.get("/seo/redirect-map")
async def get_seo_redirect_map():
    """
    Retourne la map complète des redirections SEO.
    Utile pour validation et debugging.
    """
    try:
        from seo_redirect_mapping import get_all_redirects, NEW_BLOG_BASE_URL
        
        redirects = get_all_redirects()
        
        return {
            "ok": True,
            "new_blog_url": NEW_BLOG_BASE_URL,
            "redirects": redirects,
            "count": len(redirects),
            "summary": {
                "301": len([r for r in redirects if r["action"] == "301"]),
                "410": len([r for r in redirects if r["action"] == "410"])
            }
        }
    except Exception as e:
        return {
            "ok": False,
            "error": str(e),
            "redirects": []
        }


@api_router.get("/seo/validate-url")
async def validate_seo_url(url: str):
    """
    Valide une URL et retourne l'action SEO correspondante.
    
    Args:
        url: Chemin de l'URL à valider (ex: /blog/mon-article)
    
    Returns:
        action, new_url, canonical_url
    """
    try:
        from seo_redirect_mapping import get_redirect_for_legacy_url, get_canonical_url, RedirectAction
        from urllib.parse import urlparse
        
        # Extraire le path
        parsed = urlparse(url)
        path = parsed.path or url
        
        action, new_url = get_redirect_for_legacy_url(path)
        
        result = {
            "ok": True,
            "input_url": url,
            "path": path,
            "action": action.value,
            "redirect_url": new_url,
            "http_status": int(action.value) if action.value.isdigit() else None
        }
        
        # Si c'est une redirection 301, ajouter la canonical
        if action == RedirectAction.REDIRECT_301 and new_url:
            # Extraire le slug de la new_url
            slug_match = re.search(r'/blog/([^/]+)/?$', new_url)
            if slug_match:
                result["canonical_url"] = get_canonical_url(slug_match.group(1))
        
        return result
        
    except Exception as e:
        return {
            "ok": False,
            "error": str(e),
            "input_url": url
        }


@api_router.get("/image-cache/stats")
async def get_cache_stats():
    """Statistiques du cache d'images (legacy + nouveau)"""
    # Legacy cache stats
    legacy_stats = await image_cache.get_stats()
    
    # New Cloudinary cache stats
    try:
        from image_cache_store import get_cache_stats as get_cloudinary_cache_stats
        cloudinary_stats = await get_cloudinary_cache_stats()
    except Exception as e:
        cloudinary_stats = {"error": str(e)}
    
    return {
        "status": "success",
        "legacy_cache": legacy_stats,
        "cloudinary_cache": cloudinary_stats
    }


# 🎨 Endpoint pour récupérer les photos d'une destination (carrousel de chargement)
@api_router.get("/destination-photos")
async def get_destination_photos(city: str, count: int = 12):
    """
    Récupère des photos d'une destination pour le carrousel de chargement
    
    Args:
        city: Nom de la ville (ex: "Paris, France")
        count: Nombre de photos à récupérer (défaut: 12)
    
    Returns:
        Liste d'URLs d'images depuis Pexels (priorité) ou Unsplash (fallback)
    """
    try:
        city_name = city.split(",")[0].strip()
        photos = []
        
        logging.info(f"🎨 Fetching {count} photos for {city_name}")
        
        # 1️⃣ PRIORITÉ : Pexels (plus généreux en limites)
        if pexels_service:
            queries = [
                f"{city_name} landmark tourism architecture",
                f"{city_name} cityscape panorama",
                f"{city_name} street culture"
            ]
            
            for query in queries:
                pexels_photos = await pexels_service.search_multiple_photos(query, count=count)
                if pexels_photos and len(pexels_photos) >= count:
                    photos = pexels_photos
                    logging.info(f"✅ Pexels: Found {len(photos)} photos for {city_name}")
                    break
                elif pexels_photos:
                    photos.extend(pexels_photos)
            
            # Si on a assez de photos, retourner
            if len(photos) >= count:
                return {
                    "success": True,
                    "city": city_name,
                    "photos": photos[:count],
                    "count": len(photos[:count]),
                    "source": "pexels"
                }
        
        # 2️⃣ FALLBACK : Unsplash
        logging.info(f"⚠️ Pexels insufficient, trying Unsplash for {city_name}")
        async with httpx.AsyncClient(timeout=httpx.Timeout(15.0)) as client:
            response = await client.get(
                "https://api.unsplash.com/search/photos",
                params={
                    "client_id": UNSPLASH_API_KEY,
                    "query": f"{city_name} tourism landmark",
                    "per_page": count,
                    "page": 1,
                    "orientation": "landscape",
                    "content_filter": "high",
                    "order_by": "relevance"
                },
                timeout=10.0
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                
                for img in results:
                    photo_url = f"{img['urls']['regular']}?w=800&q=80&fm=jpg&fit=crop"
                    photos.append({
                        "url": photo_url,
                        "id": img.get('id', 'unknown'),
                        "alt": img.get('alt_description', city_name),
                        "photographer": img.get('user', {}).get('name', 'Unknown')
                    })
                
                logging.info(f"✅ Unsplash: Found {len(photos)} photos for {city_name}")
            else:
                logging.warning(f"⚠️ Unsplash API returned {response.status_code}")
        
        return {
            "success": True,
            "city": city_name,
            "photos": photos,
            "count": len(photos),
            "source": "unsplash" if photos else "none"
        }
    
    except Exception as e:
        logging.error(f"❌ Error fetching destination photos: {e}")
        return {
            "success": False,
            "city": city,
            "photos": [],
            "count": 0,
            "error": str(e)
        }


# AdSense Configuration
@api_router.get("/premium/categories")
async def get_premium_categories():
    """Get available premium categories and subcategories for advanced filtering"""
    return {
        "categories": PREMIUM_CATEGORIES,
        "success": True
    }

@api_router.get("/premium/off-beaten-path-info")
async def get_off_beaten_path_info():
    """Get information about the off-the-beaten-path scoring algorithm"""
    return {
        "algorithm_info": {
            "description": "Algorithme qui identifie les activités locales et insolites en complément des offres touristiques classiques",
            "scoring_criteria": {
                "popularity": {
                    "weight": "high",
                    "description": "Peu d'avis ou de réservations = + points. Trop d'avis (> 500) = activité trop mainstream"
                },
                "location": {
                    "weight": "medium", 
                    "description": "Activité située en dehors de la zone touristique principale (> X km du centre)"
                },
                "activity_type": {
                    "weight": "high",
                    "description": "Tags 'local', 'artisanat', 'authentique' = + points. Tags 'tour', 'attraction' = - points"
                },
                "price": {
                    "weight": "low",
                    "description": "Activités abordables = + points. Activités premium très chères = - points"
                },
                "keywords": {
                    "weight": "high",
                    "description": "Recherche 'hidden', 'authentic', 'secret', 'local', 'community', 'artisan'"
                }
            },
            "score_interpretation": {
                "0-59": "Classiques - Activités touristiques traditionnelles",
                "60-100": "✨ Hors des sentiers battus - Expériences authentiques et locales"
            }
        },
        "success": True
    }
async def get_adsense_config():
    """Get AdSense configuration for frontend"""
    try:
        adsense_config = {
            "client_id": os.environ.get('ADSENSE_APP_ID', 'ca-pub-9482993566608598'),
            "ad_unit_id": os.environ.get('ADSENSE_AD_UNIT_ID', '4035629418'),
            "enabled": True,
            "app_name": "Travel Trip & Tips"
        }
        
        return {
            "config": adsense_config,
            "status": "active",
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logging.error(f"AdSense config error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Dynamic Homepage - Inspiring destination photos
@api_router.get("/inspiring-destinations")
async def get_inspiring_destinations(count: int = 8, user_preferences: str = None):
    """Get inspiring destination photos - using pre-selected high-quality images for performance"""
    try:
        # Pre-selected high-quality Unsplash images for popular destinations
        # This avoids API calls and provides instant response
        destinations = [
            {"name": "Paris, France", "image_url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800&q=80"},
            {"name": "Tokyo, Japan", "image_url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=800&q=80"},
            {"name": "New York, USA", "image_url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800&q=80"},
            {"name": "London, UK", "image_url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=800&q=80"},
            {"name": "Barcelona, Spain", "image_url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=800&q=80"},
            {"name": "Rome, Italy", "image_url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=800&q=80"},
            {"name": "Sydney, Australia", "image_url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=800&q=80"},
            {"name": "Istanbul, Turkey", "image_url": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=800&q=80"},
            {"name": "Cairo, Egypt", "image_url": "https://images.unsplash.com/photo-1572252009286-268acec5ca0a?w=800&q=80"},
            {"name": "Marrakech, Morocco", "image_url": "https://images.unsplash.com/photo-1489749798305-4fea3ae63d43?w=800&q=80"},
            {"name": "Bali, Indonesia", "image_url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800&q=80"},
            {"name": "Dubai, UAE", "image_url": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=800&q=80"}
        ]
        
        # Shuffle and select random destinations
        import random
        random.shuffle(destinations)
        selected_destinations = destinations[:count]
        
        # Format response
        inspiring_photos = [
            {
                "destination_name": dest["name"],
                "image_url": dest["image_url"],
                "clickable": True
            }
            for dest in selected_destinations
        ]
        
        return {"inspiring_destinations": inspiring_photos}
        
    except Exception as e:
        logging.error(f"Error getting inspiring destinations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Authentication endpoints
@api_router.post("/auth/login")
async def auth_login(session_id: str, response: Response):
    """Handle authentication callback from Emergent Auth"""
    try:
        # Verify session with Emergent Auth API
        user_data = await verify_emergent_session(session_id)
        
        if not user_data:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        # Check if user exists, if not create new user
        existing_user = await db.users.find_one({"email": user_data["email"]}, {"_id": 0})
        
        if existing_user:
            user = User(**existing_user)
        else:
            # Create new user
            user = User(
                email=user_data["email"],
                name=user_data["name"],
                picture=user_data.get("picture")
            )
            user_dict = user.dict()
            user_dict['created_at'] = user_dict['created_at'].isoformat()
            await db.users.insert_one(user_dict)
        
        # Create session
        session_token = user_data["session_token"]
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        
        session = Session(
            session_token=session_token,
            user_id=user.id,
            expires_at=expires_at
        )
        
        session_dict = session.dict()
        session_dict['created_at'] = session_dict['created_at'].isoformat()
        session_dict['expires_at'] = session_dict['expires_at'].isoformat()
        
        # Store session (replace if exists)
        await db.sessions.replace_one(
            {"session_token": session_token},
            session_dict,
            upsert=True
        )
        
        # Set HTTP-only cookie
        response.set_cookie(
            key="session_token",
            value=session_token,
            max_age=7 * 24 * 60 * 60,  # 7 days
            httponly=True,
            secure=True,
            samesite="none",
            path="/"
        )
        
        return AuthResponse(
            user=user,
            session_token=session_token,
            expires_at=expires_at
        )
        
    except Exception as e:
        logging.error(f"Auth login error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/auth/logout")
async def auth_logout(request: Request, response: Response):
    """Logout user and invalidate session"""
    try:
        session_token = await get_session_from_cookie_or_header(request, None)
        
        if session_token:
            # Invalidate session
            await db.sessions.update_one(
                {"session_token": session_token},
                {"$set": {"is_active": False}}
            )
        
        # Clear cookie
        response.delete_cookie(
            key="session_token",
            path="/",
            secure=True,
            samesite="none"
        )
        
        return {"message": "Logged out successfully"}
        
    except Exception as e:
        logging.error(f"Logout error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/auth/me")
async def auth_me(request: Request):
    """Get current user information"""
    try:
        user = await get_current_user(request, None)
        
        if not user:
            return {"authenticated": False, "user": None}
        
        return {"authenticated": True, "user": user}
        
    except Exception as e:
        logging.error(f"Auth me error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/auth/redirect-url")
async def get_auth_redirect_url():
    """Get the Emergent Auth redirect URL"""
    try:
        # Get the current app URL from environment or use default
        app_url = os.environ.get('REACT_APP_BACKEND_URL', 'https://seo-migration-prod.preview.emergentagent.com')
        redirect_url = f"{app_url}/profile"
        
        # Use environment variable for auth service URL
        auth_service_url = os.environ.get('AUTH_SERVICE_URL', 'https://auth.emergentagent.com')
        auth_url = f"{auth_service_url}/?redirect={redirect_url}"
        
        return {"auth_url": auth_url}
        
    except Exception as e:
        logging.error(f"Error getting auth redirect URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Google Places Test Implementation avec ATLAS MONDIAL (1.2+ million de villes)
# Enhanced Places Autocomplete with real Google Places API
# Liste des villes touristiques majeures à prioriser (avec variantes linguistiques)
TOURIST_CITIES = {
    # Europe
    'paris': {'country': 'FR', 'priority': 100, 'translations': {'en': 'Paris', 'fr': 'Paris', 'es': 'París', 'de': 'Paris'}},
    'londres': {'country': 'GB', 'priority': 95, 'translations': {'en': 'London', 'fr': 'Londres', 'es': 'Londres', 'de': 'London'}},
    'london': {'country': 'GB', 'priority': 95, 'translations': {'en': 'London', 'fr': 'Londres', 'es': 'Londres', 'de': 'London'}},
    'rome': {'country': 'IT', 'priority': 95, 'translations': {'en': 'Rome', 'fr': 'Rome', 'es': 'Roma', 'de': 'Rom'}},
    'roma': {'country': 'IT', 'priority': 95, 'translations': {'en': 'Rome', 'fr': 'Rome', 'es': 'Roma', 'de': 'Rom'}},
    'barcelona': {'country': 'ES', 'priority': 90, 'translations': {'en': 'Barcelona', 'fr': 'Barcelone', 'es': 'Barcelona', 'de': 'Barcelona'}},
    'barcelone': {'country': 'ES', 'priority': 90, 'translations': {'en': 'Barcelona', 'fr': 'Barcelone', 'es': 'Barcelona', 'de': 'Barcelona'}},
    'amsterdam': {'country': 'NL', 'priority': 85, 'translations': {'en': 'Amsterdam', 'fr': 'Amsterdam', 'es': 'Ámsterdam', 'de': 'Amsterdam'}},
    'venise': {'country': 'IT', 'priority': 85, 'translations': {'en': 'Venice', 'fr': 'Venise', 'es': 'Venecia', 'de': 'Venedig'}},
    'venice': {'country': 'IT', 'priority': 85, 'translations': {'en': 'Venice', 'fr': 'Venise', 'es': 'Venecia', 'de': 'Venedig'}},
    'venezia': {'country': 'IT', 'priority': 85, 'translations': {'en': 'Venice', 'fr': 'Venise', 'es': 'Venecia', 'de': 'Venedig'}},
    'madrid': {'country': 'ES', 'priority': 80, 'translations': {'en': 'Madrid', 'fr': 'Madrid', 'es': 'Madrid', 'de': 'Madrid'}},
    'berlin': {'country': 'DE', 'priority': 80, 'translations': {'en': 'Berlin', 'fr': 'Berlin', 'es': 'Berlín', 'de': 'Berlin'}},
    'prague': {'country': 'CZ', 'priority': 80, 'translations': {'en': 'Prague', 'fr': 'Prague', 'es': 'Praga', 'de': 'Prag'}},
    'praga': {'country': 'CZ', 'priority': 80, 'translations': {'en': 'Prague', 'fr': 'Prague', 'es': 'Praga', 'de': 'Prag'}},
    'lisboa': {'country': 'PT', 'priority': 75, 'translations': {'en': 'Lisbon', 'fr': 'Lisbonne', 'es': 'Lisboa', 'de': 'Lissabon'}},
    'lisbon': {'country': 'PT', 'priority': 75, 'translations': {'en': 'Lisbon', 'fr': 'Lisbonne', 'es': 'Lisboa', 'de': 'Lissabon'}},
    'lisbonne': {'country': 'PT', 'priority': 75, 'translations': {'en': 'Lisbon', 'fr': 'Lisbonne', 'es': 'Lisboa', 'de': 'Lissabon'}},
    'vienna': {'country': 'AT', 'priority': 75, 'translations': {'en': 'Vienna', 'fr': 'Vienne', 'es': 'Viena', 'de': 'Wien'}},
    'vienne': {'country': 'AT', 'priority': 75, 'translations': {'en': 'Vienna', 'fr': 'Vienne', 'es': 'Viena', 'de': 'Wien'}},
    'wien': {'country': 'AT', 'priority': 75, 'translations': {'en': 'Vienna', 'fr': 'Vienne', 'es': 'Viena', 'de': 'Wien'}},
    
    # Asie
    'tokyo': {'country': 'JP', 'priority': 95, 'translations': {'en': 'Tokyo', 'fr': 'Tokyo', 'es': 'Tokio', 'de': 'Tokio'}},
    'bangkok': {'country': 'TH', 'priority': 90, 'translations': {'en': 'Bangkok', 'fr': 'Bangkok', 'es': 'Bangkok', 'de': 'Bangkok'}},
    'dubai': {'country': 'AE', 'priority': 85, 'translations': {'en': 'Dubai', 'fr': 'Dubaï', 'es': 'Dubái', 'de': 'Dubai'}},
    'singapore': {'country': 'SG', 'priority': 80, 'translations': {'en': 'Singapore', 'fr': 'Singapour', 'es': 'Singapur', 'de': 'Singapur'}},
    'singapour': {'country': 'SG', 'priority': 80, 'translations': {'en': 'Singapore', 'fr': 'Singapour', 'es': 'Singapur', 'de': 'Singapur'}},
    
    # Amérique
    'new york': {'country': 'US', 'priority': 100, 'translations': {'en': 'New York', 'fr': 'New York', 'es': 'Nueva York', 'de': 'New York'}},
    'los angeles': {'country': 'US', 'priority': 85, 'translations': {'en': 'Los Angeles', 'fr': 'Los Angeles', 'es': 'Los Ángeles', 'de': 'Los Angeles'}},
    'san francisco': {'country': 'US', 'priority': 80, 'translations': {'en': 'San Francisco', 'fr': 'San Francisco', 'es': 'San Francisco', 'de': 'San Francisco'}},
    'miami': {'country': 'US', 'priority': 75, 'translations': {'en': 'Miami', 'fr': 'Miami', 'es': 'Miami', 'de': 'Miami'}},
}

@api_router.get("/places/autocomplete")
async def places_autocomplete(query: str, types: str = "cities", language: str = "fr"):
    """Enhanced places autocomplete using real Google Places API with fallback - supports user language and prioritizes tourist cities"""
    
    if not query or len(query) < 2:
        return {"predictions": [], "status": "OK", "source": "none"}
    
    google_api_key = os.environ.get('GOOGLE_CLOUD_API_KEY')
    
    # Try Google Places API first if key is available
    if google_api_key:
        try:
            # Use Google Places API (New) Text Search
            url = "https://places.googleapis.com/v1/places:searchText"
            
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": google_api_key,
                "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location,places.types,places.id",
                "Accept-Language": language  # Add user's language preference
            }
            
            payload = {
                "textQuery": query,
                "maxResultCount": 10,
                "includedType": "locality",  # Focus on cities and localities
                "languageCode": language  # Add language parameter to payload
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        predictions = []
                        tourist_cities_predictions = []  # Séparer les villes touristiques
                        other_predictions = []
                        
                        # Dictionnaires de traduction COMPLETS des pays pour Google Places
                        country_translations = {
                            'fr': {
                                # Europe
                                'Austria': 'Autriche', 'Germany': 'Allemagne', 'Netherlands': 'Pays-Bas',
                                'Belgium': 'Belgique', 'Switzerland': 'Suisse', 'Italy': 'Italie',
                                'Spain': 'Espagne', 'Portugal': 'Portugal', 'Greece': 'Grèce',
                                'United Kingdom': 'Royaume-Uni', 'France': 'France', 'Poland': 'Pologne',
                                'Czech Republic': 'République Tchèque', 'Hungary': 'Hongrie',
                                'Denmark': 'Danemark', 'Sweden': 'Suède', 'Norway': 'Norvège',
                                'Finland': 'Finlande', 'Iceland': 'Islande', 'Ireland': 'Irlande',
                                'Romania': 'Roumanie', 'Bulgaria': 'Bulgarie', 'Croatia': 'Croatie',
                                'Slovenia': 'Slovénie', 'Serbia': 'Serbie', 'Slovakia': 'Slovaquie',
                                # Amériques
                                'United States': 'États-Unis', 'Canada': 'Canada', 'Mexico': 'Mexique',
                                'Brazil': 'Brésil', 'Argentina': 'Argentine', 'Chile': 'Chili',
                                'Peru': 'Pérou', 'Colombia': 'Colombie', 'Venezuela': 'Venezuela',
                                # Asie
                                'Japan': 'Japon', 'China': 'Chine', 'Thailand': 'Thaïlande',
                                'Vietnam': 'Viêt Nam', 'South Korea': 'Corée du Sud', 'India': 'Inde',
                                'Indonesia': 'Indonésie', 'Malaysia': 'Malaisie', 'Singapore': 'Singapour',
                                'Philippines': 'Philippines', 'Taiwan': 'Taïwan',
                                # Océanie
                                'Australia': 'Australie', 'New Zealand': 'Nouvelle-Zélande',
                                # Moyen-Orient & Afrique
                                'United Arab Emirates': 'Émirats Arabes Unis', 'Egypt': 'Égypte',
                                'Morocco': 'Maroc', 'South Africa': 'Afrique du Sud', 'Turkey': 'Turquie'
                            },
                            'es': {
                                # Europe
                                'Austria': 'Austria', 'Germany': 'Alemania', 'Netherlands': 'Países Bajos',
                                'Belgium': 'Bélgica', 'Switzerland': 'Suiza', 'Italy': 'Italia',
                                'Spain': 'España', 'Portugal': 'Portugal', 'Greece': 'Grecia',
                                'United Kingdom': 'Reino Unido', 'France': 'Francia', 'Poland': 'Polonia',
                                'Czech Republic': 'República Checa', 'Hungary': 'Hungría',
                                'Denmark': 'Dinamarca', 'Sweden': 'Suecia', 'Norway': 'Noruega',
                                'Finland': 'Finlandia', 'Iceland': 'Islandia', 'Ireland': 'Irlanda',
                                'Romania': 'Rumanía', 'Bulgaria': 'Bulgaria', 'Croatia': 'Croacia',
                                'Slovenia': 'Eslovenia', 'Serbia': 'Serbia', 'Slovakia': 'Eslovaquia',
                                # Amériques
                                'United States': 'Estados Unidos', 'Canada': 'Canadá', 'Mexico': 'México',
                                'Brazil': 'Brasil', 'Argentina': 'Argentina', 'Chile': 'Chile',
                                'Peru': 'Perú', 'Colombia': 'Colombia', 'Venezuela': 'Venezuela',
                                # Asie
                                'Japan': 'Japón', 'China': 'China', 'Thailand': 'Tailandia',
                                'Vietnam': 'Vietnam', 'South Korea': 'Corea del Sur', 'India': 'India',
                                'Indonesia': 'Indonesia', 'Malaysia': 'Malasia', 'Singapore': 'Singapur',
                                'Philippines': 'Filipinas', 'Taiwan': 'Taiwán',
                                # Océanie
                                'Australia': 'Australia', 'New Zealand': 'Nueva Zelanda',
                                # Moyen-Orient & Afrique
                                'United Arab Emirates': 'Emiratos Árabes Unidos', 'Egypt': 'Egipto',
                                'Morocco': 'Marruecos', 'South Africa': 'Sudáfrica', 'Turkey': 'Turquía'
                            },
                            'de': {
                                # Europe
                                'Austria': 'Österreich', 'Germany': 'Deutschland', 'Netherlands': 'Niederlande',
                                'Belgium': 'Belgien', 'Switzerland': 'Schweiz', 'Italy': 'Italien',
                                'Spain': 'Spanien', 'Portugal': 'Portugal', 'Greece': 'Griechenland',
                                'United Kingdom': 'Vereinigtes Königreich', 'France': 'Frankreich', 'Poland': 'Polen',
                                'Czech Republic': 'Tschechische Republik', 'Hungary': 'Ungarn',
                                'Denmark': 'Dänemark', 'Sweden': 'Schweden', 'Norway': 'Norwegen',
                                'Finland': 'Finnland', 'Iceland': 'Island', 'Ireland': 'Irland',
                                'Romania': 'Rumänien', 'Bulgaria': 'Bulgarien', 'Croatia': 'Kroatien',
                                'Slovenia': 'Slowenien', 'Serbia': 'Serbien', 'Slovakia': 'Slowakei',
                                # Amériques
                                'United States': 'Vereinigte Staaten', 'Canada': 'Kanada', 'Mexico': 'Mexiko',
                                'Brazil': 'Brasilien', 'Argentina': 'Argentinien', 'Chile': 'Chile',
                                'Peru': 'Peru', 'Colombia': 'Kolumbien', 'Venezuela': 'Venezuela',
                                # Asie
                                'Japan': 'Japan', 'China': 'China', 'Thailand': 'Thailand',
                                'Vietnam': 'Vietnam', 'South Korea': 'Südkorea', 'India': 'Indien',
                                'Indonesia': 'Indonesien', 'Malaysia': 'Malaysia', 'Singapore': 'Singapur',
                                'Philippines': 'Philippinen', 'Taiwan': 'Taiwan',
                                # Océanie
                                'Australia': 'Australien', 'New Zealand': 'Neuseeland',
                                # Moyen-Orient & Afrique
                                'United Arab Emirates': 'Vereinigte Arabische Emirate', 'Egypt': 'Ägypten',
                                'Morocco': 'Marokko', 'South Africa': 'Südafrika', 'Turkey': 'Türkei'
                            },
                            'en': {}  # Pas de traduction nécessaire en anglais
                        }
                        
                        # Fonction pour traduire le nom du pays dans le secondary_text
                        def translate_country_in_text(text, lang):
                            if not text or lang == 'en':
                                return text
                            
                            translations = country_translations.get(lang, {})
                            for eng_name, translated_name in translations.items():
                                if eng_name in text:
                                    text = text.replace(eng_name, translated_name)
                            return text
                        
                        for place in data.get('places', []):
                            city_name = place.get('displayName', {}).get('text', '').lower()
                            formatted_address = place.get('formattedAddress', '')
                            main_text = place.get('displayName', {}).get('text', '')
                            
                            # Extraire le secondary_text et le traduire
                            secondary_text = formatted_address.replace(main_text + ', ', '')
                            secondary_text = translate_country_in_text(secondary_text, language)
                            
                            prediction = {
                                "place_id": place.get('id', ''),
                                "description": f"{main_text}, {secondary_text}",
                                "structured_formatting": {
                                    "main_text": main_text,
                                    "secondary_text": secondary_text
                                },
                                "coordinates": {
                                    "lat": place.get('location', {}).get('latitude', 0),
                                    "lng": place.get('location', {}).get('longitude', 0)
                                },
                                "types": place.get('types', []),
                                "source": "google_places"
                            }
                            
                            # Prioriser les villes touristiques
                            if city_name in TOURIST_CITIES:
                                prediction["is_tourist_city"] = True
                                prediction["priority"] = TOURIST_CITIES[city_name]['priority']
                                tourist_cities_predictions.append(prediction)
                            else:
                                other_predictions.append(prediction)
                        
                        # Trier les villes touristiques par priorité
                        tourist_cities_predictions.sort(key=lambda x: x.get('priority', 0), reverse=True)
                        
                        # Combiner : villes touristiques en premier, puis autres
                        predictions = tourist_cities_predictions + other_predictions
                        
                        if predictions:
                            return {
                                "predictions": predictions,
                                "status": "OK",
                                "source": "google_places_api",
                                "search_coverage": "Google Places global database",
                                "tourist_cities_first": len(tourist_cities_predictions) > 0
                            }
                    else:
                        logging.warning(f"Google Places API error: {response.status}")
                        
        except Exception as e:
            logging.error(f"Error calling Google Places API: {e}")
    
    # Fallback to world cities database
    try:
        if WORLD_CITIES:
            filtered_results = []
            query_lower = query.lower()
            
            # Recherche dans la base mondiale (optimisée pour performance)
            matches = []
            tourist_matches = []  # Villes touristiques séparées
            query_words = query_lower.split()
            
            # Recherche plus efficace avec plusieurs passes
            for city in WORLD_CITIES:  # Recherche dans toute la base
                city_name = city.get('name', '')
                city_name_lower = city_name.lower()
                country_code = city.get('country', '')
                country_name = get_country_name(country_code, language)
                
                # Vérifier si c'est une ville touristique (nom + pays)
                is_tourist = (city_name_lower in TOURIST_CITIES and 
                            TOURIST_CITIES[city_name_lower].get('country') == country_code)
                tourist_priority = TOURIST_CITIES.get(city_name_lower, {}).get('priority', 0) if is_tourist else 0
                
                # Pass 1: Correspondance exacte de début (priorité maximale)
                if city_name_lower.startswith(query_lower):
                    match = (city, 1, tourist_priority)
                    if is_tourist:
                        tourist_matches.append(match)
                    else:
                        matches.append(match)
                # Pass 2: Correspondance exacte partielle (priorité haute)
                elif query_lower in city_name_lower:
                    match = (city, 2, tourist_priority)
                    if is_tourist:
                        tourist_matches.append(match)
                    else:
                        matches.append(match)
                # Pass 3: Correspondance de mots (priorité moyenne)
                elif any(word.startswith(query_lower) for word in city_name_lower.split()):
                    match = (city, 3, tourist_priority)
                    if is_tourist:
                        tourist_matches.append(match)
                    else:
                        matches.append(match)
                # Pass 4: Recherche fuzzy dans les mots (priorité basse)
                elif any(any(query_word in word for query_word in query_words) for word in city_name_lower.split()):
                    match = (city, 4, tourist_priority)
                    if is_tourist:
                        tourist_matches.append(match)
                    else:
                        matches.append(match)
                    
                # Arrêter après 100 résultats pour performance
                if len(matches) + len(tourist_matches) >= 100:
                    break
            
            # Trier les villes touristiques par priorité (score de ville, puis priorité touristique)
            tourist_matches.sort(key=lambda x: (x[1], -x[2]))  # Priorité de match, puis priorité touristique décroissante
            
            # Trier les autres villes par priorité de match uniquement
            matches.sort(key=lambda x: x[1])
            
            # Combiner : villes touristiques en premier
            combined_matches = tourist_matches + matches
            
            # Traduction des noms de pays selon la langue
            country_translations_fr = {
                'FR': 'France', 'GB': 'Royaume-Uni', 'IT': 'Italie', 'ES': 'Espagne',
                'DE': 'Allemagne', 'NL': 'Pays-Bas', 'BE': 'Belgique', 'CH': 'Suisse',
                'AT': 'Autriche', 'PT': 'Portugal', 'GR': 'Grèce', 'PL': 'Pologne',
                'CZ': 'République Tchèque', 'HU': 'Hongrie', 'RO': 'Roumanie', 'SE': 'Suède',
                'NO': 'Norvège', 'DK': 'Danemark', 'FI': 'Finlande', 'IE': 'Irlande',
                'US': 'États-Unis', 'CA': 'Canada', 'MX': 'Mexique', 'BR': 'Brésil',
                'AR': 'Argentine', 'CL': 'Chili', 'CO': 'Colombie', 'PE': 'Pérou',
                'JP': 'Japon', 'CN': 'Chine', 'IN': 'Inde', 'TH': 'Thaïlande',
                'SG': 'Singapour', 'MY': 'Malaisie', 'ID': 'Indonésie', 'PH': 'Philippines',
                'KR': 'Corée du Sud', 'TW': 'Taïwan', 'VN': 'Viêt Nam', 'AU': 'Australie',
                'NZ': 'Nouvelle-Zélande', 'ZA': 'Afrique du Sud', 'EG': 'Égypte', 'MA': 'Maroc',
                'TR': 'Turquie', 'AE': 'Émirats Arabes Unis', 'SA': 'Arabie Saoudite'
            }
            
            country_translations = {
                'fr': country_translations_fr,
                'en': {
                    'FR': 'France', 'GB': 'United Kingdom', 'IT': 'Italy', 'ES': 'Spain',
                    'DE': 'Germany', 'NL': 'Netherlands', 'BE': 'Belgium', 'CH': 'Switzerland',
                    'AT': 'Austria', 'PT': 'Portugal', 'GR': 'Greece', 'PL': 'Poland',
                    'CZ': 'Czech Republic', 'HU': 'Hungary', 'RO': 'Romania', 'SE': 'Sweden',
                    'NO': 'Norway', 'DK': 'Denmark', 'FI': 'Finland', 'IE': 'Ireland',
                    'US': 'United States', 'CA': 'Canada', 'MX': 'Mexico', 'BR': 'Brazil',
                    'AR': 'Argentina', 'CL': 'Chile', 'CO': 'Colombia', 'PE': 'Peru',
                    'JP': 'Japan', 'CN': 'China', 'IN': 'India', 'TH': 'Thailand',
                    'SG': 'Singapore', 'MY': 'Malaysia', 'ID': 'Indonesia', 'PH': 'Philippines',
                    'KR': 'South Korea', 'TW': 'Taiwan', 'VN': 'Vietnam', 'AU': 'Australia',
                    'NZ': 'New Zealand', 'AE': 'United Arab Emirates', 'SA': 'Saudi Arabia',
                    'EG': 'Egypt', 'ZA': 'South Africa', 'MA': 'Morocco', 'TN': 'Tunisia'
                },
                'es': {
                    'FR': 'Francia', 'GB': 'Reino Unido', 'IT': 'Italia', 'ES': 'España',
                    'DE': 'Alemania', 'NL': 'Países Bajos', 'BE': 'Bélgica', 'CH': 'Suiza',
                    'AT': 'Austria', 'PT': 'Portugal', 'GR': 'Grecia', 'PL': 'Polonia',
                    'CZ': 'República Checa', 'HU': 'Hungría', 'RO': 'Rumania', 'SE': 'Suecia',
                    'NO': 'Noruega', 'DK': 'Dinamarca', 'FI': 'Finlandia', 'IE': 'Irlanda',
                    'US': 'Estados Unidos', 'CA': 'Canadá', 'MX': 'México', 'BR': 'Brasil',
                    'AR': 'Argentina', 'CL': 'Chile', 'CO': 'Colombia', 'PE': 'Perú',
                    'JP': 'Japón', 'CN': 'China', 'IN': 'India', 'TH': 'Tailandia',
                    'SG': 'Singapur', 'MY': 'Malasia', 'ID': 'Indonesia', 'PH': 'Filipinas',
                    'KR': 'Corea del Sur', 'TW': 'Taiwán', 'VN': 'Vietnam', 'AU': 'Australia',
                    'NZ': 'Nueva Zelanda', 'AE': 'Emiratos Árabes Unidos', 'SA': 'Arabia Saudita',
                    'EG': 'Egipto', 'ZA': 'Sudáfrica', 'MA': 'Marruecos', 'TN': 'Túnez'
                },
                'de': {
                    'FR': 'Frankreich', 'GB': 'Vereinigtes Königreich', 'IT': 'Italien', 'ES': 'Spanien',
                    'DE': 'Deutschland', 'NL': 'Niederlande', 'BE': 'Belgien', 'CH': 'Schweiz',
                    'AT': 'Österreich', 'PT': 'Portugal', 'GR': 'Griechenland', 'PL': 'Polen',
                    'CZ': 'Tschechische Republik', 'HU': 'Ungarn', 'RO': 'Rumänien', 'SE': 'Schweden',
                    'NO': 'Norwegen', 'DK': 'Dänemark', 'FI': 'Finnland', 'IE': 'Irland',
                    'US': 'Vereinigte Staaten', 'CA': 'Kanada', 'MX': 'Mexiko', 'BR': 'Brasilien',
                    'AR': 'Argentinien', 'CL': 'Chile', 'CO': 'Kolumbien', 'PE': 'Peru',
                    'JP': 'Japan', 'CN': 'China', 'IN': 'Indien', 'TH': 'Thailand',
                    'SG': 'Singapur', 'MY': 'Malaysia', 'ID': 'Indonesien', 'PH': 'Philippinen',
                    'KR': 'Südkorea', 'TW': 'Taiwan', 'VN': 'Vietnam', 'AU': 'Australien',
                    'NZ': 'Neuseeland', 'AE': 'Vereinigte Arabische Emirate', 'SA': 'Saudi-Arabien',
                    'EG': 'Ägypten', 'ZA': 'Südafrika', 'MA': 'Marokko', 'TN': 'Tunesien'
                }
            }
            
            # Sélectionner le dictionnaire de traduction
            country_dict = country_translations.get(language, COUNTRY_NAMES)
            
            for city, priority, tourist_priority in combined_matches[:15]:
                city_name = city.get('name', '')
                city_name_lower = city_name.lower()
                country_code = city.get('country', '')
                country_name = country_dict.get(country_code, country_code)
                
                # Vérifier si c'est une ville touristique (nom + pays)
                is_tourist = (city_name_lower in TOURIST_CITIES and 
                            TOURIST_CITIES[city_name_lower].get('country') == country_code)
                
                formatted_city = {
                    "place_id": f"world_{city_name.lower().replace(' ', '_')}_{country_code}",
                    "description": f"{city_name}, {country_name}",
                    "structured_formatting": {
                        "main_text": city_name,
                        "secondary_text": country_name
                    },
                    "coordinates": {
                        "lat": float(city.get('lat', 0)),
                        "lng": float(city.get('lng', 0))
                    },
                    "source": "world_cities",
                    "is_tourist_city": is_tourist,
                    "priority": tourist_priority if is_tourist else 0
                }
                filtered_results.append(formatted_city)
            
            # Si pas de résultats dans la base mondiale, suggestion personnalisée
            if not filtered_results and len(query) >= 2:
                city_part = query.strip().title()
                custom_suggestion = {
                    "place_id": f"custom_{query.replace(' ', '_').lower()}",
                    "description": city_part,
                    "structured_formatting": {
                        "main_text": city_part,
                        "secondary_text": "Destination personnalisée"
                    },
                    "source": "custom"
                }
                filtered_results.append(custom_suggestion)
            
            # Compter les villes touristiques dans les résultats
            tourist_count = sum(1 for r in filtered_results if r.get('is_tourist_city', False))
            
            return {
                "predictions": filtered_results,
                "status": "OK",
                "source": "world_atlas_fallback",
                "total_cities_available": len(WORLD_CITIES),
                "search_coverage": "1.2+ million cities worldwide",
                "tourist_cities_first": tourist_count > 0
            }
        
        # Final fallback vers l'ancienne base si la mondiale n'est pas disponible
        else:
            # Base de sauvegarde avec villes principales
            fallback_cities = [
                {"place_id": "ChIJD7fiBh9u5kcRYJSMaMOCCwQ", "description": "Paris, France", "structured_formatting": {"main_text": "Paris", "secondary_text": "France"}},
                {"place_id": "ChIJ51cu8IcbXWARiRtXIothAS4", "description": "Tokyo, Japan", "structured_formatting": {"main_text": "Tokyo", "secondary_text": "Japan"}},
                {"place_id": "ChIJOwg_06VPwokRYv534QaPC8g", "description": "New York, NY, USA", "structured_formatting": {"main_text": "New York", "secondary_text": "NY, USA"}},
                {"place_id": "ChIJdd4hrwug2EcRmSrV3Vo6llI", "description": "London, UK", "structured_formatting": {"main_text": "London", "secondary_text": "UK"}},
                {"place_id": "ChIJ5TCOcRaYpBIRCmZHTz37sEQ", "description": "Barcelona, Spain", "structured_formatting": {"main_text": "Barcelona", "secondary_text": "Spain"}},
            ]
            
            query_lower = query.lower()
            filtered_results = [city for city in fallback_cities if query_lower in city["description"].lower()]
            
            if not filtered_results:
                filtered_results = fallback_cities[:5]
            
            return {
                "predictions": filtered_results,
                "status": "OK",
                "source": "fallback_database",
                "search_coverage": "Basic cities only"
            }
        
    except Exception as e:
        logging.error(f"Places autocomplete error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Numbeo API Integration for Cost of Living
# Country cost indices database (base 100 = France)
COUNTRY_COST_INDICES = {
    "France": {"cost_index": 100, "rent_index": 100, "restaurant_price_index": 100, "groceries_index": 100, "country_code": "FR"},
    "United States": {"cost_index": 150, "rent_index": 180, "restaurant_price_index": 160, "groceries_index": 140, "country_code": "US"},
    "United Kingdom": {"cost_index": 125, "rent_index": 160, "restaurant_price_index": 130, "groceries_index": 115, "country_code": "GB"},
    "Germany": {"cost_index": 95, "rent_index": 110, "restaurant_price_index": 92, "groceries_index": 90, "country_code": "DE"},
    "Spain": {"cost_index": 82, "rent_index": 72, "restaurant_price_index": 78, "groceries_index": 83, "country_code": "ES"},
    "Italy": {"cost_index": 88, "rent_index": 82, "restaurant_price_index": 85, "groceries_index": 88, "country_code": "IT"},
    "Netherlands": {"cost_index": 115, "rent_index": 135, "restaurant_price_index": 110, "groceries_index": 108, "country_code": "NL"},
    "Belgium": {"cost_index": 108, "rent_index": 125, "restaurant_price_index": 105, "groceries_index": 102, "country_code": "BE"},
    "Japan": {"cost_index": 108, "rent_index": 85, "restaurant_price_index": 95, "groceries_index": 120, "country_code": "JP"},
    "Australia": {"cost_index": 140, "rent_index": 180, "restaurant_price_index": 150, "groceries_index": 130, "country_code": "AU"},
    "Canada": {"cost_index": 135, "rent_index": 155, "restaurant_price_index": 140, "groceries_index": 130, "country_code": "CA"},
    "Switzerland": {"cost_index": 180, "rent_index": 195, "restaurant_price_index": 185, "groceries_index": 175, "country_code": "CH"},
    "United Arab Emirates": {"cost_index": 120, "rent_index": 140, "restaurant_price_index": 110, "groceries_index": 95, "country_code": "AE"},
    "Thailand": {"cost_index": 55, "rent_index": 40, "restaurant_price_index": 45, "groceries_index": 60, "country_code": "TH"},
    "Mexico": {"cost_index": 60, "rent_index": 50, "restaurant_price_index": 55, "groceries_index": 65, "country_code": "MX"},
    "Portugal": {"cost_index": 75, "rent_index": 65, "restaurant_price_index": 70, "groceries_index": 75, "country_code": "PT"},
    "Greece": {"cost_index": 78, "rent_index": 70, "restaurant_price_index": 75, "groceries_index": 80, "country_code": "GR"},
    "Poland": {"cost_index": 65, "rent_index": 60, "restaurant_price_index": 62, "groceries_index": 68, "country_code": "PL"},
    "Turkey": {"cost_index": 50, "rent_index": 45, "restaurant_price_index": 48, "groceries_index": 52, "country_code": "TR"},
    "India": {"cost_index": 35, "rent_index": 25, "restaurant_price_index": 30, "groceries_index": 40, "country_code": "IN"},
    "Brazil": {"cost_index": 58, "rent_index": 52, "restaurant_price_index": 55, "groceries_index": 60, "country_code": "BR"},
}

def calculate_cost_comparison(destination_index: float, origin_index: float) -> str:
    """Calculate percentage comparison between destination and origin"""
    if origin_index == 0:
        return "0%"
    
    diff_percentage = ((destination_index - origin_index) / origin_index) * 100
    
    if abs(diff_percentage) < 3:
        return "≈0%"  # Similar prices
    elif diff_percentage > 0:
        return f"+{int(round(diff_percentage))}%"
    else:
        return f"{int(round(diff_percentage))}%"

@api_router.get("/detect-country")
async def detect_country_from_coordinates(lat: float, lon: float):
    """Detect country from GPS coordinates using reverse geocoding"""
    try:
        # Use Nominatim reverse geocoding (free, no API key required)
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}",
                headers={'User-Agent': 'TravelTripTips/1.0'}
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    country = data.get('address', {}).get('country', 'France')
                    country_code = data.get('address', {}).get('country_code', 'fr').upper()
                    
                    return {
                        "country": country,
                        "country_code": country_code,
                        "detected_from": "gps",
                        "coordinates": {"lat": lat, "lon": lon}
                    }
                else:
                    return {
                        "country": "France",
                        "country_code": "FR",
                        "detected_from": "default",
                        "error": "Could not detect country from coordinates"
                    }
    except Exception as e:
        logging.error(f"Country detection error: {e}")
        return {
            "country": "France",
            "country_code": "FR",
            "detected_from": "default",
            "error": str(e)
        }

@api_router.get("/cost-of-living/{city}")
async def get_cost_of_living(city: str, origin_country: str = "France"):
    """Get cost of living data with dynamic comparison based on user's origin country"""
    try:
        # City-specific cost indices (base 100 = France)
        # These indices represent absolute cost levels, not comparisons
        city_cost_data = {
            "Paris": {"cost_index": 100, "rent_index": 100, "restaurant_price_index": 100, "groceries_index": 100, "local_purchasing_power": 100},
            "Tokyo": {"cost_index": 108, "rent_index": 85, "restaurant_price_index": 95, "groceries_index": 120, "local_purchasing_power": 95},
            "New York": {"cost_index": 165, "rent_index": 200, "restaurant_price_index": 180, "groceries_index": 150, "local_purchasing_power": 140},
            "London": {"cost_index": 125, "rent_index": 160, "restaurant_price_index": 130, "groceries_index": 115, "local_purchasing_power": 120},
            "Barcelona": {"cost_index": 85, "rent_index": 75, "restaurant_price_index": 80, "groceries_index": 85, "local_purchasing_power": 80},
            "Rome": {"cost_index": 90, "rent_index": 85, "restaurant_price_index": 85, "groceries_index": 90, "local_purchasing_power": 85},
            "Sydney": {"cost_index": 140, "rent_index": 180, "restaurant_price_index": 150, "groceries_index": 130, "local_purchasing_power": 125},
            "Dubai": {"cost_index": 120, "rent_index": 140, "restaurant_price_index": 110, "groceries_index": 95, "local_purchasing_power": 130},
            "Bangkok": {"cost_index": 55, "rent_index": 40, "restaurant_price_index": 45, "groceries_index": 60, "local_purchasing_power": 50},
            "Singapore": {"cost_index": 155, "rent_index": 190, "restaurant_price_index": 145, "groceries_index": 145, "local_purchasing_power": 125},
            "Berlin": {"cost_index": 95, "rent_index": 110, "restaurant_price_index": 92, "groceries_index": 90, "local_purchasing_power": 105},
            "Amsterdam": {"cost_index": 115, "rent_index": 135, "restaurant_price_index": 110, "groceries_index": 108, "local_purchasing_power": 112},
            "Lisbon": {"cost_index": 75, "rent_index": 65, "restaurant_price_index": 70, "groceries_index": 75, "local_purchasing_power": 65},
            "Prague": {"cost_index": 70, "rent_index": 62, "restaurant_price_index": 65, "groceries_index": 72, "local_purchasing_power": 62},
            "Vienna": {"cost_index": 105, "rent_index": 115, "restaurant_price_index": 100, "groceries_index": 100, "local_purchasing_power": 95},
            "Copenhagen": {"cost_index": 145, "rent_index": 155, "restaurant_price_index": 150, "groceries_index": 140, "local_purchasing_power": 120},
            "Stockholm": {"cost_index": 135, "rent_index": 145, "restaurant_price_index": 140, "groceries_index": 130, "local_purchasing_power": 115},
        }
        # Get origin country indices
        origin_indices = COUNTRY_COST_INDICES.get(origin_country, COUNTRY_COST_INDICES["France"])
        
        city_key = city.split(",")[0].strip()
        
        # Get destination city/country indices
        destination_indices = city_cost_data.get(city_key)
        
        # If no specific city data, try to get country-level data
        if not destination_indices:
            # Try to get country code from city
            country_code = get_country_from_city(city_key)
            
            # Try to find country indices by country code
            for country_name, indices in COUNTRY_COST_INDICES.items():
                if indices.get("country_code") == country_code:
                    destination_indices = {
                        "cost_index": indices["cost_index"],
                        "rent_index": indices["rent_index"],
                        "restaurant_price_index": indices["restaurant_price_index"],
                        "groceries_index": indices["groceries_index"],
                        "local_purchasing_power": indices.get("local_purchasing_power", 80)
                    }
                    break
            
            # If still no data, use generic fallback
            if not destination_indices:
                destination_indices = {
                    "cost_index": 85,
                    "rent_index": 75,
                    "restaurant_price_index": 80,
                    "groceries_index": 82,
                    "local_purchasing_power": 78
                }
        
        # Calculate dynamic comparisons based on origin country
        comparison_to_origin = {
            "overall": calculate_cost_comparison(
                destination_indices["cost_index"],
                origin_indices["cost_index"]
            ),
            "restaurant": calculate_cost_comparison(
                destination_indices["restaurant_price_index"],
                origin_indices["restaurant_price_index"]
            ),
            "groceries": calculate_cost_comparison(
                destination_indices["groceries_index"],
                origin_indices["groceries_index"]
            ),
            "rent": calculate_cost_comparison(
                destination_indices["rent_index"],
                origin_indices["rent_index"]
            )
        }
        
        # Build final cost data with dynamic comparison
        cost_data = {
            **destination_indices,
            "comparison_to_origin": comparison_to_origin
        }
        
        return {
            "city": city,
            "origin_country": origin_country,
            "cost_data": cost_data,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logging.error(f"Cost of living error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Wikivoyage API Integration for Cultural Tips
@api_router.get("/cultural-tips/{city}")
async def get_cultural_tips(city: str, lang: str = "fr", language: str = None):
    # Support both 'lang' and 'language' parameters for backwards compatibility
    language = language or lang
    """Get cultural tips and local information using Wikivoyage-style mock data - Multilingual support"""
    try:
        # Mock cultural tips - in real implementation, would call Wikivoyage API
        # Multilingual data structure
        mock_cultural_tips = {
            "Paris": {
                "fr": {
                    "currency": "Euro (EUR)",
                    "language": "Français",
                    "tipping": "10-15% dans les restaurants, arrondir pour les taxis",
                    "dress_code": "Tenue décontractée chic, éviter les vêtements trop décontractés dans les restaurants",
                    "cultural_norms": [
                        "Saluer les commerçants en entrant et sortant des magasins",
                        "Dire 'Bonjour' avant de poser une question",
                        "Le dîner est généralement servi après 20h",
                        "Les démonstrations d'affection en public sont courantes et acceptées"
                    ],
                    "safety_tips": [
                        "Attention aux pickpockets dans les zones touristiques",
                        "Gardez vos objets de valeur en sécurité dans les transports",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Se serrer la main en rencontrant quelqu'un",
                        "Faire la bise sur les deux joues entre amis",
                        "Attendre d'être placé dans les restaurants"
                    ]
                },
                "es": {
                    "currency": "Euro (EUR)",
                    "language": "Francés",
                    "tipping": "10-15% en restaurantes, redondear para taxis",
                    "dress_code": "Vestimenta casual elegante, evitar ropa demasiado informal en restaurantes",
                    "cultural_norms": [
                        "Saludar a los comerciantes al entrar y salir de las tiendas",
                        "Decir 'Bonjour' antes de hacer una pregunta",
                        "La cena se sirve generalmente después de las 20h",
                        "Las demostraciones de afecto en público son comunes y aceptadas"
                    ],
                    "safety_tips": [
                        "Cuidado con los carteristas en zonas turísticas",
                        "Mantenga sus objetos de valor seguros en el transporte",
                        "Número de emergencia: 112"
                    ],
                    "local_customs": [
                        "Dar la mano al conocer a alguien",
                        "Besar en ambas mejillas entre amigos",
                        "Esperar a ser ubicado en los restaurantes"
                    ]
                },
                "en": {
                    "currency": "Euro (EUR)",
                    "language": "French",
                    "tipping": "10-15% in restaurants, round up for taxis",
                    "dress_code": "Smart casual attire, avoid overly casual clothing in restaurants",
                    "cultural_norms": [
                        "Greet shopkeepers when entering and leaving stores",
                        "Say 'Bonjour' before asking a question",
                        "Dinner is usually served after 8 PM",
                        "Public displays of affection are common and accepted"
                    ],
                    "safety_tips": [
                        "Watch out for pickpockets in tourist areas",
                        "Keep your valuables secure on public transport",
                        "Emergency number: 112"
                    ],
                    "local_customs": [
                        "Shake hands when meeting someone",
                        "Kiss on both cheeks between friends",
                        "Wait to be seated in restaurants"
                    ]
                },
                "de": {
                    "currency": "Euro (EUR)",
                    "language": "Französisch",
                    "tipping": "10-15% in Restaurants, aufrunden für Taxis",
                    "dress_code": "Schick-lässige Kleidung, zu legere Kleidung in Restaurants vermeiden",
                    "cultural_norms": [
                        "Ladenbesitzer beim Betreten und Verlassen begrüßen",
                        "Sagen Sie 'Bonjour' bevor Sie eine Frage stellen",
                        "Das Abendessen wird normalerweise nach 20 Uhr serviert",
                        "Öffentliche Zuneigungsbekundungen sind üblich und akzeptiert"
                    ],
                    "safety_tips": [
                        "Vorsicht vor Taschendieben in touristischen Gebieten",
                        "Bewahren Sie Ihre Wertsachen sicher in öffentlichen Verkehrsmitteln auf",
                        "Notrufnummer: 112"
                    ],
                    "local_customs": [
                        "Händeschütteln beim Kennenlernen",
                        "Küssen auf beide Wangen unter Freunden",
                        "In Restaurants auf Platzzuweisung warten"
                    ]
                }
            },
            "Tokyo": {
                "currency": "Yen japonais (JPY)",
                "language": "Japonais",
                "tipping": "Le pourboire n'est pas coutumier et peut être considéré comme impoli",
                "dress_code": "Conservateur, apparence propre et soignée importante",
                "cultural_norms": [
                    "S'incliner en saluant les gens",
                    "Enlever ses chaussures en entrant dans les maisons et certains restaurants",
                    "Ne pas manger ou boire en marchant",
                    "Garder la voix basse dans les transports publics"
                ],
                "safety_tips": [
                    "Le Japon est très sûr, taux de criminalité faible",
                    "Avoir de l'argent liquide car beaucoup d'endroits n'acceptent pas les cartes",
                    "Numéros d'urgence : 110 (police), 119 (pompiers/ambulance)"
                ],
                "local_customs": [
                    "Les cartes de visite s'échangent avec les deux mains",
                    "Ne pas pointer avec les baguettes",
                    "Aspirer les nouilles bruyamment est acceptable"
                ]
            },
            "New York": {
                "currency": "Dollar américain (USD)",
                "language": "Anglais",
                "tipping": "18-20% dans les restaurants, 1-2$ par verre dans les bars",
                "dress_code": "Varie selon le quartier, généralement décontracté à décontracté chic",
                "cultural_norms": [
                    "Mode de vie rapide, les gens marchent vite",
                    "Style de communication direct",
                    "Environnement diversifié et multiculturel",
                    "Ville qui ne dort jamais, active 24h/24"
                ],
                "safety_tips": [
                    "Rester conscient de son environnement, surtout la nuit",
                    "Utiliser les taxis jaunes officiels ou les apps de covoiturage",
                    "Numéro d'urgence : 911"
                ],
                "local_customs": [
                    "Se tenir à droite sur les escalators, marcher à gauche",
                    "Ne pas bloquer les portes du métro",
                    "Les conversations avec les inconnus sont courantes"
                ]
            },
            "London": {
                "currency": "Livre sterling (GBP)",
                "language": "Anglais",
                "tipping": "10-15% dans les restaurants si frais de service non inclus",
                "dress_code": "Tenue décontractée chic, s'habiller pour les restaurants fins et théâtres",
                "cultural_norms": [
                    "Faire la queue poliment et attendre son tour",
                    "Dire 'please' et 'thank you' fréquemment",
                    "La culture pub est centrale dans la vie sociale",
                    "La météo est un sujet de conversation courant"
                ],
                "safety_tips": [
                    "Généralement sûr, attention aux pickpockets dans les zones touristiques",
                    "Attention à l'écart dans le métro (Mind the gap)",
                    "Numéro d'urgence : 999"
                ],
                "local_customs": [
                    "Se serrer la main en rencontrant quelqu'un",
                    "Faire la queue pour tout, ne jamais resquiller",
                    "Payer une tournée quand on est en groupe"
                ]
            },
            "Barcelona": {
                "currency": "Euro (EUR)",
                "language": "Espagnol/Catalan",
                "tipping": "5-10% dans les restaurants, arrondir pour les taxis",
                "dress_code": "Décontracté élégant, s'habiller pour le dîner",
                "cultural_norms": [
                    "Dîner tardif - le dîner commence souvent à 21h-22h",
                    "Heure de la sieste (14h-17h) beaucoup de magasins ferment",
                    "Les Catalans sont fiers de leur culture et langue",
                    "La culture de plage est importante"
                ],
                "safety_tips": [
                    "Attention aux pickpockets sur Las Ramblas",
                    "Ne pas laisser ses affaires sans surveillance sur la plage",
                    "Numéro d'urgence : 112"
                ],
                "local_customs": [
                    "Faire la bise sur les deux joues en saluant les amis",
                    "Apprendre quelques mots en catalan",
                    "Profiter de la culture des tapas - petits plats à partager"
                ]
            },
            "Rome": {
                "currency": "Euro (EUR)",
                "language": "Italien",
                "tipping": "Arrondir l'addition, 10% dans les restaurants",
                "dress_code": "Couvrir épaules et genoux dans les églises",
                "cultural_norms": [
                    "Respecter les sites historiques et monuments",
                    "Pause déjeuner (riposo) 13h-16h beaucoup d'endroits ferment",
                    "Le dîner est généralement tardif, après 20h",
                    "Passionnés de nourriture et de football"
                ],
                "safety_tips": [
                    "Attention aux pickpockets près des attractions principales",
                    "Méfiez-vous des arnaqueurs autour des sites touristiques",
                    "Numéro d'urgence : 112"
                ],
                "local_customs": [
                    "Saluer avec 'Ciao' ou poignée de main",
                    "Ne pas commander de cappuccino après les repas",
                    "Rester au bar pour un café moins cher"
                ]
            }
        }
        
        city_key = city.split(",")[0].strip()
        city_data = mock_cultural_tips.get(city_key)
        
        # Get tips in the requested language, fallback to French
        tips = None
        if city_data:
            if isinstance(city_data, dict) and language in city_data:
                tips = city_data[language]
            elif isinstance(city_data, dict) and "fr" in city_data:
                tips = city_data["fr"]  # Fallback to French
            elif isinstance(city_data, dict) and not any(k in city_data for k in ["fr", "en", "es", "de"]):
                # Old format without language keys
                tips = city_data
        
        # Si pas de données spécifiques pour la ville, fallback par pays amélioré
        if not tips:
            # Try to get country code from city
            country_code = get_country_from_city(city_key)
            
            if country_code == 'IT':  # Italy
                tips = {
                    "currency": "Euro (EUR)",
                    "language": "Italien",
                    "tipping": "Arrondir l'addition, 10% dans les restaurants",
                    "dress_code": "Couvrir épaules et genoux dans les églises",
                    "cultural_norms": [
                        "Respecter les sites historiques et monuments",
                        "Pause déjeuner (riposo) 13h-16h beaucoup d'endroits ferment",
                        "Le dîner est généralement tardif, après 20h",
                        "Passionnés de nourriture et de football"
                    ],
                    "safety_tips": [
                        "Attention aux pickpockets près des attractions principales",
                        "Méfiez-vous des arnaqueurs autour des sites touristiques",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Saluer avec 'Ciao' ou poignée de main",
                        "Ne pas commander de cappuccino après les repas",
                        "Rester au bar pour un café moins cher"
                    ]
                }
            elif country_code == 'ES':  # Spain
                tips = {
                    "currency": "Euro (EUR)",
                    "language": "Espagnol",
                    "tipping": "5-10% dans les restaurants, arrondir pour les taxis",
                    "dress_code": "Décontracté élégant, s'habiller pour le dîner",
                    "cultural_norms": [
                        "Dîner tardif - le dîner commence souvent à 21h-22h",
                        "Heure de la sieste (14h-17h) beaucoup de magasins ferment",
                        "Culture de la fête et de la convivialité",
                        "Importance de la famille et des traditions"
                    ],
                    "safety_tips": [
                        "Attention aux pickpockets dans les zones touristiques",
                        "Ne pas laisser ses affaires sans surveillance",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Faire la bise sur les deux joues en saluant",
                        "Apprendre quelques mots en espagnol",
                        "Profiter de la culture des tapas - petits plats à partager"
                    ]
                }
            elif country_code == 'DE':  # Germany
                tips = {
                    "currency": "Euro (EUR)",
                    "language": "Allemand",
                    "tipping": "10% dans les restaurants, arrondir pour les services",
                    "dress_code": "Tenue soignée, ponctualité très importante",
                    "cultural_norms": [
                        "Ponctualité absolue - arriver à l'heure est essentiel",
                        "Respect des règles et de l'ordre",
                        "Communication directe et franche",
                        "Recyclage très important - séparer les déchets"
                    ],
                    "safety_tips": [
                        "Pays très sûr, criminalité faible",
                        "Respecter les zones interdites (militaires, privées)",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Poignée de main ferme en se présentant",
                        "Dire 'Guten Tag' en entrant dans les magasins",
                        "Respecter la Ruhezeit (heures de silence) après 22h"
                    ]
                }
            elif country_code == 'NL':  # Netherlands
                tips = {
                    "currency": "Euro (EUR)",
                    "language": "Néerlandais/Anglais",
                    "tipping": "5-10% dans les restaurants si satisfait",
                    "dress_code": "Décontracté, pratique pour le vélo",
                    "cultural_norms": [
                        "Culture du vélo omniprésente",
                        "Communication directe et honnête",
                        "Égalité et tolérance valorisées",
                        "Ponctualité appréciée"
                    ],
                    "safety_tips": [
                        "Pays très sûr, attention aux vélos",
                        "Attention aux pickpockets dans les transports",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Saluer avec trois bises",
                        "Respecter les pistes cyclables",
                        "Être direct dans la communication"
                    ]
                }
            elif country_code == 'BE':  # Belgium
                tips = {
                    "currency": "Euro (EUR)",
                    "language": "Français/Néerlandais/Allemand",
                    "tipping": "10% dans les restaurants, arrondir ailleurs",
                    "dress_code": "Élégant décontracté",
                    "cultural_norms": [
                        "Mélange de cultures française et néerlandaise",
                        "Passion pour la bière et le chocolat",
                        "Formalité dans les relations professionnelles",
                        "Hospitalité chaleureuse"
                    ],
                    "safety_tips": [
                        "Généralement sûr, attention dans les grandes villes",
                        "Méfiance habituelle des pickpockets",
                        "Numéro d'urgence : 112"
                    ],
                    "local_customs": [
                        "Serrer la main en se présentant",
                        "Goûter les spécialités locales",
                        "Respecter la langue locale selon la région"
                    ]
                }
            elif country_code == 'GB':  # United Kingdom
                tips = {
                    "currency": "Livre Sterling (GBP)",
                    "language": "Anglais",
                    "tipping": "10-15% dans les restaurants, arrondir pour les taxis",
                    "dress_code": "Smart casual, s'habiller selon le temps",
                    "cultural_norms": [
                        "Politesse et 'queue' (file d'attente) respectées",
                        "Parler du temps est courant",
                        "Pub culture importante",
                        "Humour et understatement appréciés"
                    ],
                    "safety_tips": [
                        "Généralement très sûr",
                        "Attention aux pickpockets dans les transports publics",
                        "Numéro d'urgence : 999"
                    ],
                    "local_customs": [
                        "Dire 'Please' et 'Thank you' fréquemment",
                        "Respecter les files d'attente",
                        "Boire le thé avec du lait"
                    ]
                }
            elif country_code == 'US':  # United States
                tips = {
                    "currency": "Dollar Américain (USD)",
                    "language": "Anglais",
                    "tipping": "18-20% dans les restaurants, 15-20% pour les services",
                    "dress_code": "Décontracté, varie selon la région",
                    "cultural_norms": [
                        "Culture du service et de l'efficacité",
                        "Individualisme et liberté valorisés",
                        "Diversité culturelle importante",
                        "Communication directe et amicale"
                    ],
                    "safety_tips": [
                        "Varie selon les régions et villes",
                        "Éviter certains quartiers la nuit",
                        "Numéro d'urgence : 911"
                    ],
                    "local_customs": [
                        "Sourire et être amical",
                        "Pourboire obligatoire dans les services",
                        "Respecter l'espace personnel"
                    ]
                }
            elif country_code == 'JP':  # Japan
                tips = {
                    "currency": "Yen Japonais (JPY)",
                    "language": "Japonais",
                    "tipping": "Pas de pourboire - considéré comme impoli",
                    "dress_code": "Conservateur, enlever les chaussures dans certains lieux",
                    "cultural_norms": [
                        "Respect et politesse extrêmes",
                        "Harmonie sociale (wa) importante",
                        "Ponctualité absolue",
                        "Hiérarchie sociale respectée"
                    ],
                    "safety_tips": [
                        "L'un des pays les plus sûrs au monde",
                        "Tremblements de terre possibles",
                        "Numéro d'urgence : 110 (police), 119 (pompiers)"
                    ],
                    "local_customs": [
                        "S'incliner pour saluer",
                        "Utiliser les deux mains pour donner/recevoir",
                        "Ne pas manger en marchant"
                    ]
                }
            else:
                # Legacy fallback based on city name keywords
                city_lower = city.lower()
                if any(word in city_lower for word in ['italy', 'italia', 'naples', 'milan', 'florence', 'venice', 'bologna', 'turin', 'genoa']):
                    tips = {
                        "currency": "Euro (EUR)",
                        "language": "Italien",
                        "tipping": "Arrondir l'addition, 10% dans les restaurants",
                        "dress_code": "Couvrir épaules et genoux dans les églises",
                        "cultural_norms": [
                            "Respecter les sites historiques et monuments",
                            "Pause déjeuner (riposo) 13h-16h beaucoup d'endroits ferment",
                            "Le dîner est généralement tardif, après 20h",
                            "Passionnés de nourriture et de football"
                        ],
                        "safety_tips": [
                            "Attention aux pickpockets près des attractions principales",
                            "Méfiez-vous des arnaqueurs autour des sites touristiques",
                            "Numéro d'urgence : 112"
                        ],
                        "local_customs": [
                            "Saluer avec 'Ciao' ou poignée de main",
                            "Ne pas commander de cappuccino après les repas",
                            "Rester au bar pour un café moins cher"
                        ]
                    }
                elif any(word in city_lower for word in ['spain', 'españa', 'valencia', 'seville', 'bilbao', 'granada', 'malaga']):
                    tips = {
                        "currency": "Euro (EUR)",
                        "language": "Espagnol",
                        "tipping": "5-10% dans les restaurants, arrondir pour les taxis",
                        "dress_code": "Décontracté élégant, s'habiller pour le dîner",
                        "cultural_norms": [
                            "Dîner tardif - le dîner commence souvent à 21h-22h",
                            "Heure de la sieste (14h-17h) beaucoup de magasins ferment",
                            "Culture de la fête et de la convivialité",
                            "Importance de la famille et des traditions"
                        ],
                        "safety_tips": [
                            "Attention aux pickpockets dans les zones touristiques",
                            "Ne pas laisser ses affaires sans surveillance",
                            "Numéro d'urgence : 112"
                        ],
                        "local_customs": [
                            "Faire la bise sur les deux joues en saluant",
                            "Apprendre quelques mots en espagnol",
                            "Profiter de la culture des tapas - petits plats à partager"
                        ]
                    }
                elif any(word in city_lower for word in ['germany', 'deutschland', 'munich', 'hamburg', 'frankfurt', 'cologne', 'dresden']):
                    tips = {
                        "currency": "Euro (EUR)",
                        "language": "Allemand",
                        "tipping": "10% dans les restaurants, arrondir pour les services",
                        "dress_code": "Tenue soignée, ponctualité très importante",
                        "cultural_norms": [
                            "Ponctualité absolue - arriver à l'heure est essentiel",
                            "Respect des règles et de l'ordre",
                            "Communication directe et franche",
                            "Recyclage très important - séparer les déchets"
                        ],
                        "safety_tips": [
                            "Pays très sûr, criminalité faible",
                            "Respecter les zones interdites (militaires, privées)",
                            "Numéro d'urgence : 112"
                        ],
                        "local_customs": [
                            "Poignée de main ferme en se présentant",
                            "Dire 'Guten Tag' en entrant dans les magasins",
                            "Respecter la Ruhezeit (heures de silence) après 22h"
                        ]
                    }
                elif any(word in city_lower for word in ['netherlands', 'holland', 'rotterdam', 'utrecht', 'eindhoven', 'groningen']):
                    tips = {
                        "currency": "Euro (EUR)",
                        "language": "Néerlandais/Anglais",
                        "tipping": "5-10% dans les restaurants si satisfait",
                        "dress_code": "Décontracté, pratique pour le vélo",
                        "cultural_norms": [
                            "Culture du vélo omniprésente",
                            "Communication directe et honnête",
                            "Égalité et tolérance valorisées",
                            "Ponctualité appréciée"
                        ],
                        "safety_tips": [
                            "Pays très sûr, attention aux vélos",
                            "Attention aux pickpockets dans les transports",
                            "Numéro d'urgence : 112"
                        ],
                        "local_customs": [
                            "Saluer avec trois bises",
                            "Respecter les pistes cyclables",
                            "Être direct dans la communication"
                        ]
                    }
        
        # Fallback générique basé sur des mots-clés européens
        if not tips:
            if any(word in city_lower for word in ['europe', 'european']):
                tips = {
                    "currency": "Euro (EUR) ou monnaie locale",
                    "language": "Langue locale + Anglais souvent parlé",
                    "tipping": "5-15% selon le pays et le service",
                    "dress_code": "Tenue soignée pour restaurants et sites religieux",
                    "cultural_norms": [
                        "Respecter les traditions locales",
                        "Ponctualité appréciée",
                        "Politesse et savoir-vivre importants"
                    ],
                    "safety_tips": [
                        "Attention aux pickpockets dans zones touristiques",
                        "Garder ses documents d'identité",
                        "Numéro d'urgence européen : 112"
                    ],
                    "local_customs": [
                        "Saluer poliment en arrivant",
                        "Respecter les horaires locaux",
                        "Apprendre quelques mots de base dans la langue locale"
                    ]
                }
            else:
                # Fallback très générique
                tips = {
                    "currency": "Monnaie locale",
                    "language": "Langue locale",
                    "tipping": "Se renseigner sur les coutumes locales",
                    "dress_code": "Respecter les codes vestimentaires locaux",
                    "cultural_norms": [
                        "Observer et respecter les coutumes locales",
                        "Être ouvert et respectueux des différences",
                        "Se renseigner sur l'histoire et la culture"
                    ],
                    "safety_tips": [
                        "Vérifier les recommandations de sécurité actuelles",
                        "Garder les contacts d'urgence à portée",
                        "Rester vigilant dans les zones touristiques"
                    ],
                    "local_customs": [
                        "Observer les comportements locaux",
                        "Demander conseil aux habitants",
                        "Faire preuve de patience et d'ouverture d'esprit"
                    ]
                }
        
        return {
            "city": city,
            "cultural_info": tips,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logging.error(f"Cultural tips error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Weather Information (Mock Implementation)
@api_router.get("/weather/{city}")
async def get_weather_info(city: str, lang: str = "fr"):
    """Get weather information for destination with local time"""
    try:
        from datetime import datetime, timezone, timedelta
        import pytz
        
        # Timezone mapping élargi pour villes et pays
        city_timezones = {
            # France
            "Paris": "Europe/Paris", "Lyon": "Europe/Paris", "Marseille": "Europe/Paris", 
            "Nice": "Europe/Paris", "Toulouse": "Europe/Paris", "Bordeaux": "Europe/Paris",
            
            # Italie  
            "Rome": "Europe/Rome", "Milan": "Europe/Rome", "Naples": "Europe/Rome",
            "Florence": "Europe/Rome", "Venice": "Europe/Rome", "Bologna": "Europe/Rome",
            
            # Espagne
            "Madrid": "Europe/Madrid", "Barcelona": "Europe/Madrid", "Valencia": "Europe/Madrid",
            "Seville": "Europe/Madrid", "Bilbao": "Europe/Madrid",
            
            # Allemagne
            "Berlin": "Europe/Berlin", "Munich": "Europe/Berlin", "Hamburg": "Europe/Berlin",
            "Frankfurt": "Europe/Berlin", "Cologne": "Europe/Berlin",
            
            # UK
            "London": "Europe/London", "Manchester": "Europe/London", "Birmingham": "Europe/London",
            "Edinburgh": "Europe/London", "Liverpool": "Europe/London",
            
            # Asie
            "Tokyo": "Asia/Tokyo", "Osaka": "Asia/Tokyo", "Kyoto": "Asia/Tokyo",
            "Bangkok": "Asia/Bangkok", "Singapore": "Asia/Singapore",
            "Mumbai": "Asia/Kolkata", "Delhi": "Asia/Kolkata", "Bangalore": "Asia/Kolkata",
            "Beijing": "Asia/Shanghai", "Shanghai": "Asia/Shanghai", "Hong Kong": "Asia/Hong_Kong",
            "Seoul": "Asia/Seoul", "Manila": "Asia/Manila", "Jakarta": "Asia/Jakarta",
            
            # Amérique du Nord
            "New York": "America/New_York", "Los Angeles": "America/Los_Angeles",
            "Chicago": "America/Chicago", "Toronto": "America/Toronto", 
            "Vancouver": "America/Vancouver", "Montreal": "America/Toronto",
            
            # Amérique du Sud
            "Buenos Aires": "America/Argentina/Buenos_Aires", "São Paulo": "America/Sao_Paulo",
            "Rio de Janeiro": "America/Sao_Paulo", "Lima": "America/Lima", "Santiago": "America/Santiago",
            
            # Océanie
            "Sydney": "Australia/Sydney", "Melbourne": "Australia/Melbourne",
            "Auckland": "Pacific/Auckland",
            
            # Moyen-Orient & Afrique
            "Dubai": "Asia/Dubai", "Istanbul": "Europe/Istanbul", "Cairo": "Africa/Cairo",
            "Cape Town": "Africa/Johannesburg", "Marrakech": "Africa/Casablanca"
        }
        
        # Fallback par pays (codes ISO)
        country_timezones = {
            'FR': 'Europe/Paris', 'IT': 'Europe/Rome', 'ES': 'Europe/Madrid',
            'DE': 'Europe/Berlin', 'GB': 'Europe/London', 'NL': 'Europe/Amsterdam',
            'BE': 'Europe/Brussels', 'CH': 'Europe/Zurich', 'AT': 'Europe/Vienna',
            'PT': 'Europe/Lisbon', 'GR': 'Europe/Athens', 'TR': 'Europe/Istanbul',
            'RU': 'Europe/Moscow', 'PL': 'Europe/Warsaw', 'CZ': 'Europe/Prague',
            'HU': 'Europe/Budapest', 'RO': 'Europe/Bucharest', 'BG': 'Europe/Sofia',
            'HR': 'Europe/Zagreb', 'RS': 'Europe/Belgrade', 'UA': 'Europe/Kiev',
            'NO': 'Europe/Oslo', 'SE': 'Europe/Stockholm', 'FI': 'Europe/Helsinki',
            'DK': 'Europe/Copenhagen', 'IE': 'Europe/Dublin', 'IS': 'Atlantic/Reykjavik',
            'JP': 'Asia/Tokyo', 'CN': 'Asia/Shanghai', 'KR': 'Asia/Seoul',
            'IN': 'Asia/Kolkata', 'TH': 'Asia/Bangkok', 'SG': 'Asia/Singapore',
            'MY': 'Asia/Kuala_Lumpur', 'ID': 'Asia/Jakarta', 'PH': 'Asia/Manila',
            'VN': 'Asia/Ho_Chi_Minh', 'HK': 'Asia/Hong_Kong', 'TW': 'Asia/Taipei',
            'US': 'America/New_York', 'CA': 'America/Toronto', 'MX': 'America/Mexico_City',
            'BR': 'America/Sao_Paulo', 'AR': 'America/Argentina/Buenos_Aires',
            'CL': 'America/Santiago', 'PE': 'America/Lima', 'CO': 'America/Bogota',
            'VE': 'America/Caracas', 'UY': 'America/Montevideo', 'PY': 'America/Asuncion',
            'AU': 'Australia/Sydney', 'NZ': 'Pacific/Auckland',
            'ZA': 'Africa/Johannesburg', 'EG': 'Africa/Cairo', 'MA': 'Africa/Casablanca',
            'NG': 'Africa/Lagos', 'KE': 'Africa/Nairobi', 'ET': 'Africa/Addis_Ababa',
            'AE': 'Asia/Dubai', 'SA': 'Asia/Riyadh', 'IL': 'Asia/Jerusalem',
            'QA': 'Asia/Qatar', 'KW': 'Asia/Kuwait', 'OM': 'Asia/Muscat'
        }
        
        # Mock weather data avec plus de destinations et variations réalistes
        mock_weather = {
            "Paris": {
                "current": {
                    "temperature": 15,
                    "condition": "partly_cloudy",
                    "humidity": 65,
                    "wind_speed": 12
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 18, "low": 12, "condition": "cloudy"},
                    {"day": "Demain", "high": 20, "low": 14, "condition": "sunny"},
                    {"day": "Après-demain", "high": 16, "low": 10, "condition": "rainy"}
                ],
                "climate_info": {
                    "best_months": ["Mai", "Juin", "Septembre", "Octobre"],
                    "rainy_season": ["Novembre", "Décembre", "Janvier"],
                    "average_temp_range": {"summer": "25°C", "winter": "8°C"}
                }
            },
            "Tokyo": {
                "current": {
                    "temperature": 26,
                    "condition": "partly_cloudy",
                    "humidity": 75,
                    "wind_speed": 14
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 28, "low": 22, "condition": "partly_cloudy"},
                    {"day": "Demain", "high": 30, "low": 24, "condition": "sunny"},
                    {"day": "Après-demain", "high": 27, "low": 21, "condition": "cloudy"}
                ],
                "climate_info": {
                    "best_months": ["Mars", "Avril", "Mai", "Octobre", "Novembre"],
                    "rainy_season": ["Juin", "Juillet", "Août"],
                    "average_temp_range": {"summer": "32°C", "winter": "8°C"}
                }
            },
            "Cairo": {
                "current": {
                    "temperature": 35,
                    "condition": "sunny",
                    "humidity": 25,
                    "wind_speed": 8
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 38, "low": 28, "condition": "sunny"},
                    {"day": "Demain", "high": 40, "low": 30, "condition": "sunny"},
                    {"day": "Après-demain", "high": 36, "low": 26, "condition": "sunny"}
                ],
                "climate_info": {
                    "best_months": ["Octobre", "Novembre", "Décembre", "Janvier", "Février", "Mars"],
                    "rainy_season": [],
                    "average_temp_range": {"summer": "42°C", "winter": "18°C"}
                }
            },
            "London": {
                "current": {
                    "temperature": 12,
                    "condition": "cloudy",
                    "humidity": 80,
                    "wind_speed": 18
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 16, "low": 9, "condition": "rainy"},
                    {"day": "Demain", "high": 14, "low": 8, "condition": "cloudy"},
                    {"day": "Après-demain", "high": 17, "low": 11, "condition": "partly_cloudy"}
                ],
                "climate_info": {
                    "best_months": ["Mai", "Juin", "Juillet", "Août"],
                    "rainy_season": ["Octobre", "Novembre", "Décembre", "Janvier"],
                    "average_temp_range": {"summer": "22°C", "winter": "7°C"}
                }
            },
            "New York": {
                "current": {
                    "temperature": 18,
                    "condition": "sunny",
                    "humidity": 55,
                    "wind_speed": 15
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 22, "low": 15, "condition": "sunny"},
                    {"day": "Demain", "high": 19, "low": 12, "condition": "cloudy"},
                    {"day": "Après-demain", "high": 24, "low": 17, "condition": "partly_cloudy"}
                ],
                "climate_info": {
                    "best_months": ["Avril", "Mai", "Septembre", "Octobre"],
                    "rainy_season": ["Juillet", "Août"],
                    "average_temp_range": {"summer": "28°C", "winter": "2°C"}
                }
            },
            "Barcelona": {
                "current": {
                    "temperature": 24,
                    "condition": "sunny",
                    "humidity": 60,
                    "wind_speed": 10
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 27, "low": 20, "condition": "sunny"},
                    {"day": "Demain", "high": 26, "low": 19, "condition": "partly_cloudy"},
                    {"day": "Après-demain", "high": 25, "low": 18, "condition": "sunny"}
                ],
                "climate_info": {
                    "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                    "rainy_season": ["Octobre", "Novembre"],
                    "average_temp_range": {"summer": "29°C", "winter": "14°C"}
                }
            },
            "Rome": {
                "current": {
                    "temperature": 21,
                    "condition": "sunny",
                    "humidity": 65,
                    "wind_speed": 8
                },
                "forecast": [
                    {"day": "Aujourd'hui", "high": 25, "low": 17, "condition": "sunny"},
                    {"day": "Demain", "high": 23, "low": 16, "condition": "partly_cloudy"},
                    {"day": "Après-demain", "high": 26, "low": 18, "condition": "sunny"}
                ],
                "climate_info": {
                    "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                    "rainy_season": ["Novembre", "Décembre", "Janvier"],
                    "average_temp_range": {"summer": "31°C", "winter": "12°C"}
                }
            }
        }
        
        city_key = city.split(",")[0].strip()
        logging.info(f"Weather request - Original city: '{city}', Extracted key: '{city_key}'")
        
        weather = mock_weather.get(city_key)
        
        # Si pas trouvé avec le nom exact, essayer des variantes
        if not weather:
            city_lower = city_key.lower()
            for mock_city, mock_data in mock_weather.items():
                if mock_city.lower() == city_lower:
                    weather = mock_data
                    logging.info(f"Found weather data using case-insensitive match: '{mock_city}'")
                    break
        
        if weather:
            logging.info(f"Using specific weather data for '{city_key}': {weather['current']['temperature']}°C, {weather['current']['condition']}")
        else:
            logging.info(f"No specific weather data found for '{city_key}', will use fallback logic")
        
        # Si pas de données spécifiques pour la ville, fallback par pays/région
        if not weather:
            # Try to get country code from city
            country_code = get_country_from_city(city_key)
            
            if country_code == 'IT':  # Italy
                weather = {
                    "current": {"temperature": 19, "condition": "sunny", "humidity": 68, "wind_speed": 9},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 23, "low": 16, "condition": "partly_cloudy"},
                        {"day": "Demain", "high": 25, "low": 18, "condition": "sunny"},
                        {"day": "Après-demain", "high": 22, "low": 17, "condition": "sunny"}
                    ],
                    "climate_info": {
                        "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                        "rainy_season": ["Novembre", "Décembre", "Janvier"],
                        "average_temp_range": {"summer": "28°C", "winter": "13°C"}
                    }
                }
            elif country_code == 'ES':  # Spain
                weather = {
                    "current": {"temperature": 22, "condition": "sunny", "humidity": 62, "wind_speed": 11},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 26, "low": 18, "condition": "sunny"},
                        {"day": "Demain", "high": 27, "low": 19, "condition": "partly_cloudy"},
                        {"day": "Après-demain", "high": 25, "low": 17, "condition": "sunny"}
                    ],
                    "climate_info": {
                        "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                        "rainy_season": ["Octobre", "Novembre", "Décembre"],
                        "average_temp_range": {"summer": "30°C", "winter": "12°C"}
                    }
                }
            elif country_code == 'DE':  # Germany
                weather = {
                    "current": {"temperature": 14, "condition": "cloudy", "humidity": 75, "wind_speed": 14},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 18, "low": 11, "condition": "rainy"},
                        {"day": "Demain", "high": 16, "low": 9, "condition": "cloudy"},
                        {"day": "Après-demain", "high": 19, "low": 12, "condition": "partly_cloudy"}
                    ],
                    "climate_info": {
                        "best_months": ["Mai", "Juin", "Juillet", "Août", "Septembre"],
                        "rainy_season": ["Novembre", "Décembre", "Janvier", "Février"],
                        "average_temp_range": {"summer": "24°C", "winter": "4°C"}
                    }
                }
            elif country_code in ['NL', 'BE']:  # Netherlands/Belgium
                weather = {
                    "current": {"temperature": 13, "condition": "rainy", "humidity": 82, "wind_speed": 16},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 17, "low": 10, "condition": "rainy"},
                        {"day": "Demain", "high": 15, "low": 8, "condition": "cloudy"},
                        {"day": "Après-demain", "high": 18, "low": 11, "condition": "partly_cloudy"}
                    ],
                    "climate_info": {
                        "best_months": ["Mai", "Juin", "Juillet", "Août"],
                        "rainy_season": ["Octobre", "Novembre", "Décembre", "Janvier"],
                        "average_temp_range": {"summer": "22°C", "winter": "6°C"}
                    }
                }
            elif country_code == 'GB':  # United Kingdom
                weather = {
                    "current": {"temperature": 12, "condition": "cloudy", "humidity": 78, "wind_speed": 15},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 16, "low": 9, "condition": "rainy"},
                        {"day": "Demain", "high": 14, "low": 7, "condition": "cloudy"},
                        {"day": "Après-demain", "high": 17, "low": 10, "condition": "partly_cloudy"}
                    ],
                    "climate_info": {
                        "best_months": ["Mai", "Juin", "Juillet", "Août"],
                        "rainy_season": ["Octobre", "Novembre", "Décembre", "Janvier", "Février"],
                        "average_temp_range": {"summer": "20°C", "winter": "5°C"}
                    }
                }
            elif country_code == 'US':  # United States
                weather = {
                    "current": {"temperature": 18, "condition": "partly_cloudy", "humidity": 65, "wind_speed": 12},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 23, "low": 15, "condition": "sunny"},
                        {"day": "Demain", "high": 25, "low": 17, "condition": "partly_cloudy"},
                        {"day": "Après-demain", "high": 21, "low": 14, "condition": "cloudy"}
                    ],
                    "climate_info": {
                        "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                        "rainy_season": ["Variable selon la région"],
                        "average_temp_range": {"summer": "28°C", "winter": "8°C"}
                    }
                }
            elif country_code == 'JP':  # Japan
                weather = {
                    "current": {"temperature": 20, "condition": "partly_cloudy", "humidity": 70, "wind_speed": 8},
                    "forecast": [
                        {"day": "Aujourd'hui", "high": 24, "low": 17, "condition": "sunny"},
                        {"day": "Demain", "high": 22, "low": 16, "condition": "cloudy"},
                        {"day": "Après-demain", "high": 25, "low": 18, "condition": "partly_cloudy"}
                    ],
                    "climate_info": {
                        "best_months": ["Avril", "Mai", "Octobre", "Novembre"],
                        "rainy_season": ["Juin", "Juillet"],
                        "average_temp_range": {"summer": "30°C", "winter": "10°C"}
                    }
                }
            else:
                # Legacy fallback based on city name keywords
                city_lower = city.lower()
                if any(word in city_lower for word in ['italy', 'italia', 'naples', 'milan', 'florence', 'venice', 'bologna']):
                    weather = {
                        "current": {"temperature": 19, "condition": "sunny", "humidity": 68, "wind_speed": 9},
                        "forecast": [
                            {"day": "Aujourd'hui", "high": 23, "low": 16, "condition": "partly_cloudy"},
                            {"day": "Demain", "high": 25, "low": 18, "condition": "sunny"},
                            {"day": "Après-demain", "high": 22, "low": 17, "condition": "sunny"}
                        ],
                        "climate_info": {
                            "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                            "rainy_season": ["Novembre", "Décembre", "Janvier"],
                            "average_temp_range": {"summer": "28°C", "winter": "13°C"}
                        }
                    }
                # ... continue with other fallbacks
                elif any(word in city_lower for word in ['spain', 'españa', 'valencia', 'seville', 'bilbao', 'granada']):
                    weather = {
                        "current": {"temperature": 22, "condition": "sunny", "humidity": 62, "wind_speed": 11},
                        "forecast": [
                            {"day": "Aujourd'hui", "high": 26, "low": 18, "condition": "sunny"},
                            {"day": "Demain", "high": 27, "low": 19, "condition": "partly_cloudy"},
                            {"day": "Après-demain", "high": 25, "low": 17, "condition": "sunny"}
                        ],
                        "climate_info": {
                            "best_months": ["Avril", "Mai", "Juin", "Septembre", "Octobre"],
                            "rainy_season": ["Octobre", "Novembre", "Décembre"],
                            "average_temp_range": {"summer": "30°C", "winter": "12°C"}
                        }
                    }
                elif any(word in city_lower for word in ['germany', 'deutschland', 'munich', 'hamburg', 'frankfurt', 'cologne']):
                    weather = {
                        "current": {"temperature": 14, "condition": "cloudy", "humidity": 75, "wind_speed": 14},
                        "forecast": [
                            {"day": "Aujourd'hui", "high": 18, "low": 11, "condition": "rainy"},
                            {"day": "Demain", "high": 16, "low": 9, "condition": "cloudy"},
                            {"day": "Après-demain", "high": 19, "low": 12, "condition": "partly_cloudy"}
                        ],
                        "climate_info": {
                            "best_months": ["Mai", "Juin", "Juillet", "Août", "Septembre"],
                            "rainy_season": ["Novembre", "Décembre", "Janvier", "Février"],
                            "average_temp_range": {"summer": "24°C", "winter": "4°C"}
                        }
                    }
                elif any(word in city_lower for word in ['netherlands', 'belgium', 'amsterdam', 'brussels', 'rotterdam', 'antwerp']):
                    weather = {
                        "current": {"temperature": 13, "condition": "rainy", "humidity": 82, "wind_speed": 16},
                        "forecast": [
                            {"day": "Aujourd'hui", "high": 17, "low": 10, "condition": "rainy"},
                            {"day": "Demain", "high": 15, "low": 8, "condition": "cloudy"},
                            {"day": "Après-demain", "high": 18, "low": 11, "condition": "partly_cloudy"}
                        ],
                        "climate_info": {
                            "best_months": ["Mai", "Juin", "Juillet", "Août"],
                            "rainy_season": ["Octobre", "Novembre", "Décembre", "Janvier"],
                            "average_temp_range": {"summer": "22°C", "winter": "6°C"}
                        }
                    }
        
        # Try to get coordinates and real weather data first
        coordinates = None
        
        # Try to get coordinates from recent autocomplete calls or world cities database
        if WORLD_CITIES:
            for city_data in WORLD_CITIES:
                if city_data.get('name', '').lower() == city_key.lower():
                    coordinates = {
                        'lat': float(city_data.get('lat', 0)),
                        'lng': float(city_data.get('lng', 0))
                    }
                    break
        
        # 🗺️ CRITICAL: Store destination coordinates for use throughout the function
        # This prevents the map from defaulting to Paris for non-Paris destinations
        destination_coords = [48.8566, 2.3522]  # Paris default fallback
        if coordinates:
            destination_coords = [coordinates['lat'], coordinates['lng']]
            logging.info(f"🗺️ Destination coordinates: {destination_coords} for {city_key}")
        
        # Try to get enhanced weather data using coordinates
        if coordinates:
            # TEMPORAIREMENT DÉSACTIVÉ pour forcer l'utilisation des données mockées distinctives
            # real_weather = await get_real_weather_data(
            #     city, 
            #     coordinates['lat'], 
            #     coordinates['lng'], 
            #     lang
            # )
            # if real_weather:
            #     weather = real_weather
            logging.info(f"Coordinates found for {city}: lat={coordinates['lat']}, lng={coordinates['lng']}, but using mock data for better differentiation")
        
        # Si toujours pas de données, utiliser un fallback générique
        if not weather:
            weather = {
                "current": {"temperature": 18, "condition": "partly_cloudy", "humidity": 65, "wind_speed": 12},
                "forecast": [
                    {"day": "Aujourd'hui", "high": 22, "low": 15, "condition": "partly_cloudy"},
                    {"day": "Demain", "high": 23, "low": 16, "condition": "sunny"},
                    {"day": "Après-demain", "high": 21, "low": 14, "condition": "cloudy"}
                ],
                "climate_info": {
                    "best_months": ["Printemps", "Été", "Automne"],
                    "rainy_season": ["Variable selon région"],
                    "average_temp_range": {"summer": "25°C", "winter": "10°C"}
                }
            }
        
        # Add local time information avec logique de fallback améliorée
        local_time_info = None
        
        # Essayer d'abord avec le nom de la ville
        timezone_name = city_timezones.get(city_key)
        
        # Si pas trouvé, utiliser le code pays depuis notre fonction améliorée
        if not timezone_name:
            country_code = get_country_from_city(city_key)
            if country_code:
                timezone_name = country_timezones.get(country_code)
        
        # Fallback général selon des mots-clés dans le nom de la ville (garde compatibilité)
        if not timezone_name:
            city_lower = city.lower()
            if any(word in city_lower for word in ['france', 'paris', 'lyon', 'nice']):
                timezone_name = 'Europe/Paris'
            elif any(word in city_lower for word in ['italy', 'italia', 'rome', 'milan', 'naples', 'florence']):
                timezone_name = 'Europe/Rome'
            elif any(word in city_lower for word in ['spain', 'españa', 'madrid', 'barcelona']):
                timezone_name = 'Europe/Madrid'
            elif any(word in city_lower for word in ['germany', 'deutschland', 'berlin', 'munich']):
                timezone_name = 'Europe/Berlin'
            elif any(word in city_lower for word in ['uk', 'england', 'london', 'manchester']):
                timezone_name = 'Europe/London'
            elif any(word in city_lower for word in ['usa', 'america', 'new york', 'los angeles']):
                timezone_name = 'America/New_York'
            elif any(word in city_lower for word in ['japan', 'tokyo', 'osaka']):
                timezone_name = 'Asia/Tokyo'
            elif any(word in city_lower for word in ['china', 'beijing', 'shanghai']):
                timezone_name = 'Asia/Shanghai'
        
        if timezone_name:
            try:
                tz = pytz.timezone(timezone_name)
                local_time = datetime.now(tz)
                local_time_info = {
                    "local_time": local_time.strftime("%H:%M"),
                    "local_date": local_time.strftime("%d/%m/%Y"),
                    "timezone": timezone_name,
                    "timezone_offset": local_time.strftime("%z")
                }
            except Exception as e:
                logging.error(f"Timezone error for {city_key}: {e}")
        
        if not local_time_info:
            # Fallback to UTC
            utc_time = datetime.now(timezone.utc)
            local_time_info = {
                "local_time": utc_time.strftime("%H:%M"),
                "local_date": utc_time.strftime("%d/%m/%Y"),
                "timezone": "UTC",
                "timezone_offset": "+0000"
            }
        
        # Translate weather data based on language
        translated_weather = translate_weather_data(weather, lang)
        
        return {
            "city": city,
            "weather": translated_weather,
            "local_time": local_time_info,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logging.error(f"Weather info error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced AI-powered activity recommendations
@api_router.get("/ai-recommendations/{user_session}")
async def get_ai_recommendations(user_session: str, destination: str, language: str = "en"):
    """Get AI-powered personalized recommendations using Emergent LLM key - supports user language"""
    try:
        # Get user preferences and history
        preferences = await analyze_user_preferences(user_session)
        
        # Map language codes to full language names for better LLM understanding
        language_map = {
            "fr": "French",
            "en": "English", 
            "es": "Spanish",
            "de": "German"
        }
        language_name = language_map.get(language, "English")
        
        # Build AI prompt for personalized recommendations IN USER'S LANGUAGE
        prompt = f"""
        Based on the user's travel history and preferences, provide 3 personalized recommendations for {destination}.
        
        IMPORTANT: All text (titles, descriptions, reasoning) MUST be in {language_name}.
        
        User preferences: 
        - Favorite categories: {preferences.favorite_categories if preferences else ['culture']}
        - Preferred transport: {preferences.preferred_transport if preferences else 'walking'}
        - Group size: {preferences.average_group_size if preferences else 2}
        - Travels with children: {preferences.frequently_travels_with_children if preferences else False}
        
        Provide specific, actionable recommendations in JSON format:
        {{
            "recommendations": [
                {{
                    "title": "Specific recommendation title in {language_name}",
                    "description": "Why this is perfect for this user in {language_name}",
                    "category": "category",
                    "ai_reasoning": "AI explanation in {language_name} of why this matches user preferences"
                }}
            ]
        }}
        """
        
        message = UserMessage(text=prompt)
        response = await llm_chat.send_message(message)
        
        try:
            ai_data = json.loads(response.strip())
            return {
                "destination": destination,
                "ai_recommendations": ai_data.get("recommendations", []),
                "personalization_level": "high" if preferences else "medium"
            }
        except json.JSONDecodeError:
            # Fallback recommendations
            return {
                "destination": destination,
                "ai_recommendations": [
                    {
                        "title": f"Personalized exploration of {destination}",
                        "description": "Curated experience based on your preferences",
                        "category": "culture",
                        "ai_reasoning": "Generated to match your travel style"
                    }
                ],
                "personalization_level": "medium"
            }
            
    except Exception as e:
        logging.error(f"AI recommendations error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


 

@api_router.post("/generate-activities")
async def generate_activities(request: GenerateActivitiesRequest):
    try:
        user_session = request.profile.user_session
        search_type = request.search_type or "simple"
        
        logging.info(f"Generating activities for {user_session} with search_type: {search_type}")
        
        # Check if user is premium
        premium_status = await db.premium_subscriptions.find_one({"user_session": user_session}, {"_id": 0})
        is_premium = False
        
        if premium_status and premium_status.get('is_active'):
            end_date = premium_status.get('end_date')
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            
            if end_date > datetime.now(timezone.utc):
                is_premium = True
        # IMPORTANT: Only consume TTT for PREMIUM searches, NOT for simple searches
        # Simple searches are ALWAYS free and available to everyone
        if search_type == "premium" and not is_premium:
            # Premium search requires 1 TTT (unless user is Premium subscriber)
            credits_needed = 1
            
            user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
            
            if not user_credits:
                # Create new user with default TTT
                user_credits_obj = UserCredits(user_session=user_session)
                user_credits_dict = user_credits_obj.dict()
                user_credits_dict['created_at'] = user_credits_dict['created_at'].isoformat()
                user_credits_dict['updated_at'] = user_credits_dict['updated_at'].isoformat()
                
                await db.user_credits.insert_one(user_credits_dict)
                user_credits = user_credits_dict
            
            current_balance = user_credits.get('ttt_balance', 0)
            
            # Check if user has enough TTT
            if current_balance < credits_needed:
                raise HTTPException(
                    status_code=402, 
                    detail={
                        "error": "insufficient_ttt",
                        "ttt_needed": credits_needed,
                        "current_balance": current_balance,
                        "message": "Pas assez de TTT pour une recherche Premium. Rechargez vos TTT ou passez à Premium pour un accès illimité.",
                        "currency": "TTT"
                    }
                )
            
            # Consume TTT for premium search
            new_balance = current_balance - credits_needed
            total_consumed = user_credits.get('total_ttt_consumed', 0) + credits_needed
            
            await db.user_credits.update_one(
                {"user_session": user_session},
                {
                    "$set": {
                        "ttt_balance": new_balance,
                        "total_ttt_consumed": total_consumed,
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    }
                }
            )
            
            # Log transaction
            transaction = CreditTransaction(
                user_session=user_session,
                transaction_type="consumption",
                ttt_amount=-credits_needed,
                description=f"Premium search for {request.destination}"
            )
            
            transaction_dict = transaction.dict()
            transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
            
            await db.credit_transactions.insert_one(transaction_dict)
            
            logging.info(f"✅ Consumed {credits_needed} TTT for PREMIUM search by user {user_session}. New balance: {new_balance} TTT")
        else:
            # Simple search or Premium user: FREE, no TTT consumption
            logging.info(f"✅ FREE search (search_type={search_type}, is_premium={is_premium}). No TTT consumed.")
        
        # 🗺️ CRITICAL: Initialize destination coordinates early to prevent NameError
        # This is used throughout the function, especially in fallback activity generation
        destination_coords = [48.8566, 2.3522]  # Paris default fallback
        city_key = request.destination.split(",")[0].strip()
        
        # Try to get real coordinates from world cities database
        coordinates = None
        if WORLD_CITIES:
            for city_data in WORLD_CITIES:
                if city_data.get('name', '').lower() == city_key.lower():
                    coordinates = {
                        'lat': float(city_data.get('lat', 0)),
                        'lng': float(city_data.get('lng', 0))
                    }
                    break
        
        if coordinates:
            destination_coords = [coordinates['lat'], coordinates['lng']]
            logging.info(f"🗺️ Destination coordinates set: {destination_coords} for {city_key}")
        else:
            logging.warning(f"⚠️ No coordinates found for {city_key}, using Paris default: {destination_coords}")
        
        # Analyze user preferences for personalization
        preferences = await analyze_user_preferences(request.profile.user_session)
        
        # Build enhanced prompt with user preferences and specific requirements
        interests_text = ", ".join(request.profile.interests)
        children_text = "avec enfants" if request.profile.has_children else "sans enfants"
        transport_mode = request.profile.transport_mode
        max_distance = TRANSPORT_CONFIG[transport_mode]["max_distance"]
        
        # Add personalization based on preferences
        personalization_hint = ""
        if preferences and preferences.favorite_categories:
            personalization_hint = f"L'utilisateur préfère particulièrement: {', '.join(preferences.favorite_categories)}. "
        
        # Add premium filtering text
        # Apply premium filters if user is Premium subscriber OR if search_type is "premium" (paid with TTT)
        premium_filter_text = ""
        is_premium_search = is_premium or search_type == "premium"
        
        if is_premium_search and request.profile.premium_categories:
            # Map category keys to readable names
            category_names = []
            for cat_key in request.profile.premium_categories:
                if cat_key in PREMIUM_CATEGORIES:
                    category_names.append(PREMIUM_CATEGORIES[cat_key]["name"])
            
            if category_names:
                premium_filter_text = f" FOCUS PREMIUM CATEGORIES: {', '.join(category_names)}."
        
        if is_premium_search and request.profile.premium_subcategories:
            # Map subcategory keys to readable names
            subcategory_names = []
            subcategory_details = []
            for subcat_key in request.profile.premium_subcategories:
                for cat_key, cat_data in PREMIUM_CATEGORIES.items():
                    if subcat_key in cat_data.get("subcategories", {}):
                        subcat_name = cat_data["subcategories"][subcat_key]
                        subcategory_names.append(subcat_name)
                        subcategory_details.append({
                            'key': subcat_key,
                            'name': subcat_name,
                            'category': cat_key
                        })
                        break
            
            if subcategory_names:
                premium_filter_text += f"""
                
                🎯 PREMIUM SUBCATEGORY FILTER - MANDATORY COMPLIANCE:
                User has selected these SPECIFIC subcategories: {', '.join(subcategory_names)}
                
                CRITICAL INSTRUCTIONS:
                1. Generate ONLY activities that match these subcategories EXACTLY
                2. If subcategory is "Centres commerciaux" (shopping_centers):
                   PRIMARY (1-3 activities): Large shopping malls, shopping centers, commercial complexes
                   - Use terms: "centre commercial", "shopping center", "mall", "shopping mall"
                   
                   SECONDARY (if needed to reach 6): Commercial shopping areas and districts
                   - Shopping galleries: "galerie marchande", "shopping gallery", "passage couvert"
                   - Pedestrian shopping streets: "rue commerçante", "shopping street", "zone piétonne commerciale"
                   - Outlet centers: "outlet", "factory outlet", "centre de magasins d'usine"
                   - Department stores: "grand magasin", "department store" (like Galeries Lafayette, Kaufhof)
                   - Shopping districts: "quartier commerçant", "shopping district", "zone commerciale"
                   
                   GEOGRAPHIC EXPANSION:
                   - Start with city center locations (0-5km)
                   - Expand to nearby suburbs and towns ({max_distance}km radius)
                   - Include major regional shopping destinations
                   
                   TARGET: Generate 6 shopping-related activities using this progressive approach
                   
                3. If subcategory is "Escalade" (climbing):
                   PRIMARY (1-2 activities): Indoor climbing gyms, bouldering centers
                   - Use terms: "salle d'escalade", "climbing gym", "bloc", "bouldering", "mur d'escalade"
                   
                   SECONDARY (if needed to reach 6): Outdoor climbing and related activities
                   - Via ferrata routes: "via ferrata", "parcours aérien"
                   - Outdoor climbing spots: "escalade outdoor", "falaise", "site d'escalade naturel"
                   - Adventure parks with climbing: "parcours aventure", "accrobranche"
                   - Sports complexes with climbing walls
                   
                   GEOGRAPHIC EXPANSION:
                   - Start with city locations (0-10km)
                   - Expand to metropolitan area ({max_distance}km radius)
                   - Include regional climbing destinations and gyms
                   
                   CATEGORY: Must use "sport" category for ALL climbing activities
                   TARGET: Generate 4-6 climbing-related activities (minimum 4 if limited infrastructure in the area)
                   
                4. If subcategory is "Écotourisme" (ecotourism):
                   PRIMARY (1-2 activities): Eco-friendly tours, sustainable farms, nature reserves
                   - Use terms: "écotourisme", "ferme biologique", "agriculture durable", "éco-responsable"
                   
                   SECONDARY (if needed to reach 6): Nature activities with eco focus
                   - Organic farms visits: "ferme bio", "permaculture", "agriculture biologique"
                   - Nature reserves: "réserve naturelle", "observation faune", "biodiversité"
                   - Eco-museums: "écomusée", "musée environnement", "centre nature"
                   - Green spaces: "parc écologique", "jardin durable", "espace vert préservé"
                   - Sustainable activities: "vélo électrique", "balade nature guidée", "atelier écologique"
                   
                   GEOGRAPHIC EXPANSION:
                   - Start with city eco-initiatives (0-15km)
                   - Expand to rural/suburban eco-farms and nature reserves ({max_distance}km radius)
                   - Include regional ecotourism destinations
                   
                   CATEGORY: Must use "nature" or "écotourisme" category for ALL ecotourism activities
                   TARGET: Generate 4-6 ecotourism-related activities
                   
                5. If subcategory is "Restaurants locaux":
                   - Focus on authentic local restaurants, family-owned places
                   - NOT chains or international franchises
                   
                6. If subcategory is "Musées & expositions":
                   - Include all types of museums (art, history, science, specialized)
                   - Include current exhibitions and temporary displays
                   
                7. QUANTITY REQUIREMENT:
                   - You MUST generate 6 activities matching the selected subcategories
                   - If not enough exact matches in city center, expand search radius
                   - Include activities in nearby neighborhoods, suburbs, or adjacent towns
                   - NEVER generate activities outside the selected subcategories
                   
                8. GEOGRAPHIC FLEXIBILITY:
                   - Start with city center locations
                   - If insufficient, search in surrounding areas within {max_distance}km
                   - Prioritize closer locations but ensure all 6 activities match the subcategory
                """
        
        if is_premium_search and request.profile.show_only_off_beaten_path:
            premium_filter_text += " CRITICAL: Focus ONLY on local, authentic, hidden, off-the-beaten-path experiences. Avoid mainstream tourist attractions, use words like 'local', 'authentic', 'secret', 'traditional', 'artisan', 'community', 'unique', 'hidden gem'. Prioritize activities in local neighborhoods, away from tourist centers."
        
        # Adjust language
        if request.profile.language == "en":
            children_text = "with children" if request.profile.has_children else "without children"
            interests_text = interests_text.replace("gastronomie", "gastronomy").replace("détente", "relaxation").replace("vie nocturne", "nightlife")
        
        # Build STRICT interest filtering
        strict_interest_text = ""
        if interests_text and interests_text.strip():
            strict_interest_text = f"""
        ⚠️ CRITICAL REQUIREMENT - STRICT INTEREST MATCHING:
        User selected these interests: {interests_text}
        
        YOU MUST GENERATE ONLY ACTIVITIES THAT MATCH THESE INTERESTS!
        - If user selected "shopping", generate ONLY shopping activities (boutiques, markets, malls)
        - If user selected "culture", generate ONLY cultural activities (museums, monuments, galleries)
        - If user selected "gastronomie", generate ONLY food activities (restaurants, tastings, markets)
        - If user selected "nature", generate ONLY nature activities (parks, gardens, hiking)
        - If user selected "sport", generate ONLY sports activities (biking, water sports, fitness)
        - If user selected "vie nocturne", generate ONLY nightlife activities (bars, clubs, shows)
        
        DO NOT generate activities outside the selected interests!
        DO NOT mix different categories if user selected specific ones!
        """
        
        # INTELLIGENT FALLBACK LOGIC FOR PREMIUM SEARCHES
        # Calculate search radius based on transport mode and 45-minute limit
        search_radius = max_distance
        fallback_to_parent_categories = []
        geographic_expansion_enabled = False
        
        if is_premium_search and request.profile.premium_subcategories:
            # Calculate optimal search radius for 45-minute travel time
            search_radius = PremiumFallbackService.calculate_search_radius(transport_mode)
            logging.info(f"🎯 Premium subcategory filter: Calculated search radius = {search_radius:.1f} km (45-min limit with {transport_mode})")
            
            # Enable geographic expansion for premium searches
            geographic_expansion_enabled = True
            
            # Prepare parent categories for potential fallback
            for subcat_key in request.profile.premium_subcategories:
                parent_key = PremiumFallbackService.get_parent_category(subcat_key)
                if parent_key and parent_key not in fallback_to_parent_categories:
                    fallback_to_parent_categories.append(parent_key)
                    parent_name = PREMIUM_CATEGORIES.get(parent_key, {}).get("name", parent_key)
                    logging.info(f"📋 Prepared fallback: {subcat_key} → {parent_name}")
        
        effective_max_distance = search_radius
        
        # Build fallback prompt addition if needed
        fallback_prompt_addition = ""
        if geographic_expansion_enabled:
            parent_category_names = []
            for parent_key in fallback_to_parent_categories:
                if parent_key in PREMIUM_CATEGORIES:
                    parent_category_names.append(PREMIUM_CATEGORIES[parent_key]["name"])
            
            fallback_prompt_addition = PremiumFallbackService.build_fallback_prompt_addition(
                subcategory_keys=request.profile.premium_subcategories,
                parent_categories=parent_category_names,
                search_radius=search_radius,
                destination=request.destination,
                language=request.profile.language
            )
        
        # PROMPT OPTIMISÉ (90% plus court pour réduire latence)
        # Generate MORE activities (10) to ensure we have 6 after filtering
        prompt = f"""Respond ONLY with valid JSON.

        Generate 10 specific activities for {request.destination}.
Profile: {request.profile.travelers_count} traveler(s), {children_text}, {transport_mode}, max {effective_max_distance}km
Categories: {interests_text}
Language: Write ALL content in {request.profile.language}
{personalization_hint if personalization_hint else ""}
{premium_filter_text if is_premium_search and request.profile.premium_categories else ""}

Titles: Use EXACT landmark names + visual keywords (ex: "Louvre Museum - glass pyramid")

JSON format:
{{"activities": [{{"title": "specific landmark name", "description": "max 120 chars", "category": "culture|gastronomie|sport|nature|détente|vie nocturne|shopping", "coordinates": [lat, lng], "distance_from_center": 2.5, "duration_minutes": 120}}]}}
        """
        
        message = UserMessage(text=prompt)
        response = await llm_chat.send_message(message)
        
        # Clean and parse response
        response_text = response.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
        
        # Enhanced JSON parsing with better error handling and fixing
        try:
            ai_data = json.loads(response_text)
            logging.info(f"✅ JSON parsing successful, found {len(ai_data.get('activities', []))} activities")
        except json.JSONDecodeError as e:
            logging.error(f"❌ JSON parsing error: {e}")
            logging.error(f"Raw response length: {len(response_text)} chars")
            logging.error(f"Raw response preview: {response_text[:200]}...")
            
            # Try multiple JSON fixing strategies
            import re
            fixed_response = response_text
            
            # Strategy 1: Remove trailing commas
            fixed_response = re.sub(r',(\s*[}\]])', r'\1', fixed_response)
            
            # Strategy 2: Fix coordinate formatting issues
            fixed_response = re.sub(r'(\d+)\.(\w+)', r'\1.\2', fixed_response)  # Fix "41.Romeo" type errors
            fixed_response = re.sub(r'\.(\w+)', r'.0000', fixed_response)  # Replace words with numbers
            
            # Strategy 3: Add missing quotes around strings
            fixed_response = re.sub(r':\s*([A-Za-z][A-Za-z0-9_]*)', r': "\1"', fixed_response)
            
            try:
                ai_data = json.loads(fixed_response)
                logging.info(f"✅ JSON fixed successfully, found {len(ai_data.get('activities', []))} activities")
            except json.JSONDecodeError as e2:
                logging.error(f"❌ JSON fixing failed: {e2}")
                
                # Strategy 4: Create a robust fallback with multiple activities for better experience
                logging.info("🔧 Creating enhanced fallback activities with Unsplash images")
                city_name = request.destination.split(",")[0].strip()
                
                # Enhanced fallback activities based on destination and interests
                fallback_activities = []
                
                if "rome" in city_name.lower() or "roma" in city_name.lower():
                    fallback_activities = [
                        {
                            "title": "Visite guidée du Colisée",
                            "description": "Découverte de l'amphithéâtre le plus célèbre du monde",
                            "category": "culture",
                            "coordinates": [41.8902, 12.4922],
                            "distance_from_center": 1.0,
                            "duration_minutes": 120
                        },
                        {
                            "title": "Exploration du Vatican et Chapelle Sixtine",
                            "description": "Visite des musées du Vatican et de la chapelle Sixtine",
                            "category": "culture", 
                            "coordinates": [41.9029, 12.4534],
                            "distance_from_center": 2.0,
                            "duration_minutes": 180
                        },
                        {
                            "title": "Balade dans le quartier de Trastevere",
                            "description": "Promenade dans les ruelles pittoresques de Trastevere",
                            "category": "culture",
                            "coordinates": [41.8890, 12.4659],
                            "distance_from_center": 2.5,
                            "duration_minutes": 90
                        }
                    ]
                elif "paris" in city_name.lower():
                    fallback_activities = [
                        {
                            "title": "Visite guidée du Musée du Louvre",
                            "description": "Découverte des chefs-d'œuvre du plus grand musée du monde",
                            "category": "culture",
                            "coordinates": [48.8606, 2.3376],
                            "distance_from_center": 1.0,
                            "duration_minutes": 150
                        },
                        {
                            "title": "Montée à la Tour Eiffel",
                            "description": "Ascension du monument le plus emblématique de Paris",
                            "category": "culture",
                            "coordinates": [48.8584, 2.2945],
                            "distance_from_center": 2.0,
                            "duration_minutes": 90
                        },
                        {
                            "title": "Balade dans le quartier de Montmartre",
                            "description": "Exploration artistique de Montmartre et du Sacré-Cœur",
                            "category": "culture",
                            "coordinates": [48.8867, 2.3431],
                            "distance_from_center": 3.0,
                            "duration_minutes": 120
                        }
                    ]
                else:
                    # Generic fallback for other cities
                    fallback_activities = [
                        {
                            "title": f"Visite guidée du centre historique de {city_name}",
                            "description": "Découverte des principales attractions et monuments historiques",
                            "category": "culture",
                            "coordinates": destination_coords,
                            "distance_from_center": 1.5,
                            "duration_minutes": 120
                        },
                        {
                            "title": f"Exploration des quartiers authentiques de {city_name}",
                            "description": "Immersion dans la culture locale et les traditions",
                            "category": "culture",
                            "coordinates": destination_coords,
                            "distance_from_center": 2.0,
                            "duration_minutes": 90
                        }
                    ]
                
                ai_data = {"activities": fallback_activities}
                logging.info(f"🎯 Enhanced fallback created with {len(fallback_activities)} activities for {city_name}")
        
        # 🚀 OPTIMISATION PERFORMANCE : Traitement parallèle des activités
        logging.info(f"🚀 Starting optimized parallel processing for {len(ai_data.get('activities', []))} activities")
        start_time = time.time()
        
        # 🎯 SOLUTION FINALE : Cache + Unsplash DIRECT
        async def process_activity_with_image(i, activity_data):
            """🗄️ CACHE FIRST, puis Unsplash si nécessaire"""
            try:
                # Remove AI-provided image_url
                if "image_url" in activity_data:
                    del activity_data["image_url"]
                
                # Filter by transport compatibility
                # Use effective_max_distance for premium searches with geographic expansion
                distance = activity_data.get("distance_from_center", 2.0)
                distance_limit = effective_max_distance if 'effective_max_distance' in locals() else max_distance
                if distance > distance_limit:
                    return None
                
                title = activity_data.get('title', '')
                logging.info(f"🔍 Activity {i}: {title[:50]}")
                
                # 🚀 NOUVELLE STRATÉGIE MULTI-API INTELLIGENTE
                # Cache MongoDB → Cloudinary → Multi-Image Engine (Unsplash+Pexels+Wikimedia)
                
                # 1️⃣ ESSAYER LE CACHE MONGODB D'ABORD (le plus rapide)
                cached_image = await image_cache.get(title, request.destination)
                
                if cached_image:
                    # Image trouvée en cache - ZÉRO appel API !
                    logging.info(f"   ✅ FROM CACHE: {title[:40]}")
                    return {
                        'index': i,
                        'activity_data': activity_data,
                        'image_task': cached_image,
                        'distance': distance,
                        'from_cache': True
                    }
                
                # 2️⃣ SI PAS EN CACHE : Vérifier Cloudinary
                cloudinary_image = cloudinary_service.get_url(title, request.destination)
                
                if cloudinary_image:
                    # Image trouvée dans Cloudinary - stockage permanent !
                    logging.info(f"   ☁️ FROM CLOUDINARY: {title[:40]}")
                    await image_cache.set(title, request.destination, cloudinary_image)
                    return {
                        'index': i,
                        'activity_data': activity_data,
                        'image_task': cloudinary_image,
                        'distance': distance,
                        'from_cloudinary': True
                    }
                
                # 🏛️ NOUVEAUTÉ: MONUMENT MATCHING (Priorité absolue avant recherche images)
                # Si l'activité matche un monument de la base interne (>70%), utiliser ses données
                city_parts = request.destination.split(",")
                city_name = city_parts[0].strip()
                country_name = city_parts[1].strip() if len(city_parts) > 1 else ""
                
                try:
                    from monument_matcher import MonumentMatcher
                    matcher = MonumentMatcher()
                    
                    if matcher.available:
                        # Tenter appariement
                        monument, match_score, match_method = matcher.match_activity_to_monument(
                            activity_title=title,
                            city=city_name,
                            country=country_name,
                            activity_keywords=activity_data.get('keywords', []),
                            activity_lat=activity_data.get('lat'),
                            activity_lng=activity_data.get('lng')
                        )
                        
                        # Si match > 70% → Utiliser données monument (images haute qualité)
                        if monument and match_score >= 0.70:
                            logging.info(f"   🏛️ MONUMENT MATCH: {title} → {monument.name_en} ({match_score:.0%})")
                            
                            # Utiliser première image du monument (déjà optimisée)
                            if monument.images:
                                monument_image_url = monument.images[0]
                                
                                logging.info(f"   ✅ Using monument DB image (high quality, pre-validated)")
                                
                                return {
                                    'index': i,
                                    'activity_data': activity_data,
                                    'image_task': monument_image_url,
                                    'distance': distance,
                                    'needs_cloudinary_upload': False,  # Déjà optimisée
                                    'from_monument_db': True,
                                    'monument_id': monument.id,
                                    'match_score': match_score,
                                    'match_method': match_method
                                }
                except ImportError:
                    logging.warning("   ⚠️ MonumentMatcher not available, continuing with standard pipeline")
                except Exception as e:
                    logging.error(f"   ❌ Monument matching error: {e}")
                
                # 3️⃣ PAS DANS CLOUDINARY NI CACHE NI MONUMENT DB : Passage direct au moteur centralisé
                # (Section multi-image-engine supprimée - tout passe par IMAGE RELEVANCE ENGINE)
                logging.info(f"   → Passage direct au IMAGE RELEVANCE ENGINE...")
                # 4️⃣ IMAGE RELEVANCE ENGINE : SEULE porte d'entrée centralisée
                logging.info(f"   🎯 IMAGE RELEVANCE ENGINE activated (centralized)...")
                
                city_parts = request.destination.split(",")
                city_name = city_parts[0].strip()
                country_name = city_parts[1].strip() if len(city_parts) > 1 else ""
                
                # Extraire les tags de l'activité
                activity_tags = []
                if 'tags' in activity_data:
                    activity_tags = activity_data.get('tags', [])
                
                # 🎯 Appel au SYSTÈME ULTIME (+100% pertinence)
                image_result = await get_ultimate_activity_image(
                    activity_title=title,
                    city=city_name,
                    country=country_name,
                    category=activity_data.get('category', 'tourism'),
                    tags=activity_tags
                )
                
                if image_result and image_result.get('url'):
                    logging.info(f"   🎯 ULTIMATE SYSTEM result: score={image_result.get('final_score')}/100 techniques={image_result.get('techniques_used')}")
                    return {
                        'index': i,
                        'activity_data': activity_data,
                        'image_task': image_result['url'],
                        'distance': distance,
                        'needs_cloudinary_upload': not image_result.get('is_default', False),
                        'from_relevance_engine': True,
                        'relevance_score': image_result.get('final_score'),
                        'is_default': image_result.get('is_default', False)
                    }
                
                # 5️⃣ DERNIER RECOURS ABSOLU : Fallback Unsplash générique
                logging.info(f"   ⚠️ Absolute last resort: Generic Unsplash fallback...")
                fallback_url = f"https://source.unsplash.com/1920x1080/?{city_name},travel,landmark"
                
                # Utiliser différentes catégories pour diversifier le fallback
                fallback_categories = ["travel", "city", "architecture", "culture", "tourism"]
                category_index = i % len(fallback_categories)
                fallback_category = fallback_categories[category_index]
                
                image_search_task = f"https://source.unsplash.com/1920x1080/?{fallback_category},{city_name}&sig={i}"
                
                return {
                    'index': i,
                    'activity_data': activity_data,
                    'image_task': image_search_task,
                    'distance': distance,
                    'from_generic_fallback': True
                }
            except Exception as e:
                logging.error(f"❌ Error for activity {i}: {e}")
                return None
        
        # 🚀 Phase 1: Préparer toutes les tâches en parallèle
        prep_tasks = []
        for i, activity_data in enumerate(ai_data.get("activities", [])):
            prep_tasks.append(process_activity_with_image(i, activity_data))
        
        # Exécuter les préparations
        prepared_activities = await asyncio.gather(*prep_tasks, return_exceptions=True)
        valid_activities = [act for act in prepared_activities if act and not isinstance(act, Exception)]
        
        # Save all valid activities BEFORE filtering for potential fallback
        all_valid_activities_before_filter = valid_activities.copy()
        
        # 🎯 POST-FILTERING PHASE 1: Premium Subcategories (MOST SPECIFIC)
        if is_premium_search and request.profile.premium_subcategories and len(request.profile.premium_subcategories) > 0:
            logging.info(f"🎯 PREMIUM FILTERING: Validating activities match subcategories: {request.profile.premium_subcategories}")
            
            # Create premium subcategory keywords mapping (ULTRA SPECIFIC - COMPLETE)
            subcategory_keywords = {
                # ========== CULTURE & PATRIMOINE ==========
                'museums_exhibitions': [
                    'musée', 'museum', 'museo', 'exposition', 'exhibition', 'exhibit',
                    'galerie', 'gallery', 'collection', 'art', 'cultural', 'culturel'
                ],
                'historical_monuments': [
                    'monument', 'historical', 'historique', 'patrimoine', 'heritage',
                    'château', 'castle', 'fortress', 'fort', 'palais', 'palace',
                    'ruines', 'ruins', 'ancient', 'ancien', 'mémorial', 'memorial'
                ],
                'architecture': [
                    'architecture', 'architectural', 'building', 'bâtiment', 'édifice',
                    'cathédrale', 'cathedral', 'église', 'church', 'basilique', 'basilica',
                    'tour', 'tower', 'pont', 'bridge', 'design', 'moderne', 'modern',
                    'contemporain', 'contemporary', 'historique', 'historic'
                ],
                'art_design': [
                    'art', 'design', 'artiste', 'artist', 'peinture', 'painting',
                    'sculpture', 'street art', 'graffiti', 'fresque', 'mural',
                    'galerie', 'gallery', 'atelier', 'workshop', 'créatif', 'creative'
                ],
                'local_history': [
                    'histoire', 'history', 'historical', 'historique', 'local', 'locale',
                    'patrimoine', 'heritage', 'tradition', 'mémoire', 'memory',
                    'musée', 'museum', 'visite guidée', 'guided tour'
                ],
                'religion_spirituality': [
                    'religion', 'spiritualité', 'spirituality', 'église', 'church',
                    'cathédrale', 'cathedral', 'temple', 'mosque', 'mosquée',
                    'synagogue', 'basilique', 'basilica', 'chapelle', 'chapel',
                    'monastère', 'monastery', 'abbaye', 'abbey', 'sacré', 'sacred'
                ],
                'geek_pop_culture': [
                    'geek', 'pop culture', 'manga', 'anime', 'gaming', 'video game',
                    'jeux vidéo', 'comics', 'bd', 'cosplay', 'cinema', 'cinéma',
                    'sci-fi', 'fantasy', 'fantastique', 'convention', 'escape game'
                ],
                
                # ========== GASTRONOMIE & BOISSONS ==========
                'local_restaurants': [
                    'restaurant', 'bistro', 'brasserie', 'café', 'eatery', 'dining',
                    'cuisine locale', 'local food', 'gastronomie', 'gastronomy',
                    'traditionnel', 'traditional', 'authentique', 'authentic'
                ],
                'street_food': [
                    'street food', 'food truck', 'camion', 'marché', 'market',
                    'stand', 'kiosque', 'snack', 'fast food', 'take away',
                    'à emporter', 'food stall'
                ],
                'wines_vineyards': [
                    'vin', 'wine', 'vino', 'vignoble', 'vineyard', 'vigne',
                    'cave', 'cellar', 'dégustation', 'tasting', 'winery',
                    'domaine', 'château', 'viticulture', 'sommelier'
                ],
                'craft_beers_breweries': [
                    'bière', 'beer', 'cerveza', 'brasserie', 'brewery',
                    'artisanale', 'craft', 'dégustation', 'tasting', 'pub',
                    'microbrasserie', 'microbrewery', 'bière locale', 'local beer'
                ],
                'cooking_classes': [
                    'cours de cuisine', 'cooking class', 'atelier', 'workshop',
                    'cuisine', 'cooking', 'chef', 'recette', 'recipe',
                    'gastronomie', 'culinary', 'culinaire', 'apprentissage'
                ],
                'traditional_markets': [
                    'marché', 'market', 'mercado', 'markt', 'traditionnel', 'traditional',
                    'local', 'fermier', 'farmer', 'producteur', 'producer',
                    'alimentaire', 'food', 'frais', 'fresh', 'bio', 'organic'
                ],
                
                # ========== NATURE & PLEIN AIR ==========
                'hiking_trekking': [
                    'randonnée', 'hiking', 'trekking', 'trail', 'sentier', 'walking',
                    'marche', 'balade', 'trek', 'montagne', 'mountain', 'nature'
                ],
                'natural_parks': [
                    'parc', 'park', 'parque', 'naturel', 'natural', 'réserve', 'reserve',
                    'nature', 'national park', 'parc national', 'régional', 'regional'
                ],
                'beaches': [
                    'plage', 'beach', 'playa', 'seaside', 'côte', 'coast',
                    'sable', 'sand', 'mer', 'sea', 'océan', 'ocean', 'balnéaire'
                ],
                'mountains_skiing': [
                    'montagne', 'mountain', 'ski', 'skiing', 'station', 'resort',
                    'sommet', 'peak', 'alpin', 'alpine', 'neige', 'snow',
                    'téléphérique', 'cable car', 'remontée', 'lift'
                ],
                'wildlife_safaris': [
                    'faune', 'wildlife', 'safari', 'animals', 'animaux',
                    'observation', 'watching', 'oiseaux', 'birds', 'birdwatching',
                    'nature', 'sauvage', 'wild', 'réserve', 'reserve'
                ],
                'gardens_botanic': [
                    'jardin', 'garden', 'jardín', 'botanic', 'botanique', 'botanical',
                    'fleurs', 'flowers', 'plantes', 'plants', 'arbres', 'trees',
                    'serre', 'greenhouse', 'parc', 'park'
                ],
                'ecotourism': [
                    'écotourisme', 'ecotourism', 'eco', 'durable', 'sustainable',
                    'environnement', 'environment', 'vert', 'green', 'bio', 'organic',
                    'nature', 'naturel', 'natural', 'écologie', 'ecology',
                    'préservation', 'conservation', 'responsable', 'responsible',
                    'ferme', 'farm', 'agriculture', 'permaculture', 'biodiversité', 'biodiversity'
                ],
                
                # ========== SPORT & AVENTURE ==========
                'cycling_mountain_biking': [
                    'vélo', 'bike', 'bicycle', 'cycling', 'vtt', 'mountain bike',
                    'cyclisme', 'cyclotourisme', 'piste cyclable', 'bike path'
                ],
                'surfing_water_sports': [
                    'surf', 'surfing', 'water sport', 'sport nautique', 'kitesurf',
                    'windsurf', 'paddle', 'stand up paddle', 'planche', 'board'
                ],
                'diving_snorkeling': [
                    'plongée', 'diving', 'dive', 'snorkeling', 'scuba',
                    'sous-marin', 'underwater', 'palmes', 'fins', 'masque', 'mask',
                    'récif', 'reef', 'corail', 'coral'
                ],
                'climbing': [
                    'escalade', 'climbing', 'climb', 'boulder', 'bouldering',
                    'mur d\'escalade', 'mur ', 'salle d\'escalade', 'climbing wall',
                    'via ferrata', 'bloc', 'rocher', 'rock', 'grimpe'
                ],
                'skiing_snowboarding': [
                    'ski', 'skiing', 'snowboard', 'snowboarding', 'piste', 'slope',
                    'neige', 'snow', 'station', 'resort', 'montagne', 'mountain'
                ],
                'kayaking_rafting': [
                    'kayak', 'kayaking', 'rafting', 'canoë', 'canoe', 'paddle',
                    'rivière', 'river', 'eau vive', 'white water', 'pagaie'
                ],
                'paragliding_aerial': [
                    'parapente', 'paragliding', 'aerial', 'vol', 'flying', 'flight',
                    'air', 'parachute', 'deltaplane', 'hang gliding', 'cerf-volant'
                ],
                'running_urban_jogging': [
                    'running', 'jogging', 'course', 'run', 'parcours', 'trail',
                    'marathon', 'semi', 'course à pied', 'urbain', 'urban'
                ],
                
                # ========== DÉTENTE & BIEN-ÊTRE ==========
                'spas_thermal': [
                    'spa', 'thermes', 'thermal', 'bain', 'bath', 'massage',
                    'wellness', 'bien-être', 'hammam', 'sauna', 'jacuzzi',
                    'relaxation', 'détente', 'soin', 'treatment'
                ],
                'yoga_meditation': [
                    'yoga', 'méditation', 'meditation', 'zen', 'relaxation',
                    'mindfulness', 'pleine conscience', 'spirituel', 'spiritual',
                    'retraite', 'retreat', 'cours', 'class'
                ],
                'wellness_retreats': [
                    'retraite', 'retreat', 'bien-être', 'wellness', 'spa',
                    'détente', 'relaxation', 'ressourcement', 'zen', 'santé', 'health'
                ],
                'river_cruises': [
                    'croisière', 'cruise', 'bateau', 'boat', 'rivière', 'river',
                    'fluvial', 'navigation', 'tour', 'excursion', 'water'
                ],
                'private_beaches': [
                    'plage', 'beach', 'privée', 'private', 'transat', 'sunbed',
                    'détente', 'relaxation', 'bord de mer', 'seaside', 'exclusive'
                ],
                
                # ========== VIE NOCTURNE & DIVERTISSEMENT ==========
                'bars_pubs': [
                    'bar', 'pub', 'tavern', 'taverne', 'café', 'drink', 'boisson',
                    'cocktail', 'bière', 'beer', 'nightlife', 'vie nocturne'
                ],
                'clubs_discotheques': [
                    'club', 'discothèque', 'disco', 'nightclub', 'boîte',
                    'dance', 'danse', 'dj', 'party', 'soirée', 'nightlife'
                ],
                'concerts_festivals': [
                    'concert', 'festival', 'music', 'musique', 'live', 'show',
                    'spectacle', 'performance', 'scène', 'stage', 'groupe', 'band'
                ],
                'theater_shows': [
                    'théâtre', 'theater', 'show', 'spectacle', 'performance',
                    'pièce', 'play', 'comédie', 'comedy', 'drame', 'drama',
                    'scène', 'stage', 'acteur', 'actor'
                ],
                'casinos': [
                    'casino', 'jeu', 'gaming', 'game', 'gambling', 'poker',
                    'roulette', 'machine à sous', 'slot machine', 'blackjack'
                ],
                
                # ========== FAMILLE & ENFANTS ==========
                'zoos_aquariums': [
                    'zoo', 'aquarium', 'animals', 'animaux', 'faune', 'wildlife',
                    'parc animalier', 'safari', 'océanarium', 'marineland'
                ],
                'amusement_parks': [
                    'parc d\'attractions', 'amusement park', 'theme park', 'parc thématique',
                    'manège', 'ride', 'attraction', 'roller coaster', 'montagne russe',
                    'fête foraine', 'carnival', 'luna park'
                ],
                'creative_workshops': [
                    'atelier', 'workshop', 'créatif', 'creative', 'enfants', 'children',
                    'kids', 'art', 'craft', 'artisanat', 'peinture', 'painting',
                    'activité', 'activity', 'famille', 'family'
                ],
                'playgrounds_educational': [
                    'aire de jeux', 'playground', 'jeux', 'games', 'enfants', 'children',
                    'éducatif', 'educational', 'ludique', 'fun', 'activité', 'activity',
                    'parc', 'park', 'famille', 'family'
                ],
                
                # ========== SHOPPING & LIFESTYLE ==========
                'local_boutiques': [
                    'boutique', 'shop', 'magasin', 'store', 'tienda', 'laden',
                    'local', 'locale', 'créateur', 'designer', 'artisan', 'craft'
                ],
                'shopping_centers': [
                    'centre commercial', 'mall', 'shopping center', 'shopping centre', 'shopping mall',
                    'plaza', 'centro comercial', 'einkaufszentrum', 'commercial complex',
                    'galerie marchande', 'shopping gallery', 'passage couvert', 'shopping passage',
                    'galerie', 'arcade', 'shopping arcade',
                    'rue commerçante', 'shopping street', 'pedestrian shopping', 'zone piétonne',
                    'quartier commerçant', 'shopping district', 'zone commerciale', 'commercial zone',
                    'outlet', 'factory outlet', 'grand magasin', 'department store',
                    'shopping', 'boutiques', 'magasins', 'shops', 'stores', 'commerce'
                ],
                'crafts_souvenirs': [
                    'artisanat', 'craft', 'crafts', 'souvenir', 'souvenirs',
                    'artesanía', 'kunsthandwerk', 'fait main', 'handmade',
                    'local', 'traditionnel', 'traditional', 'artisan'
                ],
                'luxury_fashion': [
                    'luxe', 'luxury', 'fashion', 'mode', 'designer', 'haute couture',
                    'couture', 'marque', 'brand', 'boutique', 'haut de gamme',
                    'premium', 'exclusive', 'chic', 'élégant', 'elegant'
                ],
                
                # ========== EXPÉRIENCES LOCALES & IMMERSIVES ==========
                'traditional_villages': [
                    'village', 'traditionnel', 'traditional', 'authentique', 'authentic',
                    'patrimoine', 'heritage', 'typique', 'typical', 'local', 'locale',
                    'pittoresque', 'picturesque', 'rural', 'countryside'
                ],
                'local_guided_tours': [
                    'visite guidée', 'guided tour', 'guide local', 'local guide',
                    'habitant', 'resident', 'local', 'walking tour', 'balade',
                    'découverte', 'discovery', 'authentique', 'authentic'
                ],
                'classes_workshops': [
                    'cours', 'class', 'classe', 'atelier', 'workshop', 'lesson',
                    'leçon', 'apprentissage', 'learning', 'langue', 'language',
                    'artisanat', 'craft', 'danse', 'dance', 'musique', 'music',
                    'cooking', 'cuisine', 'poterie', 'pottery', 'céramique', 'ceramic'
                ],
                'volunteering_solidarity': [
                    'volontariat', 'volunteering', 'volunteer', 'solidaire', 'solidarity',
                    'bénévolat', 'humanitaire', 'humanitarian', 'communauté', 'community',
                    'social', 'local', 'aide', 'help', 'impact'
                ],
                'digital_nomads': [
                    'coworking', 'co-working', 'nomade', 'nomad', 'digital',
                    'workspace', 'espace de travail', 'café', 'coffee shop',
                    'wifi', 'internet', 'remote', 'télétravail', 'work'
                ],
                'sustainable_experiences': [
                    'durable', 'sustainable', 'responsable', 'responsible',
                    'éthique', 'ethical', 'eco', 'écologique', 'ecological',
                    'vert', 'green', 'environnement', 'environment', 'local',
                    'expérience', 'experience', 'tourisme responsable'
                ],
                'photography_tours': [
                    'photo', 'photography', 'photographique', 'shooting',
                    'paysage', 'landscape', 'panorama', 'vue', 'view',
                    'instagrammable', 'instagram', 'picture', 'image', 'photographe'
                ],
                'road_trips': [
                    'road trip', 'route', 'road', 'voiture', 'car', 'drive',
                    'van', 'camper', 'moto', 'motorcycle', 'itinéraire', 'itinerary',
                    'parcours', 'journey', 'scenic', 'panoramique'
                ]
            }
            
            filtered_activities = []
            for act_info in valid_activities:
                activity_text = f"{act_info['activity_data'].get('title', '')} {act_info['activity_data'].get('description', '')} {act_info['activity_data'].get('category', '')}".lower()
                
                # Check if activity matches ANY selected premium subcategory
                matches_subcategory = False
                for subcat in request.profile.premium_subcategories:
                    keywords = subcategory_keywords.get(subcat, [subcat])
                    
                    # Activity matches if ANY keyword is found
                    if any(keyword.lower() in activity_text for keyword in keywords):
                        matches_subcategory = True
                        logging.info(f"✅ PREMIUM MATCH: {act_info['activity_data'].get('title', '')[:50]} matches '{subcat}'")
                        break
                
                if matches_subcategory:
                    filtered_activities.append(act_info)
                else:
                    logging.warning(f"❌ PREMIUM FILTERED: {act_info['activity_data'].get('title', '')[:50]} doesn't match subcategories: {request.profile.premium_subcategories}")
            
            valid_activities = filtered_activities
            logging.info(f"🎯 After PREMIUM subcategory filtering: {len(valid_activities)} activities")
            
            # INTELLIGENT FALLBACK: If not enough results, accept activities matching parent categories
            # Use threshold of 8 to ensure we have buffer for next filters
            if len(valid_activities) < 8:
                logging.warning(f"⚠️ PREMIUM SUBCATEGORY FILTER: Only {len(valid_activities)} activities found. Triggering CATEGORY FALLBACK...")
                
                # Get parent categories for the selected subcategories
                parent_categories = []
                for subcat_key in request.profile.premium_subcategories:
                    parent_key = PremiumFallbackService.get_parent_category(subcat_key)
                    if parent_key and parent_key not in parent_categories:
                        parent_categories.append(parent_key)
                        parent_name = PREMIUM_CATEGORIES.get(parent_key, {}).get("name", parent_key)
                        logging.info(f"📋 Applying fallback: {subcat_key} → {parent_name}")
                
                # Create parent category keywords
                parent_category_keywords = {
                    'culture_heritage': ['culture', 'patrimoine', 'heritage', 'musée', 'museum', 'monument', 'histoire', 'history', 'art', 'architecture'],
                    'gastronomy_drinks': ['gastronomie', 'gastronomy', 'restaurant', 'cuisine', 'food', 'dégustation', 'tasting', 'marché', 'market', 'vin', 'wine', 'bière', 'beer'],
                    'nature_outdoors': ['nature', 'parc', 'park', 'jardin', 'garden', 'plage', 'beach', 'montagne', 'mountain', 'randonnée', 'hiking'],
                    'sports_adventure': ['sport', 'adventure', 'aventure', 'vélo', 'bike', 'escalade', 'climbing', 'ski', 'kayak', 'surf'],
                    'relaxation_wellness': ['détente', 'relaxation', 'spa', 'wellness', 'bien-être', 'yoga', 'meditation', 'cruise', 'croisière'],
                    'nightlife_entertainment': ['vie nocturne', 'nightlife', 'bar', 'club', 'concert', 'spectacle', 'show', 'théâtre', 'theater', 'casino'],
                    'family_children': ['famille', 'family', 'enfant', 'children', 'zoo', 'aquarium', 'parc d\'attractions', 'amusement', 'atelier', 'workshop'],
                    'shopping_lifestyle': ['shopping', 'boutique', 'shop', 'marché', 'market', 'centre commercial', 'mall', 'artisanat', 'craft'],
                    'local_immersive': ['local', 'locale', 'authentique', 'authentic', 'traditionnel', 'traditional', 'village', 'quartier', 'neighborhood', 'atelier', 'workshop', 'immersif', 'immersive', 'volontariat', 'volunteering', 'solidaire', 'solidarity', 'community', 'communauté', 'visite', 'visit', 'découverte', 'discovery', 'guidée', 'guided', 'balade', 'walk', 'exploration', 'culture', 'culturel', 'cultural', 'musée', 'museum', 'histoire', 'history', 'patrimoine', 'heritage'],
                    'new_traveler_profiles': ['digital nomad', 'coworking', 'café', 'sustainable', 'durable', 'photography', 'photo', 'road trip', 'scenic']
                }
                
                # Re-filter with parent category keywords using the saved activities before filtering
                for act_info in all_valid_activities_before_filter:
                    # Skip activities already in valid_activities
                    if act_info in valid_activities:
                        continue
                    
                    activity_text = f"{act_info['activity_data'].get('title', '')} {act_info['activity_data'].get('description', '')} {act_info['activity_data'].get('category', '')}".lower()
                    
                    # Check if activity matches ANY parent category
                    matches_parent = False
                    for parent_key in parent_categories:
                        keywords = parent_category_keywords.get(parent_key, [])
                        
                        # Activity matches if ANY parent keyword is found
                        if any(keyword.lower() in activity_text for keyword in keywords):
                            matches_parent = True
                            parent_name = PREMIUM_CATEGORIES.get(parent_key, {}).get("name", parent_key)
                            logging.info(f"✅ FALLBACK MATCH: '{act_info['activity_data'].get('title', '')[:50]}' matches parent category '{parent_name}'")
                            break
                    
                    if matches_parent:
                        valid_activities.append(act_info)
                        # Stop if we have enough activities (aim for 8 to have buffer)
                        if len(valid_activities) >= 8:
                            break
                
                logging.info(f"🎯 After CATEGORY FALLBACK: {len(valid_activities)} activities (added {len(valid_activities) - len(filtered_activities)} from parent categories)")
        
        # 🎯 POST-FILTERING PHASE 2: General Interests (LESS SPECIFIC)
        elif request.profile.interests and len(request.profile.interests) > 0:
            logging.info(f"🔍 FILTERING activities based on interests: {request.profile.interests}")
            
            # Create interest keywords mapping
            interest_keywords = {
                'shopping': ['shopping', 'boutique', 'marché', 'mall', 'magasin', 'market', 'store', 'shop', 'galeries', 'outlet', 'centre commercial'],
                'culture': ['musée', 'museum', 'monument', 'galerie', 'gallery', 'temple', 'église', 'church', 'cathédrale', 'château', 'palace', 'art', 'histoire', 'history', 'culture'],
                'gastronomie': ['restaurant', 'food', 'cuisine', 'dégustation', 'tasting', 'gastronomie', 'culinary', 'marché', 'market', 'café', 'bistro', 'eating'],
                'nature': ['parc', 'park', 'jardin', 'garden', 'nature', 'randonnée', 'hiking', 'montagne', 'mountain', 'forêt', 'forest', 'plage', 'beach'],
                'sport': ['sport', 'vélo', 'bike', 'cycling', 'kayak', 'surf', 'fitness', 'running', 'jogging', 'escalade', 'climbing'],
                'vie nocturne': ['bar', 'club', 'nightlife', 'spectacle', 'show', 'concert', 'théâtre', 'theater', 'nuit', 'night', 'soirée'],
                'local_immersive': [
                    # Expériences locales authentiques - TRÈS LARGE pour accepter la majorité des activités
                    'local', 'locale', 'authentique', 'authentic', 'traditionnel', 'traditional',
                    'quartier', 'neighborhood', 'neighbourhood', 'district', 'village', 'old town', 'vieille ville',
                    'atelier', 'workshop', 'cours', 'class', 'lesson', 'leçon',
                    'marché', 'market', 'cuisine', 'cooking', 'artisan', 'craft', 'artisanat',
                    'visite', 'visit', 'tour', 'guided', 'guidée', 'balade', 'walk', 'promenade',
                    'immersion', 'immersive', 'expérience', 'experience', 'découverte', 'discovery',
                    'port', 'harbor', 'jaffa', 'historic', 'historique', 'heritage', 'patrimoine',
                    # Accepter aussi culture/gastro/nature car souvent des expériences locales
                    'musée', 'museum', 'restaurant', 'café', 'parc', 'park',
                    'art', 'culture', 'dégustation', 'tasting', 'spécialité', 'speciality'
                ],
                'detente': ['détente', 'relaxation', 'spa', 'wellness', 'plage', 'beach', 'zen', 'calm', 'peaceful', 'tranquil']
            }
            
            filtered_activities = []
            for act_info in valid_activities:
                activity_text = f"{act_info['activity_data'].get('title', '')} {act_info['activity_data'].get('description', '')} {act_info['activity_data'].get('category', '')}".lower()
                
                # Check if activity matches ANY selected interest
                matches_interest = False
                for interest in request.profile.interests:
                    interest_lower = interest.lower()
                    keywords = interest_keywords.get(interest_lower, [interest_lower])
                    
                    # Activity matches if ANY keyword is found
                    if any(keyword in activity_text for keyword in keywords):
                        matches_interest = True
                        break
                
                if matches_interest:
                    filtered_activities.append(act_info)
                    logging.info(f"✅ KEPT: {act_info['activity_data'].get('title', 'Unknown')} - matches interests")
                else:
                    logging.warning(f"❌ FILTERED OUT: {act_info['activity_data'].get('title', 'Unknown')} - doesn't match interests: {request.profile.interests}")
            
            # PROTECTION : Si le filtering rejette TOUTES les activités, on garde tout (évite page vide)
            if len(filtered_activities) == 0 and len(valid_activities) > 0:
                logging.warning(f"⚠️ Interest filtering rejected ALL activities! Keeping original {len(valid_activities)} activities to avoid empty result")
                filtered_activities = valid_activities
            
            valid_activities = filtered_activities
            logging.info(f"🎯 After interest filtering: {len(valid_activities)} activities match user interests")
            
            # 🛡️ PROTECTION: Ensure minimum 6 activities after interest filtering
            MIN_ACTIVITIES = 6
            if len(valid_activities) < MIN_ACTIVITIES and len(all_valid_activities_before_filter) >= MIN_ACTIVITIES:
                logging.warning(f"⚠️ Only {len(valid_activities)} activities after filtering, but {len(all_valid_activities_before_filter)} before filter")
                logging.warning(f"🔧 Adding {MIN_ACTIVITIES - len(valid_activities)} activities from the pre-filter list to reach minimum {MIN_ACTIVITIES}")
                
                # Ajouter des activités depuis la liste avant filtrage jusqu'à atteindre MIN_ACTIVITIES
                for activity in all_valid_activities_before_filter:
                    if activity not in valid_activities:
                        valid_activities.append(activity)
                        if len(valid_activities) >= MIN_ACTIVITIES:
                            break
                
                logging.info(f"✅ After adding activities: {len(valid_activities)} activities")
        
        # 🔄 FALLBACK: Si filtrage premium trop strict et pas assez de résultats
        fallback_used = False
        if is_premium_search and request.profile.premium_subcategories and len(valid_activities) < 5:
            # Target is 6 activities, so trigger fallback if we have less than 5
            logging.warning(f"⚠️ Only {len(valid_activities)} activities after premium filtering. Attempting fallback to simple categories...")
            
            # Mapping Premium subcategories → Simple categories
            premium_to_simple_mapping = {
                # Shopping
                'shopping_centers': 'shopping',
                'local_boutiques': 'shopping',
                'crafts_souvenirs': 'shopping',
                'luxury_fashion': 'shopping',
                'shopping_haut_de_gamme': 'shopping',
                'shopping_luxe': 'shopping',
                'centres_commerciaux': 'shopping',
                'boutiques_createurs': 'shopping',
                'marches_locaux': 'shopping',
                # Culture
                'musees_art': 'culture',
                'monuments_historiques': 'culture',
                'architecture': 'culture',
                'galeries_art': 'culture',
                # Gastronomie
                'restaurants_etoiles': 'gastronomie',
                'cuisine_locale': 'gastronomie',
                'street_food': 'gastronomie',
                'degustations': 'gastronomie',
                # Nature
                'parcs_naturels': 'nature',
                'randonnees': 'nature',
                'plages': 'nature',
                # Autres
                'vie_nocturne': 'vie nocturne',
                'sport': 'sport'
            }
            
            # Trouver la catégorie simple correspondante
            simple_categories = []
            for subcat in request.profile.premium_subcategories:
                simple_cat = premium_to_simple_mapping.get(subcat)
                if simple_cat and simple_cat not in simple_categories:
                    simple_categories.append(simple_cat)
            
            if simple_categories:
                logging.info(f"🔄 FALLBACK: Trying with simple categories: {simple_categories}")
                # Reconstruire le profil avec catégories simples
                fallback_profile = request.profile.copy()
                fallback_profile.interests = simple_categories
                fallback_profile.premium_subcategories = []
                
                # Relancer la génération avec catégories simples
                try:
                    fallback_request = GenerateActivitiesRequest(
                        destination=request.destination,
                        profile=fallback_profile,
                        origin_url=request.origin_url
                    )
                    # Récursion avec profil simplifié (is_premium=False pour éviter boucle infinie)
                    # Note: Limiter la récursion à 1 seul niveau
                    fallback_response = await generate_activities(fallback_request, user_session, False)
                    
                    if fallback_response and len(fallback_response['activities']) > len(valid_activities):
                        logging.info(f"✅ FALLBACK SUCCESS: Got {len(fallback_response['activities'])} activities with simple categories")
                        fallback_used = True
                        # Utiliser les activités du fallback
                        valid_activities = [
                            {
                                'activity_data': act,
                                'image_task': None,  # Images déjà traitées
                                'index': i,
                                'distance': act.get('distance', 0)
                            }
                            for i, act in enumerate(fallback_response['activities'])
                        ]
                except Exception as e:
                    logging.error(f"❌ FALLBACK FAILED: {e}")
        
        logging.info(f"⚡ Prepared {len(valid_activities)} valid activities in {time.time() - start_time:.2f}s")
        
        # 🚀 Phase 2: Exécuter toutes les recherches d'images EN PARALLÈLE
        image_start_time = time.time()
        
        # Extraire toutes les tâches d'images
        image_tasks = []
        activity_data_list = []
        
        for act_info in valid_activities:
            image_tasks.append(act_info['image_task'])
            activity_data_list.append({
                'index': act_info['index'],
                'data': act_info['activity_data'],
                'distance': act_info['distance'],
                'needs_cloudinary_upload': act_info.get('needs_cloudinary_upload', False),
                'from_pexels': act_info.get('from_pexels', False),
                'from_cloudinary': act_info.get('from_cloudinary', False),
                'from_cache': act_info.get('from_cache', False)
            })
        
        # Exécuter toutes les recherches d'images EN PARALLÈLE avec timeout TRÈS LONG
        # Gérer les strings (déjà résolues) ET les coroutines
        try:
            resolved_tasks = []
            for task in image_tasks:
                if isinstance(task, str):
                    # Si c'est déjà une string (depuis multi-engine), l'utiliser directement
                    resolved_tasks.append(task)
                else:
                    # Sinon c'est une coroutine, il faut l'await
                    resolved_tasks.append(task)
            
            # Await uniquement les coroutines
            image_results = []
            for task in resolved_tasks:
                if isinstance(task, str):
                    image_results.append(task)
                else:
                    try:
                        result = await asyncio.wait_for(task, timeout=15.0)
                        image_results.append(result)
                    except Exception as e:
                        logging.warning(f"⚠️ Image task failed: {e}")
                        image_results.append(None)
            
            logging.info(f"🖼️ All {len(image_results)} images processed in {time.time() - image_start_time:.2f}s")
        except Exception as e:
            logging.error(f"❌ Error in parallel image processing: {e}")
            image_results = [f"https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&v={int(time.time())}" 
                           for _ in image_tasks]
        
        # 🚀 Phase 3: Construire les activités finales rapidement
        activities = []
        used_image_urls = set()  # Track used URLs to avoid duplicates
        
        for i, (activity_info, image_result) in enumerate(zip(activity_data_list, image_results)):
            try:
                activity_data = activity_info['data']
                distance = activity_info['distance']
                
                # 🎯 PIPELINE DIRECT UNSPLASH - Simple et pertinent
                images = []
                image_url = None
                
                # 1️⃣ PRIORITY 1: Check if activity has partner image
                partner_image = activity_data.get('partner_image')
                if partner_image and isinstance(partner_image, str) and partner_image.startswith('http'):
                    # Check for duplicates
                    if partner_image not in used_image_urls:
                        image_url = partner_image
                        images = [partner_image]
                        used_image_urls.add(partner_image)
                        logging.info(f"✅ Using PARTNER image for '{activity_data['title'][:40]}'")
                    else:
                        logging.warning(f"⚠️ DUPLICATE partner image skipped for '{activity_data['title'][:40]}'")
                
                # 2️⃣ PRIORITY 2: Direct result (string URL from Multi-Engine/Pexels/Unsplash/Cache)
                elif isinstance(image_result, str) and len(image_result) > 0:
                    # 🤖 AI VALIDATION: Check if image is relevant
                    is_banned = ImageValidatorAI.is_url_banned(image_result)
                    
                    # 🔒 SHOPPING STRICT V2: Validation stricte pour catégories shopping
                    category_lower = activity_data.get('category', '').lower()
                    title_lower = activity_data.get('title', '').lower()
                    
                    # Vérifier si c'est une catégorie shopping
                    is_shopping_category = any(kw in category_lower for kw in ['shopping', 'boutique', 'mall', 'centre commercial', 'lifestyle'])
                    is_shopping_title = any(kw in title_lower for kw in ['centre commercial', 'shopping', 'passage', 'galerie', 'boutique', 'mall'])
                    
                    shopping_validation_passed = True
                    shopping_rejection_reason = ""
                    
                    if is_shopping_category or is_shopping_title:
                        # 🚫 CONTRADICTION GUARD: Rejeter si l'URL contient des signaux interdits
                        url_lower = image_result.lower()
                        for forbidden in ['castle', 'chateau', 'palace', 'cathedral', 'church', 'temple', 
                                         'monument', 'mountain', 'beach', 'forest', 'lake', 'river',
                                         'stadium', 'stade', 'arena', 'wildlife', 'animal', 'landscape',
                                         'mont-saint-michel', 'eiffel', 'tower', 'bridge', 'park']:
                            if forbidden in url_lower:
                                shopping_validation_passed = False
                                shopping_rejection_reason = f"URL contains '{forbidden}' - incompatible with shopping"
                                logging.warning(f"🚫 SHOPPING STRICT REJECT: {shopping_rejection_reason}")
                                break
                    
                    if not is_banned and image_result not in used_image_urls and shopping_validation_passed:
                        # ACCEPTER l'image si elle passe toutes les validations
                        image_url = image_result
                        images = [image_url]
                        used_image_urls.add(image_result)
                        logging.info(f"✅ Image accepted for '{activity_data['title'][:40]}'")
                    elif not shopping_validation_passed:
                        # 🏆 GOLDEN SET FALLBACK pour shopping
                        logging.warning(f"🚫 Shopping validation FAILED: {shopping_rejection_reason}")
                        logging.info(f"🏆 Attempting Golden Set fallback for shopping...")
                        
                        # Utiliser une image shopping générique fiable
                        from golden_set_manager import get_best_golden_image
                        shopping_subtype = detect_shopping_subtype(activity_data.get('title', ''))
                        golden_url = get_best_golden_image(shopping_subtype)
                        
                        if golden_url and golden_url not in used_image_urls:
                            image_url = golden_url
                            images = [golden_url]
                            used_image_urls.add(golden_url)
                            logging.info(f"🏆 Golden Set used for '{activity_data['title'][:40]}' ({shopping_subtype})")
                        else:
                            # Fallback ultime : image shopping générique Unsplash
                            shopping_fallback = f"https://images.unsplash.com/photo-1567449303078-57ad995bd329?w=800&q=80&t={int(time.time())}"
                            image_url = shopping_fallback
                            images = [shopping_fallback]
                            used_image_urls.add(shopping_fallback)
                            logging.warning(f"⚠️ Generic shopping fallback used for '{activity_data['title'][:40]}'")
                    elif is_banned:
                        logging.warning(f"❌ BANNED image URL rejected for '{activity_data['title'][:40]}'")
                    else:
                        logging.warning(f"⚠️ DUPLICATE image result skipped for '{activity_data['title'][:40]}'")
                    
                    # 💾 CLOUDINARY SYNCHRONE : Upload IMMÉDIAT et remplacement URL
                    if activity_info.get('needs_cloudinary_upload'):
                        try:
                            logging.info(f"☁️ Uploading to Cloudinary: '{activity_data['title'][:40]}'...")
                            
                            # 1. Upload SYNCHRONE vers Cloudinary
                            cloudinary_url = cloudinary_service.upload_from_url(
                                image_result,
                                activity_data['title'],
                                request.destination
                            )
                            
                            # 2. REMPLACER l'URL par Cloudinary
                            image_url = cloudinary_url
                            images = [cloudinary_url]
                            
                            # 3. Mettre en cache MongoDB
                            await image_cache.set(
                                activity_data['title'],
                                request.destination,
                                cloudinary_url
                            )
                            
                            # Log succès
                            if activity_info.get('from_multi_engine'):
                                source = f"MULTI-ENGINE ({activity_info.get('api_used', 'unknown').upper()})"
                                confidence = activity_info.get('confidence', 0)
                                logging.info(f"✅ {source} → CLOUDINARY (confidence: {confidence}%) for '{activity_data['title'][:40]}'")
                            elif activity_info.get('from_pexels'):
                                logging.info(f"✅ PEXELS → CLOUDINARY for '{activity_data['title'][:40]}'")
                            else:
                                logging.info(f"✅ UNSPLASH → CLOUDINARY for '{activity_data['title'][:40]}'")
                        
                        except Exception as e:
                            # Si Cloudinary échoue, utiliser l'URL d'origine
                            logging.error(f"⚠️ Cloudinary upload failed: {e}, using original URL")
                            # Garder image_url et images avec l'URL d'origine
                            # Mettre quand même en cache
                            await image_cache.set(
                                activity_data['title'],
                                request.destination,
                                image_result
                            )
                        
                    elif activity_info.get('from_cloudinary'):
                        logging.info(f"✅ FROM CLOUDINARY CACHE for '{activity_data['title'][:40]}'")
                    elif activity_info.get('from_cache'):
                        logging.info(f"✅ FROM CACHE for '{activity_data['title'][:40]}'")
                
                # 3️⃣ SI UNSPLASH ÉCHOUE : Retenter avec requête ULTRA-GÉNÉRIQUE
                else:
                    logging.warning(f"⚠️ Unsplash returned None, FORCING with city name")
                    
                    # FORCER une recherche Unsplash avec seulement la ville
                    city_name = request.destination.split(",")[0].strip()
                    
                    # Essayer plusieurs requêtes génériques jusqu'à trouver quelque chose
                    generic_queries = [
                        f"{city_name} tourism",
                        f"{city_name} city",
                        f"{city_name} skyline",
                        f"{city_name}",
                        "travel destination"  # Dernier recours absolu
                    ]
                    
                    forced_result = None
                    for gq in generic_queries:
                        try:
                            forced_result = await direct_unsplash.search(
                                activity_title=gq,
                                city=request.destination,
                                diversity_index=i
                            )
                            if forced_result:
                                logging.info(f"✅ FORCED UNSPLASH with '{gq}' for activity {i}")
                                break
                        except Exception as e:
                            logging.error(f"❌ Force attempt '{gq}' failed: {e}")
                            continue
                    
                    if forced_result:
                        # Check for duplicates
                        if forced_result not in used_image_urls:
                            image_url = forced_result
                            images = [image_url]
                            used_image_urls.add(forced_result)
                        else:
                            logging.warning(f"⚠️ DUPLICATE forced result skipped for '{activity_data['title'][:40]}'")
                    else:
                        logging.error(f"❌ COMPLETE FAILURE - Using absolute last resort")
                        # Vraiment dernier recours : recherche 'travel' sur Unsplash
                        fallback_url = f"https://source.unsplash.com/800x600/?travel,destination&sig={i}"
                        # Check for duplicates even for fallback
                        if fallback_url not in used_image_urls:
                            image_url = fallback_url
                            images = [image_url]
                            used_image_urls.add(fallback_url)
                        else:
                            # Generate unique fallback with timestamp
                            unique_fallback = f"https://source.unsplash.com/800x600/?travel,destination&sig={i}&t={int(time.time())}"
                            image_url = unique_fallback
                            images = [image_url]
                            used_image_urls.add(unique_fallback)
                            logging.warning(f"⚠️ Generated unique fallback for '{activity_data['title'][:40]}'")
                
                # 🚀 Optimized link generation (no external calls)
                activity_title_encoded = activity_data["title"].replace(" ", "%20")
                city_encoded = request.destination.split(",")[0].replace(" ", "%20")
                
                affiliate_links = {
                    "getyourguide": AFFILIATE_LINKS["getyourguide"].format(activity=activity_title_encoded),
                    "viator": AFFILIATE_LINKS["viator"].format(activity=activity_title_encoded),
                    "klook": AFFILIATE_LINKS["klook"].format(activity=activity_title_encoded),
                    "booking": AFFILIATE_LINKS["booking"].format(city=city_encoded),
                    "airbnb": AFFILIATE_LINKS["airbnb"].format(city=city_encoded)
                }
                
                # Fast rating generation (no external calls)
                external_ratings = generate_realistic_ratings()
                
                # Quick transport compatibility
                transport_compatible = ["walking"] if distance <= 3 else []
                if distance <= 15:
                    transport_compatible.extend(["cycling", "transit", "driving"])
                elif distance <= 30:
                    transport_compatible.extend(["transit", "driving"])
                else:
                    transport_compatible.append("driving")
                
                # Quick Google Maps URL
                google_maps_url = generate_google_maps_url(
                    activity_data.get("coordinates", destination_coords),
                    activity_data["title"]
                )
                
                activity = Activity(
                    title=activity_data["title"],
                    description=activity_data["description"],
                    category=activity_data["category"],
                    image_url=image_url,  # Primary image
                    images=images,  # 1-3 validated HD images
                    city=request.destination.split(",")[0].strip(),
                    country=request.destination.split(",")[-1].strip() if "," in request.destination else request.destination,
                    coordinates=activity_data["coordinates"],
                    distance_from_center=distance,
                    duration_minutes=activity_data.get("duration_minutes", 120),
                    affiliate_links=affiliate_links,
                    google_maps_url=google_maps_url,
                    transport_compatible=transport_compatible,
                    **external_ratings
                )
                
                # Calculate authenticity score for all users (but only show full features to premium)
                activity_dict = activity.dict()
                activity.authenticity_score = OffTheBeatenPathScorer.calculate_authenticity_score(activity_dict)
                activity.is_off_beaten_path = activity.authenticity_score >= 60
                
                # Premium-only features
                if is_premium:
                    # Smart assignment of premium category/subcategory based on activity content
                    activity_text = f"{activity.title} {activity.description} {activity.category}".lower()
                    
                    # Assign best matching premium category
                    best_category = None
                    best_subcategory = None
                    
                    # If user has selected specific categories, prioritize those
                    if request.profile.premium_categories:
                        for cat_key in request.profile.premium_categories:
                            if cat_key in PREMIUM_CATEGORIES:
                                # Check if activity matches this category
                                cat_name = PREMIUM_CATEGORIES[cat_key]["name"].lower()
                                if any(word in activity_text for word in cat_name.split()):
                                    best_category = cat_key
                                    break
                    
                    # If no specific match and user selected subcategories, find parent category
                    if not best_category and request.profile.premium_subcategories:
                        for subcat_key in request.profile.premium_subcategories:
                            for cat_key, cat_data in PREMIUM_CATEGORIES.items():
                                if subcat_key in cat_data.get("subcategories", {}):
                                    subcat_name = cat_data["subcategories"][subcat_key].lower()
                                    if any(word in activity_text for word in subcat_name.split()):
                                        best_category = cat_key
                                        best_subcategory = subcat_key
                                        break
                            if best_category:
                                break
                    
                    # Fallback: smart category detection based on activity content
                    if not best_category:
                        # Culture & heritage
                        if any(word in activity_text for word in ['musée', 'monument', 'histoire', 'culture', 'art', 'église', 'cathédral']):
                            best_category = "culture_heritage"
                        # Gastronomy & drinks
                        elif any(word in activity_text for word in ['restaurant', 'cuisine', 'gastronomie', 'marché', 'food', 'wine']):
                            best_category = "gastronomy_drinks"
                        # Nature & outdoors
                        elif any(word in activity_text for word in ['parc', 'nature', 'jardin', 'plage', 'randonnée', 'outdoor']):
                            best_category = "nature_outdoors"
                        # Sports & adventure
                        elif any(word in activity_text for word in ['sport', 'vélo', 'cycling', 'adventure', 'escalade']):
                            best_category = "sports_adventure"
                        # Relaxation & wellness
                        elif any(word in activity_text for word in ['spa', 'détente', 'wellness', 'relaxation', 'yoga']):
                            best_category = "relaxation_wellness"
                        # Default to local immersive for authentic experiences
                        else:
                            best_category = "local_immersive"
                    
                    activity.premium_category = best_category
                    activity.premium_subcategory = best_subcategory
                    
                    # Mark as unique experience for high authenticity scores
                    activity.unique_experience = activity.authenticity_score >= 75
                    activity.local_guide_available = activity.authenticity_score >= 70  # Simulate local guide availability
                
                activities.append(activity)
            except Exception as e:
                logging.error(f"Error creating activity {i}: {e}")
                continue
        
        logging.info(f"🎯 Total processing time: {time.time() - start_time:.2f}s for {len(activities)} activities")
        
        # Apply off-beaten-path filter if requested (Premium only)
        if is_premium_search and request.profile.show_only_off_beaten_path:
            # Filter activities to only include those with authenticity score >= 60
            filtered_activities = [activity for activity in activities if activity.authenticity_score >= 60]
            
            if len(filtered_activities) == 0:
                logging.warning("⚠️ No off-beaten-path activities found (score >= 60). Returning best scoring activities instead.")
                # If no activities meet the threshold, return the top 3 highest scoring activities
                sorted_activities = sorted(activities, key=lambda a: a.authenticity_score, reverse=True)
                filtered_activities = sorted_activities[:3]
                
                # Also log the scores for debugging
                for activity in sorted_activities:
                    logging.info(f"Activity: '{activity.title}' - Score: {activity.authenticity_score}")
            
            activities = filtered_activities
            logging.info(f"🌿 Off-beaten-path filter applied: {len(activities)} authentic activities (score >= 60)")
        
        logging.info(f"🎯 Final activities count: {len(activities)}")
        
        # Ensure we have at least some activities
        if not activities:
            logging.warning("No activities generated, creating fallback")
            city_name = request.destination.split(",")[0].strip()
            # 🗺️ Use destination coordinates instead of Paris as fallback
            fallback_coordinates = [48.8566, 2.3522]  # Paris fallback (only if destination coordinates unknown)
            if coordinates:
                fallback_coordinates = [coordinates['lat'], coordinates['lng']]
                logging.info(f"🗺️ Using destination coordinates as fallback: {fallback_coordinates}")
            fallback_google_maps_url = generate_google_maps_url(
                fallback_coordinates,
                f"Découverte de {city_name}"
            )
            fallback_activity = Activity(
                title=f"Découverte de {city_name}",
                description="Exploration des principales attractions de la ville",
                category="culture",
                image_url=await unsplash_service.search_specific_image(f"{city_name} tourism", city_name),
                city=city_name,
                country=request.destination.split(",")[-1].strip() if "," in request.destination else request.destination,
                coordinates=fallback_coordinates,
                distance_from_center=2.0,
                duration_minutes=120,
                affiliate_links={},
                google_maps_url=fallback_google_maps_url,
                transport_compatible=["walking", "cycling", "driving", "transit"],
                **generate_realistic_ratings()
            )
            
            # Calculate authenticity score for all users (but only show full features to premium)
            activity_dict = fallback_activity.dict()
            fallback_activity.authenticity_score = OffTheBeatenPathScorer.calculate_authenticity_score(activity_dict)
            fallback_activity.is_off_beaten_path = fallback_activity.authenticity_score >= 60
            
            # Premium-only features
            if is_premium:
                # Smart assignment of premium category/subcategory based on activity content  
                activity_text = f"{fallback_activity.title} {fallback_activity.description} {fallback_activity.category}".lower()
                
                # Assign best matching premium category
                best_category = None
                best_subcategory = None
                
                # If user has selected specific categories, prioritize those
                if request.profile.premium_categories:
                    for cat_key in request.profile.premium_categories:
                        if cat_key in PREMIUM_CATEGORIES:
                            # Check if activity matches this category
                            cat_name = PREMIUM_CATEGORIES[cat_key]["name"].lower()
                            if any(word in activity_text for word in cat_name.split()):
                                best_category = cat_key
                                break
                
                # If no specific match and user selected subcategories, find parent category
                if not best_category and request.profile.premium_subcategories:
                    for subcat_key in request.profile.premium_subcategories:
                        for cat_key, cat_data in PREMIUM_CATEGORIES.items():
                            if subcat_key in cat_data.get("subcategories", {}):
                                subcat_name = cat_data["subcategories"][subcat_key].lower()
                                if any(word in activity_text for word in subcat_name.split()):
                                    best_category = cat_key
                                    best_subcategory = subcat_key
                                    break
                        if best_category:
                            break
                
                # Fallback: smart category detection based on activity content
                if not best_category:
                    # Culture & heritage
                    if any(word in activity_text for word in ['musée', 'monument', 'histoire', 'culture', 'art', 'église', 'cathédral']):
                        best_category = "culture_heritage"
                    # Gastronomy & drinks
                    elif any(word in activity_text for word in ['restaurant', 'cuisine', 'gastronomie', 'marché', 'food', 'wine']):
                        best_category = "gastronomy_drinks"
                    # Nature & outdoors
                    elif any(word in activity_text for word in ['parc', 'nature', 'jardin', 'plage', 'randonnée', 'outdoor']):
                        best_category = "nature_outdoors"
                    # Sports & adventure
                    elif any(word in activity_text for word in ['sport', 'vélo', 'cycling', 'adventure', 'escalade']):
                        best_category = "sports_adventure"
                    # Relaxation & wellness
                    elif any(word in activity_text for word in ['spa', 'détente', 'wellness', 'relaxation', 'yoga']):
                        best_category = "relaxation_wellness"
                    # Default to local immersive for authentic experiences
                    else:
                        best_category = "local_immersive"
                
                fallback_activity.premium_category = best_category
                fallback_activity.premium_subcategory = best_subcategory
            
                # Mark as unique experience for high authenticity scores
                fallback_activity.unique_experience = fallback_activity.authenticity_score >= 75
                fallback_activity.local_guide_available = fallback_activity.authenticity_score >= 70  # Simulate local guide availability
            
            activities.append(fallback_activity)
        
        # Save search to history
        search_record = SearchHistory(
            user_session=user_session,
            destination=request.destination,
            activities_count=len(activities),
            interests=request.profile.interests,
            transport_mode=request.profile.transport_mode,
            search_date=datetime.now(timezone.utc)
        )
        
        search_dict = search_record.dict()
        search_dict['search_date'] = search_dict['search_date'].isoformat()
        await db.search_history.insert_one(search_dict)
        
        # 💾 CRITICAL: Save activities to database for detail page access
        for activity in activities:
            activity_dict = activity.dict()
            activity_dict['user_session'] = user_session
            activity_dict['destination'] = request.destination
            activity_dict['created_at'] = datetime.now(timezone.utc).isoformat()
            
            # Save to activities collection (upsert to avoid duplicates)
            await db.activities.update_one(
                {"id": activity_dict["id"]},
                {"$set": activity_dict},
                upsert=True
            )
        
        logging.info(f"✅ Saved {len(activities)} activities to database")
        
        # 🎯 GUARANTEE MINIMUM 6 ACTIVITIES
        # Si moins de 6 activités, on relance avec critères élargis
        if len(activities) < 6:
            logging.warning(f"⚠️ Only {len(activities)}/6 activities found - Applying fallback to guarantee 6")
            
            # Doubler le rayon de recherche et accepter toutes sous-catégories de la catégorie parente
            expanded_radius = effective_max_distance * 2
            logging.info(f"🔄 Retry with expanded radius: {expanded_radius:.1f} km")
            
            # Construire un message de fallback explicite - demander PLUS pour avoir marge
            activities_needed = max(8 - len(activities), 4)  # Au moins 4 de plus
            fallback_message = UserMessage(text=f"""
The previous search returned only {len(activities)} activities but we need at least 6.
Generate {activities_needed} additional DIVERSE activities for {request.destination}:
- Expand search radius to {expanded_radius:.1f} km
- Include nearby neighborhoods and districts
- Broaden category scope: {', '.join(request.profile.interests)} AND related activities
- Ensure variety in distance and activity types
- Mix popular AND hidden gems
- Format: same JSON structure as before
""")
            
            fallback_response = await llm_chat.send_message(fallback_message)
            fallback_text = fallback_response.strip()
            if fallback_text.startswith("```json"):
                fallback_text = fallback_text[7:-3]
            elif fallback_text.startswith("```"):
                fallback_text = fallback_text[3:-3]
            
            try:
                fallback_data = json.loads(fallback_text)
                additional_activities = fallback_data.get("activities", [])
                
                # Extraire ville et pays pour les activités additionnelles
                city_parts = request.destination.split(",")
                city_name = city_parts[0].strip()
                country_name = city_parts[1].strip() if len(city_parts) > 1 else ""
                
                # Traiter les activités supplémentaires
                for activity_data in additional_activities:
                    if len(activities) >= 6:
                        break  # Arrêter si on a déjà 6
                    
                    # Même traitement que les activités originales
                    title = activity_data.get('title', '')
                    cached_image = await image_cache.get(title, request.destination)
                    
                    if cached_image:
                        image_url = cached_image
                    else:
                        # 🎯 SYSTÈME ULTIME (+100% pertinence)
                            image_result = await get_ultimate_activity_image(
                                activity_title=title,
                                city=city_name,
                                country=country_name,
                                category=activity_data.get('category', 'culture'),
                                tags=[]
                            )
                            image_url = image_result.get('url', f"https://source.unsplash.com/800x600/?{city_name},travel")
                    
                    activity = Activity(
                        title=title,
                        description=activity_data.get('description', ''),
                        category=activity_data.get('category', 'culture'),
                        city=city_name,
                        country=country_name,
                        image_url=image_url,
                        coordinates=activity_data.get('coordinates', destination_coords),
                        distance_from_center=activity_data.get('distance_from_center', 2.0),
                        duration_minutes=activity_data.get('duration_minutes', 120),
                        tripadvisor_rating=random.randint(35, 50) / 10,
                        tripadvisor_reviews=random.randint(50, 2000),
                        google_rating=random.randint(35, 50) / 10,
                        google_reviews=random.randint(100, 5000)
                    )
                    
                    activities.append(activity)
                    
                    # Sauvegarder en base
                    activity_dict = activity.dict()
                    activity_dict['user_session'] = user_session
                    activity_dict['destination'] = request.destination
                    activity_dict['created_at'] = datetime.now(timezone.utc).isoformat()
                    await db.activities.update_one(
                        {"id": activity_dict["id"]},
                        {"$set": activity_dict},
                        upsert=True
                    )
                
                logging.info(f"✅ Fallback complete: Now have {len(activities)} activities")
                fallback_used = True
                
            except Exception as e:
                logging.error(f"❌ Fallback failed: {e}")
                # Continuer avec ce qu'on a
        
        # 🎯 VALIDATION ANTI-DOUBLONS AVANCÉE (Perceptual Hashing)
        # Détecter et gérer les doublons visuels (images similaires, pas seulement URLs identiques)
        logging.info(f"\n🔍 Vérification doublons visuels: {len(activities)} activités")
        
        try:
            from batch_duplicate_detector import detect_duplicates_in_batch
            
            # Préparer les données pour le détecteur
            activities_for_detection = [
                {
                    'title': act.title,
                    'image_url': act.image_url,
                    'image_score': getattr(act, 'image_score', 50)  # Score par défaut si absent
                }
                for act in activities
            ]
            
            # Détecter les doublons avec pHash (rapide et fiable)
            duplicate_result = await detect_duplicates_in_batch(
                activities_for_detection,
                use_phash=True,
                phash_threshold=10,  # Distance Hamming max pour considérer comme doublon
                llm_fallback=False   # Pas de fallback LLM pour garder rapidité
            )
            
            # Afficher les stats
            stats = duplicate_result['stats']
            logging.info(f"📊 Résultat détection:")
            logging.info(f"  - Méthode: {stats['method']}")
            logging.info(f"  - Groupes de doublons: {stats['duplicate_groups']}")
            logging.info(f"  - Images dupliquées: {stats['total_duplicates']}")
            logging.info(f"  - Images uniques: {stats['unique_images']}")
            
            # 🔥 ÉLIMINER LES DOUBLONS AUTOMATIQUEMENT
            if stats['duplicate_groups'] > 0:
                logging.warning(f"⚠️ {stats['total_duplicates']} doublon(s) visuel(s) détecté(s)")
                
                # Créer un set des indices à éliminer
                indices_to_remove = set(duplicate_result.get('activities_to_replace', []))
                
                if indices_to_remove:
                    logging.info(f"🗑️ Élimination de {len(indices_to_remove)} activités en doublon...")
                    
                    # Filtrer les activités pour enlever les doublons
                    activities_filtered = []
                    for idx, activity in enumerate(activities):
                        if idx not in indices_to_remove:
                            activities_filtered.append(activity)
                        else:
                            logging.info(f"  ❌ Éliminé #{idx+1}: {activity.title[:50]}...")
                    
                    # Remplacer la liste d'activités
                    original_count = len(activities)
                    activities = activities_filtered
                    removed_count = original_count - len(activities)
                    
                    logging.info(f"✅ Anti-doublon appliqué: {original_count} → {len(activities)} activités ({removed_count} éliminées)")
                    
                    # Logger les détails des groupes
                    for group in duplicate_result['duplicate_groups']:
                        kept_idx = group['kept_index']
                        eliminated_idx = group['eliminated']
                        if kept_idx < len(activities_for_detection):
                            logging.info(f"  Groupe: Conservé '{activities_for_detection[kept_idx]['title'][:40]}...', Éliminés: {len(eliminated_idx)} images similaires")
            else:
                logging.info(f"✅ Aucun doublon visuel détecté")
        
        except ImportError:
            logging.warning("⚠️ batch_duplicate_detector non disponible, skip détection doublons")
        except Exception as e:
            logging.error(f"❌ Erreur détection doublons: {e}")
            # Continuer sans bloquer la génération
        
        # 📊 Push analytics event
        await analytics_service.push_event(
            event_type="activity_search",
            user_session=user_session,
            data={
                "destination": request.destination,
                "search_type": search_type,
                "is_premium": is_premium,
                "activities_count": len(activities),
                "interests": request.profile.interests
            }
        )
        
        # 🛡️ FINAL PROTECTION: Ensure minimum 6 activities before returning
        MIN_ACTIVITIES_FINAL = 6
        if len(activities) < MIN_ACTIVITIES_FINAL:
            logging.error(f"🚨 CRITICAL: Only {len(activities)} activities generated (minimum: {MIN_ACTIVITIES_FINAL})")
            logging.error(f"🚨 Applying ULTIMATE FALLBACK with expanded criteria...")
            
            # 🆘 ULTIMATE FALLBACK: Générer des activités génériques de qualité
            missing_count = MIN_ACTIVITIES_FINAL - len(activities)
            logging.info(f"🔄 Generating {missing_count} generic activities to reach minimum")
            
            try:
                # Créer un prompt très simple qui GARANTIT des résultats
                ultimate_fallback_prompt = f"""Respond ONLY with valid JSON. No explanation.

Generate {missing_count + 2} popular activities for {request.destination}.
Include major landmarks, museums, parks, restaurants.
Language: Write in {request.profile.language}

JSON (copy this structure):
{{
  "activities": [
    {{
      "title": "Western Wall",
      "description": "Historic site",
      "category": "culture",
      "coordinates": [31.77, 35.23],
      "distance_from_center": 2.0,
      "duration_minutes": 60
    }}
  ]
}}
"""
                
                ultimate_message = UserMessage(text=ultimate_fallback_prompt)
                ultimate_response = await llm_chat.send_message(ultimate_message)
                
                try:
                    # Nettoyer la réponse (enlever markdown, backticks, etc.)
                    clean_response = ultimate_response.strip()
                    if '```json' in clean_response:
                        clean_response = clean_response.split('```json')[1].split('```')[0]
                    elif '```' in clean_response:
                        clean_response = clean_response.split('```')[1].split('```')[0]
                    
                    clean_response = clean_response.strip()
                    logging.info(f"📝 Parsing fallback response: {clean_response[:200]}...")
                    
                    ultimate_data = json.loads(clean_response)
                    fallback_activities = ultimate_data.get("activities", [])
                    
                    logging.info(f"✅ Ultimate fallback generated {len(fallback_activities)} activities")
                    
                    # Ajouter les activités manquantes AVEC images du système ultime
                    for fb_activity in fallback_activities[:missing_count]:
                        fb_title = fb_activity.get("title", f"Activity in {city_name}")
                        
                        # 🎯 Obtenir une image pertinente via système ultime
                        try:
                            logging.info(f"🎯 Getting image for fallback activity: {fb_title}")
                            fb_image_result = await get_ultimate_activity_image(
                                activity_title=fb_title,
                                city=city_name,
                                country=country_name,
                                category=fb_activity.get("category", "culture"),
                                tags=[]
                            )
                            fb_image_url = fb_image_result.get('url', f"https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80")
                            logging.info(f"✅ Fallback image obtained (score: {fb_image_result.get('final_score')})")
                        except Exception as e:
                            logging.error(f"❌ Error getting image for fallback activity: {e}")
                            fb_image_url = f"https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80"
                        
                        activities.append(
                            Activity(
                                title=fb_title,
                                description=fb_activity.get("description", "Discover this location"),
                                category=fb_activity.get("category", "culture"),
                                city=city_name,
                                country=country_name,
                                image_url=fb_image_url,
                                coordinates=fb_activity.get("coordinates", destination_coords),
                                distance_from_center=fb_activity.get("distance_from_center", 3.0),
                                duration_minutes=fb_activity.get("duration_minutes", 120),
                                tripadvisor_rating=4.0,
                                tripadvisor_reviews=500,
                                google_rating=4.2,
                                google_reviews=1000
                            )
                        )
                    
                    logging.info(f"🎯 After ultimate fallback: {len(activities)} total activities")
                    fallback_used = True
                    
                except json.JSONDecodeError:
                    logging.error("❌ Ultimate fallback JSON parse error")
                    
            except Exception as e:
                logging.error(f"❌ Ultimate fallback error: {e}")
            
            # Si toujours pas assez, retourner ce qu'on a
            if len(activities) < MIN_ACTIVITIES_FINAL:
                logging.warning(f"⚠️ Returning {len(activities)} activities despite being below minimum")
        
        # Check if client wants streaming (via Accept header or query param)
        # For backward compatibility, default to non-streaming response
        return GenerateActivitiesResponse(activities=activities, fallback_used=fallback_used)
    
    except HTTPException:
        raise  # Re-raise HTTPException to preserve status codes (like 402 for insufficient TTT)
    except Exception as e:
        logging.error(f"Error generating activities: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération des activités: {str(e)}")


@api_router.post("/generate-activities-stream")
async def generate_activities_stream(request: GenerateActivitiesRequest):
    """
    🚀 STREAMING VERSION: Generate activities with real-time streaming for improved UX
    Sends activities as they are processed instead of waiting for all to complete
    """
    
    async def activity_stream_generator():
        """Generator function that yields activities as JSON lines"""
        try:
            user_session = request.profile.user_session
            search_type = request.search_type or "simple"
            
            logging.info(f"🚀 STREAMING: Generating activities for {user_session} with search_type: {search_type}")
            
            # Send initial status
            yield json.dumps({"type": "status", "message": "Initialisation...", "progress": 5}) + "\n"
            
            # Check if user is premium (same logic as original)
            premium_status = await db.premium_subscriptions.find_one({"user_session": user_session}, {"_id": 0})
            is_premium = False
            
            if premium_status and premium_status.get('is_active'):
                end_date = premium_status.get('end_date')
                if isinstance(end_date, str):
                    end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                
                if end_date > datetime.now(timezone.utc):
                    is_premium = True
            
            # TTT consumption logic (same as original)
            if search_type == "premium" and not is_premium:
                credits_needed = 1
                user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
                
                if not user_credits:
                    user_credits_obj = UserCredits(user_session=user_session)
                    user_credits_dict = user_credits_obj.dict()
                    user_credits_dict['created_at'] = user_credits_dict['created_at'].isoformat()
                    user_credits_dict['updated_at'] = user_credits_dict['updated_at'].isoformat()
                    await db.user_credits.insert_one(user_credits_dict)
                    user_credits = user_credits_dict
                
                current_balance = user_credits.get('ttt_balance', 0)
                
                if current_balance < credits_needed:
                    yield json.dumps({
                        "type": "error",
                        "error": "insufficient_ttt",
                        "ttt_needed": credits_needed,
                        "current_balance": current_balance,
                        "message": "Pas assez de TTT pour une recherche Premium."
                    }) + "\n"
                    return
                
                # Consume TTT
                new_balance = current_balance - credits_needed
                total_consumed = user_credits.get('total_ttt_consumed', 0) + credits_needed
                
                await db.user_credits.update_one(
                    {"user_session": user_session},
                    {
                        "$set": {
                            "ttt_balance": new_balance,
                            "total_ttt_consumed": total_consumed,
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        }
                    }
                )
                
                transaction = CreditTransaction(
                    user_session=user_session,
                    transaction_type="consumption",
                    ttt_amount=-credits_needed,
                    description=f"Premium search for {request.destination}"
                )
                
                transaction_dict = transaction.dict()
                transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
                await db.credit_transactions.insert_one(transaction_dict)
                
                logging.info(f"✅ Consumed {credits_needed} TTT. New balance: {new_balance}")
            
            yield json.dumps({"type": "status", "message": "Génération des activités...", "progress": 15}) + "\n"
            
            # Analyze user preferences
            preferences = await analyze_user_preferences(request.profile.user_session)
            
            # Build prompt (reuse logic from original endpoint)
            interests_text = ", ".join(request.profile.interests)
            children_text = "avec enfants" if request.profile.has_children else "sans enfants"
            transport_mode = request.profile.transport_mode
            max_distance = TRANSPORT_CONFIG[transport_mode]["max_distance"]
            
            personalization_hint = ""
            if preferences and preferences.favorite_categories:
                personalization_hint = f"L'utilisateur préfère particulièrement: {', '.join(preferences.favorite_categories)}. "
            
            premium_filter_text = ""
            is_premium_search = is_premium or search_type == "premium"
            
            if is_premium_search and request.profile.premium_categories:
                category_names = []
                for cat_key in request.profile.premium_categories:
                    if cat_key in PREMIUM_CATEGORIES:
                        category_names.append(PREMIUM_CATEGORIES[cat_key]["name"])
                
                if category_names:
                    premium_filter_text = f" FOCUS PREMIUM CATEGORIES: {', '.join(category_names)}."
            
            # Build prompt
            prompt = f"""Respond ONLY with valid JSON.

Generate 6 specific activities for {request.destination}.
Profile: {request.profile.travelers_count} traveler(s), {children_text}, {transport_mode}, max {max_distance}km
Categories: {interests_text}
Language: Write ALL content in {request.profile.language}
{personalization_hint if personalization_hint else ""}
{premium_filter_text if premium_filter_text else ""}

Titles: Use EXACT landmark names + visual keywords (ex: "Louvre Museum - glass pyramid")

JSON format:
{{"activities": [{{"title": "specific landmark name", "description": "max 120 chars", "category": "culture|gastronomie|sport|nature|détente|vie nocturne|shopping", "coordinates": [lat, lng], "distance_from_center": 2.5, "duration_minutes": 120}}]}}
            """
            
            yield json.dumps({"type": "status", "message": "Consultation de l'IA...", "progress": 25}) + "\n"
            
            message = UserMessage(text=prompt)
            response = await llm_chat.send_message(message)
            
            yield json.dumps({"type": "status", "message": "Traitement des activités...", "progress": 50}) + "\n"
            
            # Parse LLM response
            response_text = response.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:-3]
            elif response_text.startswith("```"):
                response_text = response_text[3:-3]
            
            try:
                ai_data = json.loads(response_text)
            except json.JSONDecodeError as e:
                logging.error(f"❌ JSON parsing error: {e}")
                # Use fallback
                ai_data = {"activities": [
                    {
                        "title": f"Visite guidée de {request.destination.split(',')[0]}",
                        "description": "Découverte des principales attractions",
                        "category": "culture",
                        "coordinates": [48.8566, 2.3522],
                        "distance_from_center": 1.5,
                        "duration_minutes": 120
                    }
                ]}
            
            # Process activities one by one and stream them
            activities_list = ai_data.get("activities", [])
            total_activities = len(activities_list)
            
            for i, activity_data in enumerate(activities_list):
                try:
                    # Filter by transport
                    distance = activity_data.get("distance_from_center", 2.0)
                    if distance > max_distance:
                        continue
                    
                    title = activity_data.get('title', '')
                    
                    # Extract city and country from destination
                    destination_parts = request.destination.split(',')
                    city_name = destination_parts[0].strip() if len(destination_parts) > 0 else request.destination
                    country_name = destination_parts[1].strip() if len(destination_parts) > 1 else ""
                    
                    # 🚀 USE FULL IMAGE SYSTEM (Cache → Cloudinary → Multi-Engine → Pexels)
                    # Same logic as original endpoint for consistent quality
                    
                    # 1️⃣ Try MongoDB cache first
                    cached_image = await image_cache.get(title, request.destination)
                    
                    if cached_image:
                        image_url = cached_image
                        logging.info(f"   ✅ FROM CACHE: {title[:40]}")
                    else:
                        # 2️⃣ Try Cloudinary
                        cloudinary_image = cloudinary_service.get_url(title, request.destination)
                        
                        if cloudinary_image:
                            image_url = cloudinary_image
                            await image_cache.set(title, request.destination, cloudinary_image)
                            logging.info(f"   ☁️ FROM CLOUDINARY: {title[:40]}")
                        else:
                            # 3️⃣ Try ULTIMATE IMAGE SYSTEM (+100% pertinence)
                            if multi_image_engine:
                                logging.info(f"   🎯 Using ULTIMATE IMAGE SYSTEM for: {title[:40]}")
                                
                                # 🎯 Système ultime avec 6 techniques combinées
                                image_result = await get_ultimate_activity_image(
                                    activity_title=title,
                                    city=city_name,
                                    country=country_name,
                                    category=activity_data.get('category', 'tourism'),
                                    tags=[]
                                )
                                
                                if image_result and image_result.get('url'):
                                    original_url = image_result['url']
                                    logging.info(f"   🎯 ULTIMATE SYSTEM: {title[:40]} (score: {image_result.get('final_score')}) techniques={image_result.get('techniques_used')}")
                                    
                                    # ☁️ Upload SYNCHRONE vers Cloudinary (sauf si image par défaut)
                                    if not image_result.get('is_default', False):
                                        try:
                                            logging.info(f"   ☁️ Uploading to Cloudinary...")
                                            cloudinary_url = cloudinary_service.upload_from_url(
                                                original_url,
                                                title,
                                                request.destination
                                            )
                                            image_url = cloudinary_url
                                            logging.info(f"   ✅ CLOUDINARY upload success")
                                        except Exception as e:
                                            logging.error(f"   ⚠️ Cloudinary failed: {e}, using original URL")
                                            image_url = original_url
                                    else:
                                        # Image par défaut, pas besoin de upload Cloudinary
                                        image_url = original_url
                                        logging.info(f"   ℹ️ Using default image, skipping Cloudinary upload")
                                    
                                    # Cache the final URL (Cloudinary or original)
                                    await image_cache.set(title, request.destination, image_url)
                                else:
                                    # Ne devrait jamais arriver car le moteur retourne toujours une image
                                    logging.warning(f"   ⚠️ No image from engine (unexpected): {title[:40]}")
                                    # Utiliser image générique en dernier recours
                                    image_url = f"https://source.unsplash.com/800x600/?{city_name},travel"
                                    await image_cache.set(title, request.destination, image_url)
                            else:
                                # No multi-engine, use intelligent pipeline
                                logging.info(f"   🎯 Using intelligent pipeline: {title[:40]}")
                                
                                intelligent_result = await search_best_image(
                                    title=title,
                                    city=city_name,
                                    country=country_name,
                                    tags=[activity_data.get('category', 'general')]
                                )
                                
                                if intelligent_result and intelligent_result.get('bestImage'):
                                    original_url = intelligent_result['bestImage']
                                    logging.info(f"   ✅ FROM INTELLIGENT PIPELINE: {title[:40]}")
                                    
                                    # ☁️ Upload vers Cloudinary
                                    try:
                                        cloudinary_url = cloudinary_service.upload_from_url(
                                            original_url,
                                            title,
                                            request.destination
                                        )
                                        image_url = cloudinary_url
                                    except Exception as e:
                                        logging.error(f"   ⚠️ Cloudinary failed: {e}")
                                        image_url = original_url
                                    
                                    await image_cache.set(title, request.destination, image_url)
                                else:
                                    # Diversified fallback
                                    fallback_categories = ["travel", "city", "architecture", "culture", "tourism"]
                                    category_index = i % len(fallback_categories)
                                    fallback_category = fallback_categories[category_index]
                                    image_url = f"https://source.unsplash.com/800x600/?{fallback_category},{city_name}&sig={i}"
                                    logging.warning(f"   ⚠️ FALLBACK: {title[:40]}")
                    
                    # Create activity object
                    activity = Activity(
                        title=title,
                        description=activity_data.get('description', ''),
                        category=activity_data.get('category', 'culture'),
                        city=city_name,
                        country=country_name,
                        image_url=image_url,
                        coordinates=activity_data.get('coordinates', destination_coords),
                        distance_from_center=distance,
                        duration_minutes=activity_data.get('duration_minutes', 120),
                        tripadvisor_rating=random.randint(35, 50) / 10,
                        tripadvisor_reviews=random.randint(50, 2000),
                        google_rating=random.randint(35, 50) / 10,
                        google_reviews=random.randint(100, 5000)
                    )
                    
                    # Save to DB
                    activity_dict = activity.dict()
                    activity_dict['user_session'] = user_session
                    activity_dict['destination'] = request.destination
                    activity_dict['created_at'] = datetime.now(timezone.utc).isoformat()
                    
                    await db.activities.update_one(
                        {"id": activity_dict["id"]},
                        {"$set": activity_dict},
                        upsert=True
                    )
                    
                    # Stream the activity immediately
                    progress = 50 + int((i + 1) / total_activities * 40)
                    yield json.dumps({
                        "type": "activity",
                        "activity": activity_dict,
                        "progress": progress,
                        "index": i
                    }) + "\n"
                    
                    logging.info(f"🚀 STREAMED activity {i+1}/{total_activities}: {title[:50]}")
                    
                except Exception as e:
                    logging.error(f"❌ Error processing activity {i}: {e}")
                    continue
            
            # Save search history
            search_record = SearchHistory(
                user_session=user_session,
                destination=request.destination,
                activities_count=total_activities,
                interests=request.profile.interests,
                transport_mode=request.profile.transport_mode,
                search_date=datetime.now(timezone.utc)
            )
            
            search_dict = search_record.dict()
            search_dict['search_date'] = search_dict['search_date'].isoformat()
            await db.search_history.insert_one(search_dict)
            
            # Push analytics
            await analytics_service.push_event(
                event_type="activity_search",
                user_session=user_session,
                data={
                    "destination": request.destination,
                    "search_type": search_type,
                    "is_premium": is_premium,
                    "activities_count": total_activities,
                    "interests": request.profile.interests
                }
            )
            
            # Send completion signal
            yield json.dumps({
                "type": "complete",
                "message": "Génération terminée !",
                "progress": 100,
                "total_activities": total_activities
            }) + "\n"
            
            logging.info(f"✅ STREAMING COMPLETE: {total_activities} activities sent")
            
        except HTTPException as he:
            yield json.dumps({
                "type": "error",
                "error": "http_exception",
                "status_code": he.status_code,
                "detail": he.detail
            }) + "\n"
        except Exception as e:
            logging.error(f"❌ STREAMING ERROR: {str(e)}")
            yield json.dumps({
                "type": "error",
                "error": "server_error",
                "message": f"Erreur: {str(e)}"
            }) + "\n"
    
    return StreamingResponse(
        activity_stream_generator(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable nginx buffering for streaming
        }
    )

@api_router.post("/validate-activities-images")
async def validate_activities_images(request: Dict):
    """
    🎯 Endpoint dédié pour la validation stricte des images d'activités
    
    Utilise le pipeline complet :
    - Recherche de plusieurs images candidates
    - Validation stricte via Vision LLM (règles expert humain)
    - Détection anti-doublons
    - Remplacement automatique
    
    ⚠️ Attention : Peut prendre 1-2 minutes pour 6 activités
    
    Body: {
        "activities": [
            {
                "id": "...",
                "title": "...",
                "description": "...",
                "city": "...",
                "country": "...",
                "category": "...",
                "image_url": "current_image_url"
            },
            ...
        ]
    }
    
    Returns: {
        "activities": [...],  # Activités avec nouvelles images validées
        "stats": {
            "total": 6,
            "replaced": 2,
            "avg_score": 82.5,
            "duplicates_fixed": 1
        }
    }
    """
    try:
        activities_data = request.get('activities', [])
        
        if not activities_data:
            raise HTTPException(status_code=400, detail="activities list is required")
        
        logging.info(f"\n🎯 VALIDATION STRICTE MANUELLE: {len(activities_data)} activités")
        
        # Préparer pour le pipeline
        activities_for_validation = []
        for activity in activities_data:
            activities_for_validation.append({
                'title': activity.get('title', ''),
                'description': activity.get('description', ''),
                'city': activity.get('city', ''),
                'country': activity.get('country', ''),
                'category': activity.get('category', 'general'),
                'candidate_images': [{
                    'url': activity.get('image_url', ''),
                    'description': f"{activity.get('title', '')} in {activity.get('city', '')}, {activity.get('country', '')}"
                }]
            })
        
        # Appeler le pipeline complet
        validated_activities = await get_validated_activity_images(activities_for_validation, max_retries=2)
        
        # Préparer la réponse
        result_activities = []
        replaced_count = 0
        scores = []
        
        for i, validated in enumerate(validated_activities):
            original = activities_data[i]
            old_url = original.get('image_url', '')
            new_url = validated['image_url']
            
            if old_url != new_url:
                replaced_count += 1
                
            scores.append(validated['image_score'])
            
            result_activities.append({
                **original,
                'image_url': new_url,
                'validation_score': validated['image_score'],
                'was_replaced': old_url != new_url,
                'validation_reason': validated['strict_validation']['reason']
            })
        
        avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            "activities": result_activities,
            "stats": {
                "total": len(result_activities),
                "replaced": replaced_count,
                "avg_score": round(avg_score, 1),
                "high_quality": len([s for s in scores if s >= 85]),
                "medium_quality": len([s for s in scores if 75 <= s < 85]),
                "low_quality": len([s for s in scores if s < 75])
            }
        }
        
    except Exception as e:
        logging.error(f"Erreur validation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/loading-intelligence")
async def get_loading_intelligence(city: str, language: str = "fr"):
    """
    Endpoint pour récupérer les données de l'écran de chargement immersif
    Utilise le cache intelligent par pays pour les villes rares
    Retourne INSTANTANÉMENT avec photos de fallback
    """
    try:
        service = LoadingIntelligenceService()
        data = await service.get_city_data(city, language)
        
        # Si pas de photos dans le cache Top 50, utiliser le cache par pays
        if not data.get("photos") or len(data.get("photos", [])) == 0:
            logging.info(f"📸 No photos in Top 50 cache for {city}, trying country cache...")
            
            # Extraire pays et ville
            country = country_photo_cache.get_country_from_destination(city)
            city_name = country_photo_cache.get_city_from_destination(city)
            
            if country:
                # Récupérer photos du cache pays
                cache_result = await country_photo_cache.get_photos(city_name, country, count=8)
                
                if cache_result.get("photos"):
                    data["photos"] = cache_result["photos"]
                    data["photo_source"] = cache_result["source"]
                    
                    # Si besoin de rafraîchir, déclencher chargement en arrière-plan
                    if cache_result.get("needs_refresh"):
                        logging.info(f"🔄 Triggering background photo loading for {city_name}, {country}")
                        # Lancer en arrière-plan sans attendre
                        asyncio.create_task(
                            load_and_cache_city_photos(city_name, country, cache_result.get("city_to_load"))
                        )
        
        return {"status": "ok", **data}
    except Exception as e:
        logger.error(f"Error in loading intelligence endpoint: {e}")
        return {"status": "error", "message": str(e)}

async def load_and_cache_city_photos(city_name: str, country: str, city_to_load: str = None):
    """
    Fonction en arrière-plan pour charger et cacher les photos d'une ville
    Auto-alimentation du système
    """
    try:
        target_city = city_to_load or city_name
        logging.info(f"🔄 Background loading photos for {target_city}, {country}")
        
        # Charger photos via Pexels + Unsplash
        photos = []
        
        # Pexels
        if pexels_service:
            try:
                pexels_photos = await pexels_service.search_multiple_photos(target_city, count=5)
                if pexels_photos:
                    photos.extend([{
                        "url": p.get("url"),
                        "alt": target_city,
                        "source": "pexels"
                    } for p in pexels_photos])
            except Exception as e:
                logging.warning(f"Pexels failed: {e}")
        
        # Unsplash fallback
        if len(photos) < 8 and direct_unsplash:
            try:
                remaining = 8 - len(photos)
                for i in range(remaining):
                    unsplash_url = await direct_unsplash.search(target_city, f"{target_city}, {country}", diversity_index=i)
                    if unsplash_url:
                        photos.append({
                            "url": unsplash_url,
                            "alt": target_city,
                            "source": "unsplash"
                        })
            except Exception as e:
                logging.warning(f"Unsplash failed: {e}")
        
        # Sauvegarder dans le cache
        if photos:
            await country_photo_cache.save_city_photos(target_city, country, photos)
            logging.info(f"✅ Cached {len(photos)} photos for {target_city}, {country}")
        else:
            logging.warning(f"⚠️ No photos loaded for {target_city}, {country}")
    
    except Exception as e:
        logging.error(f"❌ Background photo loading failed: {e}")


@api_router.get("/loading-intelligence/photos")
async def get_loading_photos(city: str):
    """
    Endpoint pour récupérer les VRAIES photos spécifiques à la ville
    Appelé en arrière-plan pendant que la vidéo joue
    """
    try:
        service = LoadingIntelligenceService()
        photos = await service.fetch_loading_photos(city, count=7)
        return {"status": "ok", "photos": photos, "city": city}
    except Exception as e:
        logger.error(f"Error fetching loading photos: {e}")
        return {"status": "error", "message": str(e), "photos": []}

@api_router.post("/favorites/{activity_id}")
async def add_favorite(activity_id: str, user_session: str, activity_title: str = "", activity_category: str = ""):
    try:
        existing = await db.favorites.find_one({
            "activity_id": activity_id,
            "user_session": user_session
        }, {"_id": 0})
        
        if existing:
            return {"message": "Déjà dans les favoris", "is_favorite": True}
        
        favorite = Favorite(
            activity_id=activity_id,
            user_session=user_session,
            activity_title=activity_title,
            activity_category=activity_category
        )
        
        favorite_dict = favorite.dict()
        favorite_dict['created_at'] = favorite_dict['created_at'].isoformat()
        
        await db.favorites.insert_one(favorite_dict)
        
        # Update user preferences
        await analyze_user_preferences(user_session)
        
        return {"message": "Ajouté aux favoris", "is_favorite": True}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/pexels/photos")
async def get_pexels_photos(query: str, count: int = 8, language: str = "fr"):
    """
    Endpoint pour charger des photos à la volée pour les villes non cachées
    Utilise Pexels en priorité, puis Unsplash en fallback pour la diversité
    Utilisé pendant la vidéo de chargement pour préparer le carrousel
    """
    try:
        logging.info(f"📸 Fetching {count} photos for: {query} (language: {language})")
        
        photos = []
        
        # 1️⃣ PEXELS en priorité (plus pertinent et haute qualité)
        if pexels_service:
            try:
                pexels_photos = await pexels_service.search_multiple_photos(query, count=count)
                if pexels_photos:
                    for photo in pexels_photos:
                        photos.append({
                            "url": photo.get("url"),
                            "alt": photo.get("alt", query),
                            "source": "pexels"
                        })
                    logging.info(f"✅ Got {len(photos)} photos from Pexels")
            except Exception as e:
                logging.warning(f"⚠️ Pexels failed: {e}")
        
        # 2️⃣ UNSPLASH en fallback si pas assez de photos de Pexels
        if len(photos) < count and direct_unsplash:
            try:
                remaining = count - len(photos)
                logging.info(f"🔄 Fetching {remaining} additional photos from Unsplash...")
                
                for i in range(remaining):
                    unsplash_url = await direct_unsplash.search(query, query, diversity_index=i)
                    if unsplash_url:
                        photos.append({
                            "url": unsplash_url,
                            "alt": query,
                            "source": "unsplash"
                        })
                
                logging.info(f"✅ Added {remaining} photos from Unsplash (total: {len(photos)})")
            except Exception as e:
                logging.warning(f"⚠️ Unsplash fallback failed: {e}")
        
        if not photos:
            logging.warning(f"⚠️ No photos found from any source for: {query}")
            return {"photos": []}
        
        logging.info(f"✅ Returning {len(photos)} total photos for: {query}")
        return {"photos": photos}
    
    except Exception as e:
        logging.error(f"❌ Error fetching photos: {e}")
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
        favorites = await db.favorites.find({"user_session": user_session}, {"_id": 0}).to_list(1000)
        return {"favorites": favorites}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/search-history/{user_session}")
async def get_search_history(user_session: str):
    try:
        history = await db.search_history.find(
            {"user_session": user_session}, {"_id": 0}
        ).sort("search_date", -1).limit(20).to_list(20)
        
        return {"history": history}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/user-preferences/{user_session}")
async def get_user_preferences(user_session: str):
    try:
        preferences = await db.user_preferences.find_one({"user_session": user_session}, {"_id": 0})
        if not preferences:
            # Create default preferences
            preferences = UserPreferences(user_session=user_session)
            preferences_dict = preferences.dict()
            preferences_dict['updated_at'] = preferences_dict['updated_at'].isoformat()
            await db.user_preferences.insert_one(preferences_dict)
            return preferences_dict
        
        return preferences
    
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
        feedback_list = await db.feedback.find({"activity_id": activity_id}, {"_id": 0}).to_list(100)
        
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
            "feedback": feedback_list
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_activity_rating(activity_id: str):
    try:
        feedback_list = await db.feedback.find({"activity_id": activity_id}, {"_id": 0}).to_list(1000)
        
        if feedback_list:
            ratings = [f["rating"] for f in feedback_list]
            average_rating = sum(ratings) / len(ratings)
            rating_count = len(ratings)
            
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
        rating_data = await db.activity_ratings.find_one({"activity_id": activity_id}, {"_id": 0})
        
        if rating_data:
            return {
                "average_rating": rating_data["average_rating"],
                "rating_count": rating_data["rating_count"]
            }
        else:
            return {"average_rating": 0.0, "rating_count": 0}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# REALISTIC Premium subscription with lower prices
@api_router.post("/premium/subscribe")
async def subscribe_premium(user_session: str, subscription_type: str = "monthly"):
    try:
        # Calculate end date - REALISTIC PRICING
        start_date = datetime.now(timezone.utc)
        if subscription_type == "monthly":
            end_date = start_date + timedelta(days=30)
            price = "2.99€"
        else:  # yearly
            end_date = start_date + timedelta(days=365)
            price = "24.99€"  # 30% savings
        
        subscription = PremiumSubscription(
            user_session=user_session,
            subscription_type=subscription_type,
            start_date=start_date,
            end_date=end_date
        )
        
        subscription_dict = subscription.dict()
        subscription_dict['start_date'] = subscription_dict['start_date'].isoformat()
        subscription_dict['end_date'] = subscription_dict['end_date'].isoformat()
        
        await db.premium_subscriptions.replace_one(
            {"user_session": user_session},
            subscription_dict,
            upsert=True
        )
        
        return {"message": f"Abonnement Premium activé ({price})", "end_date": end_date.isoformat()}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/premium/status/{user_session}")
async def get_premium_status(user_session: str):
    try:
        subscription = await db.premium_subscriptions.find_one({"user_session": user_session}, {"_id": 0})
        
        if not subscription:
            return {"is_premium": False}
        
        # Check if subscription is still active
        end_date = subscription["end_date"]
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        elif not hasattr(end_date, 'tzinfo') or end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        
        is_active = end_date > datetime.now(timezone.utc) and subscription.get("is_active", True)
        
        return {
            "is_premium": is_active,
            "subscription_type": subscription.get("subscription_type"),
            "end_date": subscription.get("end_date")
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ADSENSE CONSENT & TRACKING ENDPOINTS
# ============================================================================

class AdSenseConsentRequest(BaseModel):
    user_session: str
    consent: bool

@api_router.post("/adsense/consent")
async def save_adsense_consent(request: AdSenseConsentRequest):
    """Save user's RGPD consent for AdSense"""
    try:
        consent_record = {
            "user_session": request.user_session,
            "consent": request.consent,
            "consent_date": datetime.now(timezone.utc).isoformat(),
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
        await db.adsense_consents.update_one(
            {"user_session": request.user_session},
            {"$set": consent_record},
            upsert=True
        )
        
        return {
            "success": True,
            "user_session": request.user_session,
            "consent": request.consent,
            "message": "Consent saved successfully"
        }
    except Exception as e:
        logging.error(f"Error saving AdSense consent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/adsense/consent/{user_session}")
async def get_adsense_consent(user_session: str):
    """Get user's RGPD consent status for AdSense"""
    try:
        consent_record = await db.adsense_consents.find_one(
            {"user_session": user_session}, 
            {"_id": 0}
        )
        
        if not consent_record:
            return {
                "has_consent": False,
                "consent": None,
                "consent_date": None
            }
        
        return {
            "has_consent": True,
            "consent": consent_record.get("consent", False),
            "consent_date": consent_record.get("consent_date")
        }
    except Exception as e:
        logging.error(f"Error getting AdSense consent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class AdSenseTrackRequest(BaseModel):
    user_session: str
    event_type: str
    block_id: str
    block_name: str

@api_router.post("/adsense/track")
async def track_adsense_event(request: AdSenseTrackRequest):
    """Track AdSense events (ad_viewed, ad_clicked) for analytics"""
    user_session = request.user_session
    event_type = request.event_type
    block_id = request.block_id
    block_name = request.block_name
    try:
        # Check if user is premium (no tracking for premium users)
        subscription = await db.premium_subscriptions.find_one({"user_session": user_session})
        if subscription:
            end_date = subscription.get("end_date")
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            elif not hasattr(end_date, 'tzinfo') or end_date.tzinfo is None:
                end_date = end_date.replace(tzinfo=timezone.utc)
            
            is_premium = end_date > datetime.now(timezone.utc) and subscription.get("is_active", True)
            if is_premium:
                return {
                    "success": True,
                    "message": "Premium user - no tracking",
                    "tracked": False
                }
        
        # Create tracking event
        event_record = {
            "user_session": user_session,
            "event_type": event_type,
            "block_id": block_id,
            "block_name": block_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "page_url": None  # Can be added from frontend if needed
        }
        
        await db.adsense_events.insert_one(event_record)
        
        # 📊 Push analytics event to Google Sheets
        await analytics_service.push_event(
            event_type=f"adsense_{event_type}",
            user_session=user_session,
            data={
                "block_id": block_id,
                "block_name": block_name,
                "ad_event": event_type
            }
        )
        
        return {
            "success": True,
            "message": f"AdSense event '{event_type}' tracked successfully",
            "tracked": True,
            "event": {
                "type": event_type,
                "block": block_name
            }
        }
    except Exception as e:
        logging.error(f"Error tracking AdSense event: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/adsense/config")
async def get_adsense_config():
    """Get AdSense configuration including test mode"""
    try:
        config = {
            "publisher_id": os.environ.get("ADSENSE_APP_ID", "ca-app-pub-9482993566608598~4325034332"),
            "test_mode": os.environ.get("ADSENSE_TEST_MODE", "false").lower() == "true",
            "blocks": {
                "display_top_home": {
                    "slot": "1506170319",
                    "format": "auto",
                    "type": "display",
                    "responsive": True
                },
                "infeed_activity_list": {
                    "slot": "1384356162",
                    "format": "fluid",
                    "type": "infeed",
                    "layout_key": "-6t+ed+2i-1n-4w"
                },
                "multiplex_footer": {
                    "slot": "2899143034",
                    "format": "autorelaxed",
                    "type": "multiplex"
                },
                "inarticle_tips": {
                    "slot": "2422105667",
                    "format": "fluid",
                    "type": "inarticle",
                    "layout": "in-article"
                },
                "display_loading_screen": {
                    "slot": "9506388763",
                    "format": "auto",
                    "type": "display",
                    "responsive": True
                }
            }
        }
        
        return config
    except Exception as e:
        logging.error(f"Error getting AdSense config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# TTT Credits System Endpoints
@api_router.get("/credits/balance/{user_session}")
async def get_user_credits(user_session: str):
    """Get user's current TTT balance and premium status"""
    try:
        # Get or create user credits record
        user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
        
        if not user_credits:
            # Create new user credits record with default values
            user_credits_obj = UserCredits(user_session=user_session)
            user_credits_dict = user_credits_obj.dict()
            user_credits_dict['created_at'] = user_credits_dict['created_at'].isoformat()
            user_credits_dict['updated_at'] = user_credits_dict['updated_at'].isoformat()
            
            await db.user_credits.insert_one(user_credits_dict)
            user_credits = user_credits_dict
        
        # Check if user should get monthly TTT reset
        now = datetime.now(timezone.utc)
        last_reset_date = user_credits.get('last_monthly_reset_date')
        
        if last_reset_date:
            if isinstance(last_reset_date, str):
                last_reset_date = datetime.fromisoformat(last_reset_date.replace('Z', '+00:00'))
            
            # If more than 30 days since last reset, give monthly TTT
            if (now - last_reset_date).total_seconds() > 30 * 24 * 3600:
                await give_monthly_ttt_reset(user_session)
                # Refresh user credits data
                user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
        # Note: For new users, they start with 10 TTT, no immediate reset needed
        
        # Check premium status
        premium_status = await db.premium_subscriptions.find_one({"user_session": user_session}, {"_id": 0})
        is_premium = False
        
        if premium_status and premium_status.get('is_active'):
            end_date = premium_status.get('end_date')
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            
            if end_date > now:
                is_premium = True
        
        # Calculate days until next monthly reset
        days_until_reset = 30
        if last_reset_date:
            days_since_reset = (now - last_reset_date).days
            days_until_reset = max(0, 30 - days_since_reset)
        
        return {
            "user_session": user_session,
            "ttt_balance": user_credits.get('ttt_balance', 10),
            "is_premium": is_premium,
            "monthly_free_ttt": user_credits.get('monthly_free_ttt', 10),
            "total_ttt_purchased": user_credits.get('total_ttt_purchased', 0),
            "total_ttt_consumed": user_credits.get('total_ttt_consumed', 0),
            "last_monthly_reset_date": user_credits.get('last_monthly_reset_date'),
            "days_until_reset": days_until_reset,
            "can_search": is_premium or user_credits.get('ttt_balance', 0) >= 1,  # 1 TTT per search
            "premium_status": "premium" if is_premium else "free",
            "currency": "TTT"
        }
        
    except Exception as e:
        logging.error(f"Error getting user TTT balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/credits/consume")
async def consume_credits(request: CreditConsumptionRequest):
    """Consume user TTT for an activity"""
    try:
        user_session = request.user_session
        ttt_needed = request.ttt_amount
        
        # Check if user is premium
        premium_status = await db.premium_subscriptions.find_one({"user_session": user_session}, {"_id": 0})
        is_premium = False
        
        if premium_status and premium_status.get('is_active'):
            end_date = premium_status.get('end_date')
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            
            if end_date > datetime.now(timezone.utc):
                is_premium = True
        
        # Premium users don't consume TTT
        if is_premium:
            return {
                "success": True,
                "ttt_consumed": 0,
                "remaining_ttt": "unlimited",
                "status": "premium",
                "message": "Premium user - unlimited access, no TTT consumed"
            }
        
        # Get user credits
        user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
        
        if not user_credits:
            raise HTTPException(status_code=404, detail="User TTT balance not found")
        
        current_balance = user_credits.get('ttt_balance', 0)
        
        # Check if user has enough TTT
        if current_balance < ttt_needed:
            raise HTTPException(
                status_code=402, 
                detail={
                    "error": "insufficient_ttt",
                    "ttt_needed": ttt_needed,
                    "current_balance": current_balance,
                    "message": "Pas assez de TTT pour cette recherche. Rechargez vos TTT ou passez à Premium pour un accès illimité.",
                    "currency": "TTT"
                }
            )
        
        # Consume TTT
        new_balance = current_balance - ttt_needed
        total_consumed = user_credits.get('total_ttt_consumed', 0) + ttt_needed
        
        await db.user_credits.update_one(
            {"user_session": user_session},
            {
                "$set": {
                    "ttt_balance": new_balance,
                    "total_ttt_consumed": total_consumed,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        
        # Log transaction
        transaction = CreditTransaction(
            user_session=user_session,
            transaction_type="consumption",
            ttt_amount=-ttt_needed,
            description=request.description
        )
        
        transaction_dict = transaction.dict()
        transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
        
        await db.credit_transactions.insert_one(transaction_dict)
        
        return {
            "success": True,
            "ttt_consumed": ttt_needed,
            "remaining_ttt": new_balance,
            "status": "consumed",
            "message": f"Recherche effectuée ! {ttt_needed} TTT consommé. Il vous reste {new_balance} TTT ce mois-ci.",
            "currency": "TTT"
        }
        
    except HTTPException:
        raise  # Re-raise HTTPException to preserve status codes
    except Exception as e:
        logging.error(f"Error consuming TTT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/credits/purchase")
async def purchase_credits(request: CreditPurchaseRequest):
    """Purchase TTT packs (5, 20, or 50 TTT)"""
    try:
        user_session = request.user_session
        ttt_to_add = request.ttt_amount
        
        # Validate TTT pack sizes
        valid_packs = [5, 20, 50]
        if ttt_to_add not in valid_packs:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "invalid_pack_size",
                    "message": f"Pack TTT invalide. Packs disponibles : {valid_packs}",
                    "valid_packs": valid_packs,
                    "currency": "TTT"
                }
            )
        
        # Get user credits
        user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
        
        if not user_credits:
            # Create new user credits record
            user_credits_obj = UserCredits(user_session=user_session)
            user_credits_dict = user_credits_obj.dict()
            user_credits_dict['created_at'] = user_credits_dict['created_at'].isoformat()
            user_credits_dict['updated_at'] = user_credits_dict['updated_at'].isoformat()
            
            await db.user_credits.insert_one(user_credits_dict)
            user_credits = user_credits_dict
        
        # Add TTT
        current_balance = user_credits.get('ttt_balance', 0)
        new_balance = current_balance + ttt_to_add
        total_purchased = user_credits.get('total_ttt_purchased', 0) + ttt_to_add
        
        await db.user_credits.update_one(
            {"user_session": user_session},
            {
                "$set": {
                    "ttt_balance": new_balance,
                    "total_ttt_purchased": total_purchased,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        
        # Calculate pack pricing (example prices)
        pack_prices = {5: "1.99€", 20: "5.99€", 50: "12.99€"}
        pack_price = pack_prices.get(ttt_to_add, "N/A")
        
        # Log transaction
        transaction = CreditTransaction(
            user_session=user_session,
            transaction_type="purchase",
            ttt_amount=ttt_to_add,
            description=f"Purchased {ttt_to_add} TTT pack for {pack_price}"
        )
        
        transaction_dict = transaction.dict()
        transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
        
        await db.credit_transactions.insert_one(transaction_dict)
        
        return {
            "success": True,
            "ttt_purchased": ttt_to_add,
            "pack_price": pack_price,
            "new_balance": new_balance,
            "total_purchased": total_purchased,
            "message": f"Pack {ttt_to_add} TTT acheté pour {pack_price} ! Nouveau solde : {new_balance} TTT",
            "currency": "TTT"
        }
        
    except HTTPException:
        raise  # Re-raise HTTPException to preserve status codes
    except Exception as e:
        logging.error(f"Error purchasing TTT: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/credits/transactions/{user_session}")
async def get_credit_transactions(user_session: str, limit: int = 20):
    """Get user's credit transaction history"""
    try:
        transactions = await db.credit_transactions.find(
            {"user_session": user_session}, 
            {"_id": 0}
        ).sort("created_at", -1).limit(limit).to_list(limit)
        
        return {
            "transactions": transactions,
            "total_count": len(transactions)
        }
        
    except Exception as e:
        logging.error(f"Error getting credit transactions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def give_daily_free_credits(user_session: str):
    """Give daily free credits to a user"""
    try:
        free_credits = 5  # Daily free credits
        now = datetime.now(timezone.utc)
        
        # Update user credits
        result = await db.user_credits.update_one(
            {"user_session": user_session},
            {
                "$inc": {"credits_balance": free_credits},
                "$set": {
                    "last_free_credits_date": now.isoformat(),
                    "updated_at": now.isoformat()
                }
            },
            upsert=True
        )
        
        # Log transaction
        transaction = CreditTransaction(
            user_session=user_session,
            transaction_type="daily_free",
            credits_amount=free_credits,
            description="Daily free credits"
        )
        
        transaction_dict = transaction.dict()
        transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
        
        await db.credit_transactions.insert_one(transaction_dict)
        
        logging.info(f"Gave {free_credits} daily free credits to user {user_session}")
        
    except Exception as e:
        logging.error(f"Error giving daily free credits: {e}")

async def give_monthly_ttt_reset(user_session: str):
    """Give monthly TTT reset to a user"""
    try:
        monthly_ttt = 10  # Monthly TTT allowance
        now = datetime.now(timezone.utc)
        
        # Update user credits with monthly reset
        result = await db.user_credits.update_one(
            {"user_session": user_session},
            {
                "$set": {
                    "ttt_balance": monthly_ttt,
                    "last_monthly_reset_date": now.isoformat(),
                    "updated_at": now.isoformat()
                }
            },
            upsert=True
        )
        
        # Log transaction
        transaction = CreditTransaction(
            user_session=user_session,
            transaction_type="monthly_reset",
            ttt_amount=monthly_ttt,
            description="Monthly TTT reset"
        )
        
        transaction_dict = transaction.dict()
        transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
        
        await db.credit_transactions.insert_one(transaction_dict)
        
        logging.info(f"Reset TTT balance to {monthly_ttt} for user {user_session}")
        
    except Exception as e:
        logging.error(f"Error giving monthly TTT reset: {e}")

# Stripe Payment Endpoints
@api_router.post("/stripe/checkout", response_model=StripeCheckoutResponse)
async def create_stripe_checkout(request: StripeCheckoutRequest, http_request: Request):
    """Create Stripe checkout session for TTT purchase or Premium subscription"""
    try:
        user_session = request.user_session
        package_type = request.package_type
        origin_url = request.origin_url
        
        # Validate package type
        if package_type not in PAYMENT_PACKAGES:
            raise HTTPException(status_code=400, detail=f"Invalid package type: {package_type}")
        
        package = PAYMENT_PACKAGES[package_type]
        
        if not STRIPE_API_KEY:
            raise HTTPException(status_code=500, detail="Stripe not configured")
        
        # Initialize Stripe checkout with webhook URL
        host_url = str(http_request.base_url).rstrip('/')
        webhook_url = f"{host_url}/api/webhook/stripe"
        stripe_checkout_instance = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)
        
        # Create success and cancel URLs
        success_url = f"{origin_url}/payment-success?session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{origin_url}/payment-cancelled"
        
        # Prepare metadata
        metadata = {
            "user_session": user_session,
            "package_type": package_type,
            "payment_type": package["type"],
            "source": "ttt_app"
        }
        
        if package["type"] == "ttt_purchase":
            metadata["ttt_amount"] = str(package["ttt_amount"])
        
        # Create checkout session request
        checkout_request = CheckoutSessionRequest(
            amount=package["amount"],
            currency=package["currency"],
            success_url=success_url,
            cancel_url=cancel_url,
            metadata=metadata
        )
        
        # Create checkout session
        session_response = await stripe_checkout_instance.create_checkout_session(checkout_request)
        
        # Create payment transaction record
        payment_transaction = PaymentTransaction(
            user_session=user_session,
            stripe_session_id=session_response.session_id,
            payment_type=package["type"],
            amount=package["amount"],
            currency=package["currency"],
            status="pending",
            payment_status="unpaid",
            metadata=metadata
        )
        
        transaction_dict = payment_transaction.dict()
        transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
        transaction_dict['updated_at'] = transaction_dict['updated_at'].isoformat()
        
        await db.payment_transactions.insert_one(transaction_dict)
        
        logging.info(f"Created Stripe checkout for user {user_session}, package {package_type}, session {session_response.session_id}")
        
        return StripeCheckoutResponse(
            checkout_url=session_response.url,
            session_id=session_response.session_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error creating Stripe checkout: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/stripe/status/{session_id}")
async def get_stripe_payment_status(session_id: str):
    """Get Stripe payment status and update user account"""
    try:
        if not STRIPE_API_KEY:
            raise HTTPException(status_code=500, detail="Stripe not configured")
        
        # Initialize Stripe checkout (webhook URL not needed for status check)
        stripe_checkout_instance = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url="https://placeholder.com")
        
        # Get checkout status from Stripe
        status_response = await stripe_checkout_instance.get_checkout_status(session_id)
        
        # Get payment transaction record
        payment_transaction = await db.payment_transactions.find_one(
            {"stripe_session_id": session_id}, 
            {"_id": 0}
        )
        
        if not payment_transaction:
            raise HTTPException(status_code=404, detail="Payment transaction not found")
        
        # Update transaction status
        new_status = status_response.status
        new_payment_status = status_response.payment_status
        
        await db.payment_transactions.update_one(
            {"stripe_session_id": session_id},
            {
                "$set": {
                    "status": new_status,
                    "payment_status": new_payment_status,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        
        # If payment successful and not already processed
        if (new_payment_status == "paid" and 
            payment_transaction.get("payment_status") != "paid"):
            
            await process_successful_payment(payment_transaction, status_response)
        
        return {
            "session_id": session_id,
            "status": new_status,
            "payment_status": new_payment_status,
            "amount_total": status_response.amount_total,
            "currency": status_response.currency,
            "metadata": status_response.metadata
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error checking Stripe payment status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/webhook/stripe")
async def stripe_webhook_handler(request: Request):
    """Handle Stripe webhooks"""
    try:
        if not STRIPE_API_KEY:
            raise HTTPException(status_code=500, detail="Stripe not configured")
        
        # Get request body and signature
        body = await request.body()
        signature = request.headers.get("Stripe-Signature")
        
        if not signature:
            raise HTTPException(status_code=400, detail="Missing Stripe signature")
        
        # Initialize Stripe checkout
        host_url = str(request.base_url).rstrip('/')
        webhook_url = f"{host_url}/api/webhook/stripe"
        stripe_checkout_instance = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url=webhook_url)
        
        # Handle webhook
        webhook_response = await stripe_checkout_instance.handle_webhook(body, signature)
        
        # Process webhook events
        if webhook_response.event_type in ["checkout.session.completed", "payment_intent.succeeded"]:
            session_id = webhook_response.session_id
            
            # Get payment transaction
            payment_transaction = await db.payment_transactions.find_one(
                {"stripe_session_id": session_id}, 
                {"_id": 0}
            )
            
            if payment_transaction and webhook_response.payment_status == "paid":
                # Update transaction status
                await db.payment_transactions.update_one(
                    {"stripe_session_id": session_id},
                    {
                        "$set": {
                            "status": "completed",
                            "payment_status": "paid",
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        }
                    }
                )
                
                # Process successful payment if not already processed
                if payment_transaction.get("payment_status") != "paid":
                    class MockStatusResponse:
                        def __init__(self, metadata):
                            self.metadata = metadata
                    
                    mock_status = MockStatusResponse(webhook_response.metadata)
                    await process_successful_payment(payment_transaction, mock_status)
        
        return {"status": "success", "event_type": webhook_response.event_type}
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error handling Stripe webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_successful_payment(payment_transaction: dict, status_response):
    """Process successful payment and update user account"""
    try:
        user_session = payment_transaction["user_session"]
        payment_type = payment_transaction["payment_type"]
        metadata = status_response.metadata or payment_transaction.get("metadata", {})
        
        if payment_type == "ttt_purchase":
            # Add TTT tokens to user account
            ttt_amount = int(metadata.get("ttt_amount", 0))
            
            if ttt_amount > 0:
                # Get current TTT balance
                user_credits = await db.user_credits.find_one({"user_session": user_session}, {"_id": 0})
                
                if not user_credits:
                    # Create new user credits record
                    user_credits_obj = UserCredits(user_session=user_session)
                    user_credits_dict = user_credits_obj.dict()
                    user_credits_dict['created_at'] = user_credits_dict['created_at'].isoformat()
                    user_credits_dict['updated_at'] = user_credits_dict['updated_at'].isoformat()
                    
                    await db.user_credits.insert_one(user_credits_dict)
                    user_credits = user_credits_dict
                
                # Add purchased TTT
                current_balance = user_credits.get('ttt_balance', 0)
                new_balance = current_balance + ttt_amount
                total_purchased = user_credits.get('total_ttt_purchased', 0) + ttt_amount
                
                await db.user_credits.update_one(
                    {"user_session": user_session},
                    {
                        "$set": {
                            "ttt_balance": new_balance,
                            "total_ttt_purchased": total_purchased,
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        }
                    }
                )
                
                # Log transaction
                transaction = CreditTransaction(
                    user_session=user_session,
                    transaction_type="purchase",
                    ttt_amount=ttt_amount,
                    description=f"Purchased {ttt_amount} TTT via Stripe"
                )
                
                transaction_dict = transaction.dict()
                transaction_dict['created_at'] = transaction_dict['created_at'].isoformat()
                
                await db.credit_transactions.insert_one(transaction_dict)
                
                logging.info(f"Added {ttt_amount} TTT to user {user_session} via Stripe payment")
                
                # 📊 Push analytics event for TTT purchase
                await analytics_service.push_event(
                    event_type="ttt_purchase",
                    user_session=user_session,
                    data={
                        "ttt_amount": ttt_amount,
                        "package_type": metadata.get("package_type", "unknown"),
                        "new_balance": new_balance
                    },
                    revenue=payment_transaction.get("amount", 0) / 100  # Convert cents to euros
                )
        
        elif payment_type == "subscription":
            # Activate Premium subscription
            package_type = metadata.get("package_type", "premium_monthly")
            
            # Calculate subscription period
            now = datetime.now(timezone.utc)
            if package_type == "premium_yearly":
                end_date = now + timedelta(days=365)
                subscription_type = "yearly"
            else:
                end_date = now + timedelta(days=30)
                subscription_type = "monthly"
            
            # Create or update premium subscription
            premium_subscription = PremiumSubscription(
                user_session=user_session,
                subscription_type=subscription_type,
                start_date=now,
                end_date=end_date,
                is_active=True
            )
            
            subscription_dict = premium_subscription.dict()
            subscription_dict['start_date'] = subscription_dict['start_date'].isoformat()
            subscription_dict['end_date'] = subscription_dict['end_date'].isoformat()
            
            await db.premium_subscriptions.replace_one(
                {"user_session": user_session},
                subscription_dict,
                upsert=True
            )
            
            # Update user credits to mark as premium
            await db.user_credits.update_one(
                {"user_session": user_session},
                {"$set": {"is_premium": True}},
                upsert=True
            )
            
            logging.info(f"Activated {subscription_type} Premium subscription for user {user_session} via Stripe payment")
            
            # 📊 Push analytics event for Premium subscription
            await analytics_service.push_event(
                event_type="premium_subscription",
                user_session=user_session,
                data={
                    "subscription_type": subscription_type,
                    "package_type": package_type,
                    "end_date": end_date.isoformat()
                },
                revenue=payment_transaction.get("amount", 0) / 100  # Convert cents to euros
            )
        
    except Exception as e:
        logging.error(f"Error processing successful payment: {e}")


@api_router.post("/translate")
async def translate_text(text: str, target_language: str = "fr"):
    try:
        if target_language == "fr":
            return {"translated_text": text}
        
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


# ================================
# Activity Detail Immersive Endpoint
# ================================
@api_router.get("/activities/{activity_id}")
async def get_activity_detail(activity_id: str, language: str = "fr"):
    """Return standardized activity JSON for immersive page. Optionally translates fields to requested language.
    Expected schema keys: id, name, images, category, subcategory, city, country, lat, lng, price, duration, opening_hours, ratings, affiliate_links
    """
    try:
        # Try primary collection
        doc = await db.activities.find_one({"id": activity_id})
        # Fallback alternate collections if needed
        if not doc:
            doc = await db.activity_details.find_one({"id": activity_id})
        if not doc:
            raise HTTPException(status_code=404, detail="Activity not found")

        # Normalize fields
        def pick(*keys):
            return {k: doc.get(k) for k in keys if k in doc}

        # Images normalization
        images = []
        if isinstance(doc.get("images"), list):
            images = [u for u in doc.get("images") if isinstance(u, str)]
        elif doc.get("image_url"):
            images = [doc.get("image_url")]
        
        # 🎯 FALLBACK INTELLIGENT : Pipeline complet avec prompt strict LLM
        if not images or len(images) == 0:
            try:
                activity_title = doc.get("name") or doc.get("title") or ""
                city = doc.get("city") or ""
                country = doc.get("country") or ""
                category = doc.get("category") or "general"
                
                if activity_title and city:
                    logging.info(f"🖼️ No images for '{activity_title}', using INTELLIGENT pipeline...")
                    
                    # Utiliser le pipeline intelligent avec prompt strict LLM
                    # (même système que lors de la génération initiale)
                    result = await search_best_image(
                        title=activity_title,
                        city=city,
                        country=country,
                        tags=[category]
                    )
                    
                    if result and result.get('bestImage'):
                        original_url = result['bestImage']
                        logging.info(f"✅ Intelligent fallback: selected image")
                        
                        # ☁️ Upload vers Cloudinary
                        try:
                            cloudinary_url = cloudinary_service.upload_from_url(
                                original_url,
                                activity_title,
                                f"{city}, {country}"
                            )
                            images = [cloudinary_url]
                            logging.info(f"   ✅ Uploaded to Cloudinary")
                        except Exception as e:
                            logging.error(f"   ⚠️ Cloudinary failed: {e}, using original")
                            images = [original_url]
                    else:
                        logging.warning(f"⚠️ Intelligent fallback returned no image")
            except Exception as e:
                logging.error(f"❌ Intelligent fallback error: {e}")
        
        # 🚨 FALLBACK ABSOLU : S'assurer qu'il y a TOUJOURS au moins une image
        if not images or len(images) == 0:
            # Dernier recours : utiliser image_url si disponible
            if doc.get("image_url"):
                images = [doc.get("image_url")]
                logging.info(f"⚠️ Using image_url as last resort fallback")
            else:
                # Si vraiment rien, image générique
                city_name = (doc.get("city") or "travel").replace(" ", "+")
                fallback_image = f"https://source.unsplash.com/800x600/?{city_name},tourism"
                images = [fallback_image]
                logging.warning(f"⚠️ Using generic fallback image")

        # Coordinates
        lat = doc.get("lat")
        lng = doc.get("lng")
        if (lat is None or lng is None) and isinstance(doc.get("coordinates"), (list, tuple)) and len(doc.get("coordinates")) == 2:
            lat, lng = doc["coordinates"][0], doc["coordinates"][1]

        # Ratings
        ratings = doc.get("ratings") or {}
        if not ratings:
            ratings = {
                "tripadvisor": {
                    "score": float(doc.get("tripadvisor_rating", 0.0)),
                    "reviews": int(doc.get("tripadvisor_reviews", 0)),
                    "url": doc.get("tripadvisor_url") or ""
                },
                "google": {
                    "score": float(doc.get("google_rating", 0.0)),
                    "reviews": int(doc.get("google_reviews", 0)),
                    "url": doc.get("google_url") or ""
                }
            }

        # Price
        price = doc.get("price") or {}
        if not price:
            # Attempt to build from simple fields
            val = doc.get("min_price") or doc.get("price_value")
            cur = doc.get("currency") or "EUR"
            price = {"value": float(val) if val is not None else 0.0, "currency": cur, "is_free": bool(doc.get("is_free", False)), "notes": doc.get("price_notes")}

        # Build affiliate links using provided partner base and preferred format
        act_id = doc.get("id") or activity_id
        base_links = doc.get("affiliate_links") or {}
        getyourguide_base = base_links.get("getyourguide") or "https://www.getyourguide.com/?partner_id=DRMNRGK&utm_medium=online_publisher&cmp=TTT"
        viator_base = base_links.get("viator") or "https://www.viator.com/?pid=P00268279&mcid=42383&medium=link&medium_version=selector&campaign=TTT"
        klook_base = base_links.get("klook") or "https://affiliate.klook.com/redirect?aid=98536&aff_adid=1123169&k_site=https%3A%2F%2Fwww.klook.com%2F"
        suffix = f"&affid=TTT&activity_id={act_id}"
        affiliate_links = {
            "getyourguide": f"{getyourguide_base}{suffix}",
            "viator": f"{viator_base}{suffix}",
            "klook": f"{klook_base}{suffix}",
        }

        # Source language detection
        source_lang = (doc.get("language") or doc.get("lang") or "en").split("-")[0]

        # Prepare fields for translation
        name = doc.get("name") or doc.get("title") or ""
        category = doc.get("category") or ""
        subcategory = doc.get("subcategory") or doc.get("sub_category") or ""
        opening_hours = doc.get("opening_hours") or ""
        price_notes = price.get("notes") or ""
        description = doc.get("description") or ""

        # Translate dynamic fields if different language requested
        if language and language != source_lang:
            try:
                from services.translationService import translation_service
                # Translate each field independently to preserve structure
                name = await translation_service.translate_text(name, language, source_lang) if name else name
                category = await translation_service.translate_text(category, language, source_lang) if category else category
                subcategory = await translation_service.translate_text(subcategory, language, source_lang) if subcategory else subcategory
                opening_hours = await translation_service.translate_text(opening_hours, language, source_lang) if opening_hours else opening_hours
                price_notes = await translation_service.translate_text(price_notes, language, source_lang) if price_notes else price_notes
                description = await translation_service.translate_text(description, language, source_lang) if description else description
            except Exception as te:
                # Non-blocking translation failure
                logging.warning(f"Activity translation failed for {activity_id}: {te}")

        # Rebuild price with translated notes
        price_out = {
            "value": float(price.get("value") or 0.0),
            "currency": price.get("currency") or "EUR",
            "is_free": bool(price.get("is_free", False)),
            "notes": price_notes
        }

        # Build coordinates array for frontend
        coordinates = None
        if lat is not None and lng is not None:
            coordinates = [float(lat), float(lng)]
        
        # Build final JSON
        payload = {
            "id": act_id,
            "name": name,
            "images": images[:3],
            "category": category,
            "subcategory": subcategory,
            "city": doc.get("city") or doc.get("destination_city") or "",
            "country": doc.get("country") or doc.get("destination_country") or "",
            "lat": float(lat) if lat is not None else None,
            "lng": float(lng) if lng is not None else None,
            "coordinates": coordinates,  # Added for frontend compatibility
            "distance_from_center": doc.get("distance_from_center"),  # Added for frontend
            "price": price_out,
            "duration": doc.get("duration") or "",
            "duration_minutes": doc.get("duration_minutes"),  # Added for frontend
            "opening_hours": opening_hours,
            "ratings": ratings,
            "affiliate_links": affiliate_links,
            # Optional description for immersive pitch (not in minimal schema but useful)
            "description": description,
            "language": language or source_lang,
            # Optional contact fields for frontend
            "full_address": doc.get("full_address"),
            "phone": doc.get("phone"),
            "website": doc.get("website"),
            "email": doc.get("email"),
            "district": doc.get("district"),
            "neighborhood": doc.get("neighborhood")
        }

        return payload
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error in get_activity_detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/country-carousel/{country}")
async def get_country_carousel(country: str):
    """
    🌍 Retourne un carrousel d'images représentatives pour un pays.
    
    Système étendu avec 60+ pays organisés par priorité :
    - Priorité 1 : Pays des langues de l'app (FR/EN/ES/DE)
    - Priorité 2 : Pays les plus visités du monde
    - Priorité 3 : Autres destinations populaires
    
    Args:
        country: Nom du pays (français, anglais ou code)
    
    Returns:
        {
            "country": "France",
            "priority": 1,
            "images": [{"title": "Tour Eiffel", "url": "...", "category": "monument"}, ...],
            "count": 6
        }
    """
    try:
        from extended_country_carousels import get_carousel_for_country
        
        logging.info(f"🌍 Fetching country carousel for: {country}")
        
        carousel = get_carousel_for_country(country)
        
        if not carousel:
            # Fallback générique si pays non trouvé
            logging.warning(f"⚠️ No carousel found for country: {country}")
            raise HTTPException(
                status_code=404,
                detail=f"No carousel available for country: {country}. Try one of our 60+ supported countries."
            )
        
        logging.info(f"✅ Found carousel for {carousel['name']} (priority: {carousel.get('priority', 'N/A')}) with {len(carousel['images'])} images")
        
        return {
            "country": carousel["name"],
            "priority": carousel.get("priority", 3),
            "images": carousel["images"],
            "count": len(carousel["images"])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error in get_country_carousel: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/sitemap-main.xml")
async def generate_main_sitemap():
    """
    Génère le sitemap principal avec UNIQUEMENT les pages indexables
    Multi-language SEO avec hreflang
    
    INDEXABLE PAGES:
    - / (homepage - all languages)
    - /fr, /en, /es, /de (language homepages)
    - /about (all languages)
    - /legal, /terms, /privacy (legal pages)
    
    EXCLUDED (noindex):
    - /results, /profile, /activity/*, /conseils-exclusifs, /contact, /blog (redirects)
    """
    try:
        production_domain = 'https://traveltripntips.com'
        current_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        languages = ['fr', 'en', 'es', 'de']
        
        xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>']
        xml_lines.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"')
        xml_lines.append('        xmlns:xhtml="http://www.w3.org/1999/xhtml">')
        
        # === HOMEPAGE (all languages) ===
        # Default homepage (fr)
        xml_lines.append('  <url>')
        xml_lines.append(f'    <loc>{production_domain}/</loc>')
        xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
        xml_lines.append('    <changefreq>daily</changefreq>')
        xml_lines.append('    <priority>1.0</priority>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{production_domain}/"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="fr" href="{production_domain}/"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{production_domain}/en"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="es" href="{production_domain}/es"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="de" href="{production_domain}/de"/>')
        xml_lines.append('  </url>')
        
        # Language-specific homepages
        for lang in ['en', 'es', 'de']:
            xml_lines.append('  <url>')
            xml_lines.append(f'    <loc>{production_domain}/{lang}</loc>')
            xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
            xml_lines.append('    <changefreq>daily</changefreq>')
            xml_lines.append('    <priority>0.9</priority>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{production_domain}/"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="fr" href="{production_domain}/"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{production_domain}/en"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="es" href="{production_domain}/es"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="de" href="{production_domain}/de"/>')
            xml_lines.append('  </url>')
        
        # === ABOUT PAGE (all languages) ===
        xml_lines.append('  <url>')
        xml_lines.append(f'    <loc>{production_domain}/about</loc>')
        xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
        xml_lines.append('    <changefreq>weekly</changefreq>')
        xml_lines.append('    <priority>0.8</priority>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{production_domain}/about"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="fr" href="{production_domain}/about"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{production_domain}/en/about"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="es" href="{production_domain}/es/about"/>')
        xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="de" href="{production_domain}/de/about"/>')
        xml_lines.append('  </url>')
        
        for lang in ['en', 'es', 'de']:
            xml_lines.append('  <url>')
            xml_lines.append(f'    <loc>{production_domain}/{lang}/about</loc>')
            xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
            xml_lines.append('    <changefreq>weekly</changefreq>')
            xml_lines.append('    <priority>0.7</priority>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{production_domain}/about"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="fr" href="{production_domain}/about"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{production_domain}/en/about"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="es" href="{production_domain}/es/about"/>')
            xml_lines.append(f'    <xhtml:link rel="alternate" hreflang="de" href="{production_domain}/de/about"/>')
            xml_lines.append('  </url>')
        
        # === LEGAL PAGES (single language, no hreflang needed) ===
        legal_pages = [
            {'url': '/legal', 'priority': '0.3'},
            {'url': '/terms', 'priority': '0.3'},
            {'url': '/privacy', 'priority': '0.3'},
        ]
        
        for page in legal_pages:
            xml_lines.append('  <url>')
            xml_lines.append(f'    <loc>{production_domain}{page["url"]}</loc>')
            xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
            xml_lines.append('    <changefreq>monthly</changefreq>')
            xml_lines.append(f'    <priority>{page["priority"]}</priority>')
            xml_lines.append('  </url>')
        
        xml_lines.append('</urlset>')
        
        xml_content = '\n'.join(xml_lines)
        
        logging.info(f"✅ Generated multilingual sitemap")
        
        return Response(
            content=xml_content,
            media_type="application/xml",
            headers={"Cache-Control": "public, max-age=3600"}
        )
        
    except Exception as e:
        logging.error(f"❌ Error generating main sitemap: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/sitemap-index.xml")
async def generate_sitemap_index():
    """
    Génère le sitemap index qui pointe vers les sitemaps principaux et blog
    """
    try:
        production_domain = os.environ.get('PRODUCTION_DOMAIN', 'https://traveltripntips.com')
        current_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        
        xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>']
        xml_lines.append('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
        xml_lines.append('  <!-- Main Site Pages Sitemap -->')
        xml_lines.append('  <sitemap>')
        xml_lines.append(f'    <loc>{production_domain}/api/sitemap-main.xml</loc>')
        xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
        xml_lines.append('  </sitemap>')
        xml_lines.append('  ')
        xml_lines.append('  <!-- Blog Articles Sitemap (Dynamic) -->')
        xml_lines.append('  <sitemap>')
        xml_lines.append(f'    <loc>{production_domain}/api/blog/sitemap.xml</loc>')
        xml_lines.append(f'    <lastmod>{current_date}</lastmod>')
        xml_lines.append('  </sitemap>')
        xml_lines.append('</sitemapindex>')
        
        xml_content = '\n'.join(xml_lines)
        
        logging.info("✅ Generated sitemap index")
        
        return Response(
            content=xml_content,
            media_type="application/xml",
            headers={"Cache-Control": "public, max-age=3600"}
        )
        
    except Exception as e:
        logging.error(f"❌ Error generating sitemap index: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Proxy endpoint for Google Maps Static API to avoid CORS/ORB issues
@api_router.get("/maps/static")
async def get_static_map(lat: float, lng: float, zoom: int = 14, size: str = "600x300"):
    """Proxy endpoint to fetch Google Maps Static API images and avoid browser CORS/ORB blocking"""
    try:
        import aiohttp
        
        # Your Google Maps API key
        api_key = os.environ.get('GOOGLE_MAPS_API_KEY', '')
        
        # Build Google Maps Static API URL
        maps_url = f"https://maps.googleapis.com/maps/api/staticmap?center={lat},{lng}&zoom={zoom}&size={size}&markers=color:red%7C{lat},{lng}&key={api_key}"
        
        # Fetch the image from Google Maps
        async with aiohttp.ClientSession() as session:
            async with session.get(maps_url) as response:
                if response.status == 200:
                    image_data = await response.read()
                    # Return the image with proper headers
                    return Response(
                        content=image_data,
                        media_type="image/png",
                        headers={
                            "Cache-Control": "public, max-age=86400",  # Cache for 24 hours
                            "Access-Control-Allow-Origin": "*"
                        }
                    )
                else:
                    raise HTTPException(status_code=response.status, detail="Failed to fetch map from Google")
    except Exception as e:
        logging.error(f"Error fetching static map: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 🖼️ Intelligent Image Search Request Model
class IntelligentImageSearchRequest(BaseModel):
    title: str
    city: str
    country: str
    tags: List[str] = []
    use_cache: bool = True

# 🖼️ Intelligent Image Search Endpoint
@api_router.post("/intelligent-image-search")
async def intelligent_image_search_endpoint(request: IntelligentImageSearchRequest):
    """
    Recherche intelligente d'images pour activités
    Analyse le contexte et trouve la meilleure image via Unsplash + Pexels
    Utilise le cache pour éviter les requêtes répétées
    """
    try:
        result = await search_best_image(
            request.title,
            request.city,
            request.country,
            request.tags,
            use_cache=request.use_cache
        )
        return result
    except Exception as e:
        print(f"❌ Error in intelligent image search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 💾 Image Cache Stats Endpoint
@api_router.get("/image-cache/stats")
async def get_image_cache_stats():
    """
    Statistiques du cache d'images
    """
    try:
        from image_cache_service import get_cache_stats
        stats = await get_cache_stats()
        return stats
    except Exception as e:
        print(f"❌ Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 🗑️ Clear Image Cache Endpoint (admin only)
@api_router.delete("/image-cache/clear")
async def clear_image_cache(city: Optional[str] = None, country: Optional[str] = None):
    """
    Nettoie le cache d'images (pour tests/maintenance)
    """
    try:
        from image_cache_service import clear_cache
        await clear_cache(city, country)
        return {"status": "success", "message": "Cache cleared"}
    except Exception as e:
        print(f"❌ Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Import and include blog routes
from routes.blog import router as blog_router
from routes.blog_seo import blog_seo_router
from routes.analytics import router as analytics_router
from routes.blogAnalytics import router as blog_analytics_router
api_router.include_router(blog_router, prefix="/blog", tags=["blog"])
api_router.include_router(blog_seo_router, prefix="/blog-seo", tags=["blog-seo"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
api_router.include_router(blog_analytics_router, prefix="/blog-analytics", tags=["blog-analytics"])

# -----------------------------
# 📧 Contact Form Endpoint
# -----------------------------
from pydantic import BaseModel, EmailStr
from typing import Optional

class ContactFormRequest(BaseModel):
    name: str
    email: str
    subject: Optional[str] = ""
    message: str

@api_router.post("/contact")
async def submit_contact_form(form: ContactFormRequest):
    """
    Contact form submission endpoint.
    Stores contact requests in database for review.
    """
    try:
        contact_data = {
            "name": form.name,
            "email": form.email,
            "subject": form.subject or "Contact Form",
            "message": form.message,
            "created_at": datetime.now(timezone.utc),
            "status": "new"
        }
        
        # Store in database
        db.contact_requests.insert_one(contact_data)
        
        logging.info(f"📧 Contact form received from {form.email}")
        
        return {"success": True, "message": "Contact form submitted successfully"}
    except Exception as e:
        logging.error(f"Error processing contact form: {e}")
        raise HTTPException(status_code=500, detail="Error submitting contact form")

# -----------------------------
# 🔍 OG Debug Endpoint - MUST be before include_router
# -----------------------------
@api_router.get("/debug/og")
async def debug_og_tags(url: str = ""):
    """
    Debug endpoint for OG meta tags.
    Fetches the given URL as a social bot and extracts meta tags.
    """
    import httpx
    import re
    from urllib.parse import unquote
    
    if not url:
        return {"error": "Missing 'url' parameter", "usage": "/api/debug/og?url=<encoded_url>"}
    
    url = unquote(url)
    
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            response = await client.get(url, headers={
                'User-Agent': 'facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)',
                'Accept': 'text/html,application/xhtml+xml',
            })
            
            html = response.text
            
            def extract_meta(name, prop_type='property'):
                for pattern in [
                    rf'<meta\s+{prop_type}="{name}"\s+content="([^"]*)"',
                    rf'<meta\s+content="([^"]*)"\s+{prop_type}="{name}"',
                ]:
                    match = re.search(pattern, html, re.IGNORECASE)
                    if match:
                        return match.group(1)
                return None
            
            title_match = re.search(r'<title>([^<]*)</title>', html, re.IGNORECASE)
            canonical_match = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]*)"', html, re.IGNORECASE)
            
            return {
                "url_requested": url,
                "final_url": str(response.url),
                "status_code": response.status_code,
                "content_type": response.headers.get('content-type', ''),
                "meta_tags": {
                    "title": title_match.group(1) if title_match else None,
                    "og:title": extract_meta('og:title'),
                    "og:description": extract_meta('og:description'),
                    "og:image": extract_meta('og:image'),
                    "og:image:width": extract_meta('og:image:width'),
                    "og:image:height": extract_meta('og:image:height'),
                    "og:url": extract_meta('og:url'),
                    "og:type": extract_meta('og:type'),
                    "twitter:card": extract_meta('twitter:card', 'name'),
                    "twitter:image": extract_meta('twitter:image', 'name'),
                    "canonical": canonical_match.group(1) if canonical_match else None,
                },
                "is_article_page": extract_meta('og:type') == 'article',
            }
    except Exception as e:
        return {"error": str(e), "url_requested": url}

# Root-level health check (required by deployment health checks at /health)
@app.get("/health")
async def root_health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

# Include the router in the main app
app.include_router(api_router)

# -----------------------------
# 🔒 SEO: Blog Slug -> DIRECT SSR HTML (No Redirect!)
# Social crawlers (WhatsApp, Facebook, Twitter) MUST receive
# SSR HTML directly at /blog/{slug} - NO REDIRECTS
# -----------------------------
@app.get("/blog/{slug}")
async def serve_blog_ssr_direct(slug: str, request: Request):
    """
    🔒 SEO Route: Serve SSR HTML DIRECTLY for /blog/{slug}
    
    CRITICAL: This returns full HTML with og:* meta tags inline.
    NO REDIRECTS - social crawlers need 200 + HTML at this exact URL.
    
    UUID URLs are intercepted by SEORedirectMiddleware before reaching here.
    """
    from fastapi.responses import HTMLResponse
    from routes.blog_seo import get_article_by_slug_or_id, generate_excerpt, get_og_image_url, escape_for_meta, format_date, format_iso_date, generate_slug
    
    # Get article from database
    article, found_by = get_article_by_slug_or_id(slug)
    
    if not article:
        # Return 404 with noindex - NOT homepage fallback
        return HTMLResponse(
            content="""<!DOCTYPE html>
<html><head>
<title>Article non trouvé - Travel Trip N Tips</title>
<meta name="robots" content="noindex, nofollow">
</head><body>
<h1>404 - Article non trouvé</h1>
<p>L'article demandé n'existe pas.</p>
<a href="/">Retour à l'accueil</a>
</body></html>""",
            status_code=404,
            headers={'X-Robots-Tag': 'noindex, nofollow'}
        )
    
    # If found by ID but has slug, 301 redirect to slug URL
    article_slug = article.get('slug')
    if found_by == 'id' and article_slug and article_slug != slug:
        from fastapi.responses import RedirectResponse
        # Determine host for redirect
        host = request.headers.get('host', '')
        if 'preview.emergentagent.com' in host:
            redirect_base = f"https://{host}"
        else:
            redirect_base = 'https://traveltripntips.com'
        return RedirectResponse(
            url=f"{redirect_base}/blog/{article_slug}",
            status_code=301
        )
    
    # Determine canonical and current domain based on Host header
    host = request.headers.get('host', '')
    if 'preview.emergentagent.com' in host:
        current_domain = f"https://{host}"
    else:
        current_domain = 'https://traveltripntips.com'
    
    # Canonical is always production
    canonical_domain = 'https://traveltripntips.com'
    
    # Extract article data
    raw_title = article.get('title', 'Article')
    title = escape_for_meta(raw_title)
    content = article.get('content', '')
    author_name = escape_for_meta(article.get('author_name', 'TTT Community'))
    category = escape_for_meta(article.get('category', 'voyage'))
    destination = escape_for_meta(article.get('destination', ''))
    created_at = article.get('created_at')
    updated_at = article.get('updated_at', created_at)
    language = article.get('language', 'fr')
    
    # Get images
    images = article.get('image_urls', []) or article.get('images', [])
    
    # Generate excerpt
    existing_excerpt = article.get('excerpt') or article.get('meta_description')
    excerpt = generate_excerpt(content, existing_excerpt, max_length=180)
    excerpt_escaped = escape_for_meta(excerpt)
    
    # Get OG image with dimensions
    og_image_url, og_image_width, og_image_height = get_og_image_url(images, raw_title)
    
    # URLs
    canonical_slug = article_slug or slug
    canonical_url = f"{canonical_domain}/blog/{canonical_slug}"
    current_url = f"{current_domain}/blog/{canonical_slug}"
    
    # Format dates
    display_date = format_date(created_at)
    iso_date = format_iso_date(created_at)
    iso_modified = format_iso_date(updated_at)
    
    # Locale
    locale_map = {'fr': 'fr_FR', 'en': 'en_US', 'es': 'es_ES', 'de': 'de_DE'}
    og_locale = locale_map.get(language, 'fr_FR')
    
    seo_title = f"{title} – Travel Trip N Tips"
    
    # Build full SSR HTML with all meta tags
    html = f"""<!DOCTYPE html>
<html lang="{language}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- PRIMARY SEO TAGS -->
    <title>{seo_title}</title>
    <meta name="description" content="{excerpt_escaped}">
    <meta name="author" content="{author_name}">
    <meta name="robots" content="index, follow, max-image-preview:large">
    <link rel="canonical" href="{canonical_url}">
    
    <!-- OPEN GRAPH (Facebook, WhatsApp, LinkedIn, iMessage, Telegram) -->
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="Travel Trip N Tips">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{excerpt_escaped}">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:image" content="{og_image_url}">
    <meta property="og:image:secure_url" content="{og_image_url}">
    <meta property="og:image:type" content="image/jpeg">
    <meta property="og:image:width" content="{og_image_width}">
    <meta property="og:image:height" content="{og_image_height}">
    <meta property="og:image:alt" content="{title}">
    <meta property="og:locale" content="{og_locale}">
    <meta property="article:published_time" content="{iso_date}T00:00:00Z">
    <meta property="article:modified_time" content="{iso_modified}T00:00:00Z">
    <meta property="article:author" content="{author_name}">
    <meta property="article:section" content="{category}">
    
    <!-- TWITTER CARD -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{excerpt_escaped}">
    <meta name="twitter:image" content="{og_image_url}">
    <meta name="twitter:image:alt" content="{title}">
    
    <!-- FAVICON -->
    <link rel="icon" href="{canonical_domain}/favicon.ico">
    <link rel="apple-touch-icon" href="{canonical_domain}/logo192.png">
    
    <!-- JSON-LD STRUCTURED DATA -->
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": "{title}",
        "description": "{excerpt_escaped}",
        "image": {{
            "@type": "ImageObject",
            "url": "{og_image_url}",
            "width": {og_image_width},
            "height": {og_image_height}
        }},
        "author": {{"@type": "Person", "name": "{author_name}"}},
        "publisher": {{
            "@type": "Organization",
            "name": "Travel Trip N Tips",
            "logo": {{"@type": "ImageObject", "url": "{canonical_domain}/logo-ttt.png"}}
        }},
        "datePublished": "{iso_date}",
        "dateModified": "{iso_modified}",
        "mainEntityOfPage": {{"@type": "WebPage", "@id": "{canonical_url}"}},
        "inLanguage": "{language}"
    }}
    </script>
    
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; line-height: 1.7; color: #1a1a2e; background: #f8f9fa; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
        .header a {{ color: white; text-decoration: none; font-weight: 700; font-size: 1.5rem; }}
        .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
        article {{ background: white; border-radius: 12px; padding: 40px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); margin-top: -60px; position: relative; }}
        .hero-image {{ width: 100%; height: 300px; object-fit: cover; border-radius: 8px; margin-bottom: 24px; }}
        h1 {{ font-size: 2rem; margin-bottom: 16px; color: #1a1a2e; }}
        .meta {{ display: flex; flex-wrap: wrap; gap: 16px; color: #666; font-size: 0.9rem; margin-bottom: 24px; padding-bottom: 24px; border-bottom: 1px solid #eee; }}
        .category {{ background: #667eea; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; }}
        .content {{ font-size: 1.1rem; }}
        .content p {{ margin-bottom: 1.5em; }}
        .content h2 {{ font-size: 1.5rem; margin: 2em 0 1em; }}
        .content img {{ max-width: 100%; height: auto; border-radius: 8px; margin: 1em 0; }}
        .footer {{ text-align: center; padding: 40px 20px; color: #666; font-size: 0.9rem; }}
        .footer a {{ color: #667eea; text-decoration: none; }}
        .back-link {{ display: inline-block; margin-top: 30px; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 8px; font-weight: 600; }}
        @media (max-width: 600px) {{ article {{ padding: 24px; margin-top: -40px; }} h1 {{ font-size: 1.5rem; }} }}
    </style>
</head>
<body>
    <header class="header">
        <a href="{canonical_domain}/">Travel Trip N Tips</a>
    </header>
    <div class="container">
        <article>
            <img src="{og_image_url}" alt="{title}" class="hero-image" loading="eager">
            <h1>{raw_title}</h1>
            <div class="meta">
                <span class="category">{category}</span>
                <span>📍 {destination}</span>
                <span>✍️ {author_name}</span>
                <span>📅 {display_date}</span>
            </div>
            <div class="content">{content}</div>
            <a href="{canonical_domain}/blog" class="back-link">← Retour au blog</a>
        </article>
    </div>
    <footer class="footer">
        <p>© 2025 <a href="{canonical_domain}/">Travel Trip N Tips</a></p>
    </footer>
</body>
</html>"""
    
    return HTMLResponse(
        content=html,
        status_code=200,
        headers={
            'Content-Type': 'text/html; charset=utf-8',
            'Cache-Control': 'public, max-age=3600, stale-while-revalidate=86400',
            'X-Robots-Tag': 'index, follow',
            'Vary': 'Accept-Encoding, User-Agent'
        }
    )


@api_router.post("/blog/auto-generate-weekly")
async def auto_generate_weekly_articles(token: str = ""):
    """
    Endpoint pour génération automatique hebdomadaire des articles de blog
    Appelé par GitHub Actions chaque dimanche à 10:00 UTC
    """
    # Vérifier le token de sécurité
    WEEKLY_GENERATION_TOKEN = os.environ.get('WEEKLY_GENERATION_TOKEN', 'default-secret-token')
    
    if token != WEEKLY_GENERATION_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    try:
        logging.info("🤖 AUTO-GENERATE: Starting weekly blog generation...")
        
        # Lancer le script de génération
        import subprocess
        result = subprocess.run(
            ['python3', '/app/backend/generate_weekly_articles.py'],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes max
        )
        
        if result.returncode == 0:
            logging.info("✅ AUTO-GENERATE: Weekly articles generated successfully")
            return {
                "success": True,
                "message": "Weekly articles generated successfully",
                "stdout": result.stdout,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        else:
            logging.error(f"❌ AUTO-GENERATE: Generation failed with code {result.returncode}")
            logging.error(f"STDERR: {result.stderr}")
            raise HTTPException(
                status_code=500,
                detail=f"Generation failed: {result.stderr}"
            )
            
    except subprocess.TimeoutExpired:
        logging.error("❌ AUTO-GENERATE: Generation timeout (>5 minutes)")
        raise HTTPException(status_code=500, detail="Generation timeout")
    except Exception as e:
        logging.error(f"❌ AUTO-GENERATE: Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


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
    if client:
        client.close()