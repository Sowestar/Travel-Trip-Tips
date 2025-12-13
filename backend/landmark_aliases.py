"""
🏛️ BASE D'ALIAS POUR MONUMENTS CÉLÈBRES

Ce module contient des alias et mots-clés exclusifs pour les monuments
et lieux célèbres du monde entier.

Objectif : Améliorer la pertinence des requêtes d'images en utilisant
les termes les plus spécifiques et reconnaissables.

Auteur: Emergent AI
Date: Décembre 2025
"""

from typing import Dict, List, Optional
import re

# 🏛️ Base de données d'alias pour monuments célèbres
# Format: {nom_standard: {alias_fr: [...], alias_en: [...], keywords_exclusive: [...], city: str}}
LANDMARK_ALIASES = {
    # 🇦🇺 AUSTRALIE - Sydney
    "sydney opera house": {
        "alias_fr": ["opéra de sydney", "opera house sydney", "opéra sydney"],
        "alias_en": ["sydney opera house", "opera house sydney", "sydney opera"],
        "keywords_exclusive": [
            "white sails", "voiles blanches", "bennelong point",
            "harbour icon", "iconic sails", "jorn utzon design",
            "sydney harbour opera", "opera sails"
        ],
        "city": "Sydney",
        "country": "Australia",
        "type": "monument"
    },
    "sydney harbour bridge": {
        "alias_fr": ["pont du port de sydney", "harbour bridge sydney", "pont de sydney"],
        "alias_en": ["sydney harbour bridge", "harbour bridge", "sydney bridge"],
        "keywords_exclusive": [
            "steel arch bridge", "pont en arc acier", "bridge arch sydney",
            "harbour bridge panorama", "circular quay bridge",
            "sydney skyline bridge", "arch bridge sydney"
        ],
        "city": "Sydney",
        "country": "Australia",
        "type": "pont"
    },
    
    # 🇫🇷 FRANCE - Paris
    "tour eiffel": {
        "alias_fr": ["tour eiffel", "la tour eiffel", "dame de fer"],
        "alias_en": ["eiffel tower", "iron lady", "la tour eiffel paris"],
        "keywords_exclusive": [
            "eiffel tower paris", "iron lattice tower", "tour en treillis",
            "champ de mars tower", "gustave eiffel", "eiffel silhouette",
            "paris skyline eiffel", "eiffel night lights"
        ],
        "city": "Paris",
        "country": "France",
        "type": "monument"
    },
    "musée du louvre": {
        "alias_fr": ["louvre", "le louvre", "musée du louvre", "pyramide du louvre"],
        "alias_en": ["louvre museum", "louvre pyramid", "musée du louvre"],
        "keywords_exclusive": [
            "louvre pyramid glass", "pyramide verre louvre", "cour napoléon",
            "louvre courtyard", "glass pyramid paris", "louvre facade",
            "louvre palace", "palais du louvre"
        ],
        "city": "Paris",
        "country": "France",
        "type": "musée"
    },
    "arc de triomphe": {
        "alias_fr": ["arc de triomphe", "arc triomphe", "arc de triomphe paris"],
        "alias_en": ["arc de triomphe", "triumph arch paris", "arc triomphe"],
        "keywords_exclusive": [
            "arc de triomphe paris", "place charles de gaulle",
            "champs elysees arch", "triumphal arch paris",
            "arc de triomphe étoile", "napoleon arch"
        ],
        "city": "Paris",
        "country": "France",
        "type": "monument"
    },
    "notre-dame": {
        "alias_fr": ["notre-dame de paris", "notre dame", "cathédrale notre-dame"],
        "alias_en": ["notre-dame cathedral", "notre dame paris", "notre-dame de paris"],
        "keywords_exclusive": [
            "notre-dame cathedral paris", "gothic cathedral paris",
            "notre-dame facade", "cathédrale gothique paris",
            "ile de la cite cathedral", "notre-dame towers"
        ],
        "city": "Paris",
        "country": "France",
        "type": "monument"
    },
    
    # 🇲🇦 MAROC - Marrakech
    "place jemaa el-fna": {
        "alias_fr": ["jemaa el-fna", "djemaa el fna", "place jemaa el fna"],
        "alias_en": ["jemaa el-fna square", "djemaa el fna", "jemaa el fna"],
        "keywords_exclusive": [
            "jemaa el-fna marrakech", "marrakech main square",
            "djemaa el fna market", "marrakech medina square",
            "jemaa el fna sunset", "koutoubia mosque square"
        ],
        "city": "Marrakech",
        "country": "Morocco",
        "type": "place"
    },
    "jardin majorelle": {
        "alias_fr": ["jardin majorelle", "jardins majorelle", "majorelle garden"],
        "alias_en": ["majorelle garden", "yves saint laurent garden", "jardin majorelle"],
        "keywords_exclusive": [
            "majorelle blue garden", "jardin bleu marrakech",
            "ysl garden marrakech", "majorelle villa blue",
            "jardin majorelle cactus", "blue villa marrakech"
        ],
        "city": "Marrakech",
        "country": "Morocco",
        "type": "jardin"
    },
    "palais bahia": {
        "alias_fr": ["palais bahia", "palais de la bahia", "bahia palace"],
        "alias_en": ["bahia palace", "palais bahia marrakech", "bahia palace marrakech"],
        "keywords_exclusive": [
            "bahia palace marrakech", "palais bahia courtyard",
            "moroccan palace architecture", "bahia palace tiles",
            "palais bahia zellige", "bahia palace garden"
        ],
        "city": "Marrakech",
        "country": "Morocco",
        "type": "palais"
    },
    
    # 🇬🇧 UK - Londres
    "big ben": {
        "alias_fr": ["big ben", "tour de l'horloge", "elizabeth tower"],
        "alias_en": ["big ben", "elizabeth tower", "clock tower london"],
        "keywords_exclusive": [
            "big ben london", "westminster clock tower",
            "elizabeth tower clock", "big ben westminster",
            "london parliament tower", "big ben thames"
        ],
        "city": "London",
        "country": "UK",
        "type": "monument"
    },
    "tower bridge": {
        "alias_fr": ["tower bridge", "pont de la tour", "tower bridge londres"],
        "alias_en": ["tower bridge", "tower bridge london", "london bridge tower"],
        "keywords_exclusive": [
            "tower bridge london", "bascule bridge thames",
            "tower bridge towers", "london tower bridge sunset",
            "tower bridge suspension", "gothic bridge london"
        ],
        "city": "London",
        "country": "UK",
        "type": "pont"
    },
    
    # 🇮🇹 ITALIE - Rome
    "colisée": {
        "alias_fr": ["colisée", "le colisée", "colisée de rome"],
        "alias_en": ["colosseum", "roman colosseum", "colosseum rome"],
        "keywords_exclusive": [
            "colosseum rome", "roman amphitheater",
            "flavian amphitheatre", "colosseum arena",
            "ancient rome colosseum", "colosseum exterior"
        ],
        "city": "Rome",
        "country": "Italy",
        "type": "monument"
    },
    
    # 🇪🇸 ESPAGNE - Barcelone
    "sagrada familia": {
        "alias_fr": ["sagrada familia", "sagrada família", "la sagrada familia"],
        "alias_en": ["sagrada familia", "holy family barcelona", "sagrada família"],
        "keywords_exclusive": [
            "sagrada familia barcelona", "gaudi cathedral",
            "sagrada familia spires", "basilica sagrada familia",
            "gaudi basilica barcelona", "sagrada familia towers"
        ],
        "city": "Barcelona",
        "country": "Spain",
        "type": "monument"
    },
    
    # 🇺🇸 USA - New York
    "statue of liberty": {
        "alias_fr": ["statue de la liberté", "statue liberté", "liberty statue"],
        "alias_en": ["statue of liberty", "liberty statue", "lady liberty"],
        "keywords_exclusive": [
            "statue of liberty new york", "liberty island statue",
            "lady liberty torch", "statue liberty crown",
            "liberty statue nyc", "statue liberty harbor"
        ],
        "city": "New York",
        "country": "USA",
        "type": "monument"
    },
    "empire state building": {
        "alias_fr": ["empire state building", "empire state", "gratte-ciel empire state"],
        "alias_en": ["empire state building", "empire state tower", "empire state nyc"],
        "keywords_exclusive": [
            "empire state building nyc", "empire state skyscraper",
            "empire state building night", "manhattan empire state",
            "empire state building lights", "empire state tower manhattan"
        ],
        "city": "New York",
        "country": "USA",
        "type": "monument"
    },
    
    # 🇯🇵 JAPON - Tokyo
    "tour de tokyo": {
        "alias_fr": ["tour de tokyo", "tokyo tower", "tour tokyo"],
        "alias_en": ["tokyo tower", "tower of tokyo", "tokyo red tower"],
        "keywords_exclusive": [
            "tokyo tower red", "tour de tokyo rouge",
            "tokyo tower night", "tokyo tower illuminated",
            "tokyo tower sakura", "minato tower tokyo"
        ],
        "city": "Tokyo",
        "country": "Japan",
        "type": "monument"
    }
}

