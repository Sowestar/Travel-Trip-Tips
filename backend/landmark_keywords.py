"""
🏛️ LANDMARK KEYWORDS DATABASE
Base de données des mots-clés officiels pour monuments et lieux emblématiques

Structure: {
    'nom_normalisé': {
        'official_keywords': [mots-clés officiels pour recherche image],
        'city': 'ville',
        'country': 'pays',
        'exclusions': [termes à éviter dans les images]
    }
}
"""

LANDMARK_KEYWORDS = {
    # ============= ÉGYPTE =============
    'pyramids_giza': {
        'official_keywords': ['Great Pyramid of Giza', 'Pyramids Giza', 'Sphinx', 'Giza Plateau', 'Khufu Pyramid'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['street', 'traffic', 'cars', 'city skyline', 'modern buildings']
    },
    'pyramides_gizeh': {  # Variante française
        'official_keywords': ['Great Pyramid of Giza', 'Pyramids Giza', 'Sphinx', 'Giza Plateau'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['street', 'traffic', 'cars']
    },
    'egyptian_museum': {
        'official_keywords': ['Egyptian Museum Cairo', 'Museum of Egyptian Antiquities', 'Tahrir Square Museum', 'Cairo Museum artifacts'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['generic museum', 'modern art', 'people crowding']
    },
    'musee_egyptien': {  # Variante française
        'official_keywords': ['Egyptian Museum Cairo', 'Musée égyptien du Caire', 'Cairo antiquities museum'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['generic museum', 'modern interior']
    },
    'khan_el_khalili': {
        'official_keywords': ['Khan el Khalili Bazaar', 'Cairo bazaar', 'Islamic Cairo market', 'Khan el-Khalili souk'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['modern street', 'traffic', 'cars', 'generic Middle-East market']
    },
    'souk_khan': {  # Variante
        'official_keywords': ['Khan el Khalili Bazaar', 'Cairo souk', 'Khan el Khalili market stalls'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['highway', 'traffic', 'modern buildings']
    },
    'mohammed_ali_mosque': {
        'official_keywords': ['Mohammed Ali Mosque', 'Alabaster Mosque', 'Cairo Citadel Mosque', 'Muhammad Ali Pasha Mosque'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['generic mosque', 'interior only', 'people praying']
    },
    'mosquee_mohammed_ali': {  # Variante française
        'official_keywords': ['Mosquée Mohammed Ali', 'Mohammed Ali Mosque Cairo', 'Citadel mosque'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['interior only', 'generic mosque']
    },
    'nile_river': {
        'official_keywords': ['Nile River Cairo', 'Nile cruise', 'Cairo Nile felucca', 'Nile riverbank'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['flowers', 'close-up plants', 'generic river']
    },
    'balade_nil': {  # Variante française
        'official_keywords': ['Nile River Cairo', 'Nil au Caire', 'felucca Nile', 'Cairo waterfront'],
        'city': 'Cairo',
        'country': 'Egypt',
        'exclusions': ['flowers', 'close-up', 'plants']
    },
    
    # ============= FRANCE - PARIS =============
    'eiffel_tower': {
        'official_keywords': ['Eiffel Tower', 'Tour Eiffel', 'Paris Eiffel', 'Champ de Mars'],
        'city': 'Paris',
        'country': 'France',
        'exclusions': ['selfie', 'people close-up', 'tourist crowd']
    },
    'louvre_museum': {
        'official_keywords': ['Louvre Museum', 'Musée du Louvre', 'Louvre Pyramid', 'Louvre Palace'],
        'city': 'Paris',
        'country': 'France',
        'exclusions': ['generic museum', 'modern art', 'people']
    },
    'notre_dame': {
        'official_keywords': ['Notre-Dame de Paris', 'Notre Dame Cathedral', 'Cathédrale Notre-Dame'],
        'city': 'Paris',
        'country': 'France',
        'exclusions': ['reconstruction', 'fire damage', 'scaffolding']
    },
    'arc_triomphe': {
        'official_keywords': ['Arc de Triomphe', 'Paris Arc', 'Champs-Élysées arch'],
        'city': 'Paris',
        'country': 'France',
        'exclusions': ['traffic', 'cars', 'street view']
    },
    'sacre_coeur': {
        'official_keywords': ['Sacré-Cœur', 'Sacre Coeur Basilica', 'Montmartre Basilica'],
        'city': 'Paris',
        'country': 'France',
        'exclusions': ['people', 'tourists', 'street artists']
    },
    
    # ============= ITALIE - ROME =============
    'colosseum': {
        'official_keywords': ['Colosseum Rome', 'Roman Colosseum', 'Colosseo'],
        'city': 'Rome',
        'country': 'Italy',
        'exclusions': ['modern buildings', 'traffic', 'people selfie']
    },
    'vatican': {
        'official_keywords': ['Vatican City', 'St Peters Basilica', 'Vatican Square', 'Basilica di San Pietro'],
        'city': 'Rome',
        'country': 'Italy',
        'exclusions': ['crowd', 'people', 'generic church']
    },
    'trevi_fountain': {
        'official_keywords': ['Trevi Fountain', 'Fontana di Trevi', 'Rome fountain'],
        'city': 'Rome',
        'country': 'Italy',
        'exclusions': ['people throwing coins', 'tourist crowd']
    },
    'roman_forum': {
        'official_keywords': ['Roman Forum', 'Foro Romano', 'Ancient Rome ruins'],
        'city': 'Rome',
        'country': 'Italy',
        'exclusions': ['modern city', 'traffic']
    },
    
    # ============= ROYAUME-UNI - LONDRES =============
    'big_ben': {
        'official_keywords': ['Big Ben', 'Elizabeth Tower', 'Westminster Palace', 'Houses of Parliament'],
        'city': 'London',
        'country': 'United Kingdom',
        'exclusions': ['traffic', 'cars', 'buses close-up']
    },
    'tower_bridge': {
        'official_keywords': ['Tower Bridge London', 'Thames Tower Bridge'],
        'city': 'London',
        'country': 'United Kingdom',
        'exclusions': ['generic bridge', 'traffic']
    },
    'buckingham_palace': {
        'official_keywords': ['Buckingham Palace', 'Royal Palace London'],
        'city': 'London',
        'country': 'United Kingdom',
        'exclusions': ['guards close-up', 'tourist crowd']
    },
    
    # ============= ESPAGNE =============
    'sagrada_familia': {
        'official_keywords': ['Sagrada Familia', 'Gaudí Barcelona', 'Basílica Sagrada Familia'],
        'city': 'Barcelona',
        'country': 'Spain',
        'exclusions': ['construction', 'scaffolding', 'generic church']
    },
    'alhambra': {
        'official_keywords': ['Alhambra Granada', 'Alhambra Palace', 'Nasrid Palaces'],
        'city': 'Granada',
        'country': 'Spain',
        'exclusions': ['generic palace', 'modern buildings']
    },
    
    # ============= GRÈCE =============
    'acropolis': {
        'official_keywords': ['Acropolis Athens', 'Parthenon', 'Athens Acropolis'],
        'city': 'Athens',
        'country': 'Greece',
        'exclusions': ['modern city', 'traffic', 'reconstruction']
    },
    
    # ============= JAPON =============
    'tokyo_tower': {
        'official_keywords': ['Tokyo Tower', 'Tokyo landmark tower'],
        'city': 'Tokyo',
        'country': 'Japan',
        'exclusions': ['generic tower', 'night lights only']
    },
    'mount_fuji': {
        'official_keywords': ['Mount Fuji', 'Fuji-san', 'Mt Fuji Japan'],
        'city': 'Tokyo',  # Approximation
        'country': 'Japan',
        'exclusions': ['cloudy obscured', 'generic mountain']
    },
    'senso_ji': {
        'official_keywords': ['Sensō-ji Temple', 'Asakusa Temple', 'Tokyo temple'],
        'city': 'Tokyo',
        'country': 'Japan',
        'exclusions': ['people crowd', 'generic temple']
    },
}


def normalize_landmark_name(title: str) -> str:
    """
    Normalise un titre d'activité pour matcher avec la base de données
    
    Args:
        title: Titre de l'activité (ex: "Pyramides de Gizeh - merveilles ancestrales")
    
    Returns:
        str: Clé normalisée (ex: 'pyramides_gizeh')
    """
    # Retirer partie après tiret
    clean_title = title.split('-')[0].strip().lower()
    
    # Retirer accents et normaliser
    import unicodedata
    clean_title = unicodedata.normalize('NFKD', clean_title).encode('ASCII', 'ignore').decode('utf-8')
    
    # Remplacer espaces par underscores
    normalized = clean_title.replace(' ', '_').replace("'", '').replace('.', '')
    
    return normalized


def get_landmark_keywords(title: str, city: str = None, country: str = None) -> dict:
    """
    Récupère les keywords officiels pour un landmark
    
    Args:
        title: Titre de l'activité
        city: Ville (optionnel, pour filtrer)
        country: Pays (optionnel, pour filtrer)
    
    Returns:
        dict: {'official_keywords': [...], 'exclusions': [...]} ou None
    """
    normalized = normalize_landmark_name(title)
    
    # Recherche exacte
    if normalized in LANDMARK_KEYWORDS:
        return LANDMARK_KEYWORDS[normalized]
    
    # Recherche partielle (si le titre contient un landmark connu)
    for landmark_key, landmark_data in LANDMARK_KEYWORDS.items():
        if landmark_key in normalized or normalized in landmark_key:
            # Vérifier correspondance ville/pays si fournis
            if city and landmark_data['city'].lower() != city.lower():
                continue
            if country and landmark_data['country'].lower() != country.lower():
                continue
            return landmark_data
    
    return None


def get_all_landmarks_for_city(city: str) -> list:
    """
    Récupère tous les landmarks d'une ville
    
    Args:
        city: Nom de la ville
    
    Returns:
        list: Liste de dicts avec keywords pour chaque landmark
    """
    city_lower = city.lower()
    landmarks = []
    
    for landmark_key, landmark_data in LANDMARK_KEYWORDS.items():
        if landmark_data['city'].lower() == city_lower:
            landmarks.append({
                'key': landmark_key,
                **landmark_data
            })
    
    return landmarks
