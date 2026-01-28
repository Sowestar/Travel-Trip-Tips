"""
🔧 CONFIGURATION CENTRALISÉE - Source unique de vérité
================================================

Ce module DOIT être importé EN PREMIER par tous les autres modules backend.
Il charge les variables d'environnement et les expose comme constantes.

RÈGLE D'OR : AUCUN autre module ne doit appeler load_dotenv() ou os.getenv() 
pour les clés API. Tous doivent importer depuis ce fichier.

Auteur: Emergent AI - Fork Agent
Date: Décembre 2025
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 🔥 CHARGER .env EN TOUT PREMIER (avant TOUS les autres imports)
# Trouver le fichier .env dans le répertoire backend
backend_dir = Path(__file__).parent
env_file = backend_dir / '.env'

if env_file.exists():
    load_dotenv(env_file)
    print(f"✅ Configuration loaded from: {env_file}")
else:
    print(f"⚠️ WARNING: .env file not found at {env_file}")
    load_dotenv()  # Essayer de charger depuis le répertoire courant

# ============================================================================
# 🔑 API KEYS - Image Services
# ============================================================================
UNSPLASH_API_KEY = os.getenv('UNSPLASH_API_KEY', '') or os.getenv('UNSPLASH_ACCESS_KEY', '')
PEXELS_API_KEY = os.getenv('PEXELS_API_KEY', '')

# ============================================================================
# 🔑 API KEYS - AI Services
# ============================================================================
EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', '')
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')

# ============================================================================
# 🔑 API KEYS - Cloud Services
# ============================================================================
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME', '')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY', '')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET', '')

# ============================================================================
# 🔑 API KEYS - Google Services
# ============================================================================
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')
GOOGLE_CLOUD_API_KEY = os.getenv('GOOGLE_CLOUD_API_KEY', '')
GOOGLE_PLACES_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY', '')
GOOGLE_SHEETS_ID = os.getenv('GOOGLE_SHEETS_ID', '')
GOOGLE_SERVICE_ACCOUNT_JSON = os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON', '')

# ============================================================================
# 🔑 API KEYS - Payment Services
# ============================================================================
STRIPE_API_KEY = os.getenv('STRIPE_API_KEY', '')
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# ============================================================================
# 🗄️ DATABASE
# ============================================================================
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'travel_app')

# ============================================================================
# 🌐 APPLICATION CONFIG
# ============================================================================
PRODUCTION_DOMAIN = os.getenv('PRODUCTION_DOMAIN', 'https://www.traveltripntips.com')
CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')

# ============================================================================
# 🔍 OTHER API KEYS
# ============================================================================
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')
GEONAMES_USERNAME = os.getenv('GEONAMES_USERNAME', '')
WEEKLY_GENERATION_TOKEN = os.getenv('WEEKLY_GENERATION_TOKEN', '')
ADSENSE_TEST_MODE = os.getenv('ADSENSE_TEST_MODE', 'true')
UNSPLASH_API_URL = os.getenv('UNSPLASH_API_URL', 'https://api.unsplash.com')

# ============================================================================
# 🗄️ IMAGE CACHE CONFIGURATION
# ============================================================================
ENABLE_CLOUDINARY_CACHE = os.getenv('ENABLE_CLOUDINARY_CACHE', 'true').lower() == 'true'
IMAGE_ANTI_REPEAT_HOURS = int(os.getenv('IMAGE_ANTI_REPEAT_HOURS', '24'))
IMAGE_ANTI_REPEAT_PENALTY = int(os.getenv('IMAGE_ANTI_REPEAT_PENALTY', '5'))
IMAGE_FUZZY_THRESHOLD = int(os.getenv('IMAGE_FUZZY_THRESHOLD', '5'))
CLOUDINARY_MAX_WIDTH = int(os.getenv('CLOUDINARY_MAX_WIDTH', '1200'))
CLOUDINARY_MAX_HEIGHT = int(os.getenv('CLOUDINARY_MAX_HEIGHT', '800'))

# ============================================================================
# 📊 VALIDATION & LOGGING
# ============================================================================
def validate_config():
    """Valide que les clés critiques sont présentes"""
    critical_keys = {
        'UNSPLASH_API_KEY': UNSPLASH_API_KEY,
        'PEXELS_API_KEY': PEXELS_API_KEY,
        'EMERGENT_LLM_KEY': EMERGENT_LLM_KEY,
        'MONGO_URL': MONGO_URL,
    }
    
    missing_keys = []
    for key_name, key_value in critical_keys.items():
        if not key_value:
            missing_keys.append(key_name)
            print(f"❌ CRITICAL: {key_name} is missing!")
        else:
            # Masquer la clé pour la sécurité
            masked = key_value[:8] + '***' + key_value[-4:] if len(key_value) > 12 else '***'
            print(f"✅ {key_name}: {masked}")
    
    if missing_keys:
        print(f"\n⚠️ WARNING: {len(missing_keys)} critical API keys are missing")
        return False
    
    print("\n✅ All critical API keys loaded successfully")
    return True

# Valider au chargement du module
print("\n" + "="*60)
print("🔧 LOADING BACKEND CONFIGURATION")
print("="*60)
validate_config()
print("="*60 + "\n")