# 🎯 Score de notoriété (0-100) pour chaque lieu
# Plus c'est connu, plus on est strict sur la validation
NOTORIETY_SCORES = {
    "tour eiffel": 100,
    "sydney opera house": 95,
    "colisée": 95,
    "statue of liberty": 95,
    "big ben": 90,
    "sagrada familia": 90,
    "tower bridge": 85,
    "arc de triomphe": 85,
    "musée du louvre": 90,
    "notre-dame": 85,
    "sydney harbour bridge": 85,
    "empire state building": 90,
    "tour de tokyo": 80,
    "place jemaa el-fna": 75,
    "jardin majorelle": 70,
    "palais bahia": 65
}


def find_landmark_match(activity_title: str, city: str, country: str) -> Optional[Dict]:
    """
    Trouve un landmark correspondant dans la base
    
    Args:
        activity_title: Titre de l'activité
        city: Ville
        country: Pays
        
    Returns:
        Dict avec alias, keywords et score de notoriété, ou None
    """
    title_lower = activity_title.lower()
    city_lower = city.lower()
    country_lower = country.lower()
    
    for landmark_key, landmark_data in LANDMARK_ALIASES.items():
        # Vérifier si la ville et le pays correspondent
        if (landmark_data.get('city', '').lower() != city_lower and
            landmark_data.get('country', '').lower() != country_lower):
            continue
        
        # Vérifier si le titre contient un des alias
        all_aliases = (landmark_data.get('alias_fr', []) + 
                      landmark_data.get('alias_en', []) +
                      [landmark_key])
        
        for alias in all_aliases:
            if alias.lower() in title_lower:
                return {
                    'landmark_key': landmark_key,
                    'aliases_fr': landmark_data.get('alias_fr', []),
                    'aliases_en': landmark_data.get('alias_en', []),
                    'keywords_exclusive': landmark_data.get('keywords_exclusive', []),
                    'notoriety_score': NOTORIETY_SCORES.get(landmark_key, 50),
                    'type': landmark_data.get('type', 'unknown'),
                    'city': landmark_data.get('city'),
                    'country': landmark_data.get('country')
                }
    
    return None


def get_all_keywords_for_landmark(landmark_key: str) -> List[str]:
    """
    Récupère tous les mots-clés (alias + keywords exclusifs) pour un landmark
    
    Returns:
        Liste de tous les mots-clés possibles
    """
    if landmark_key not in LANDMARK_ALIASES:
        return []
    
    landmark_data = LANDMARK_ALIASES[landmark_key]
    all_keywords = (
        landmark_data.get('alias_fr', []) +
        landmark_data.get('alias_en', []) +
        landmark_data.get('keywords_exclusive', []) +
        [landmark_key]
    )
    
    return list(set(all_keywords))  # Dédupliquer
