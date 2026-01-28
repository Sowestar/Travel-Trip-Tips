"""
🏷️ CATEGORY RULES - Système universel de validation d'images par catégorie

Définit pour chaque catégorie :
- Aliases (noms alternatifs)
- Keywords visuels OBLIGATOIRES (présence vérifiée)
- Interdictions visuelles BLOQUANTES
- Golden Set slug (référence Cloudinary)
- Macro-domaine (shopping, culture, food, nature, etc.)
- Signaux de contradiction globaux

Règle fondamentale : Une image est acceptée UNIQUEMENT si son contenu visuel 
correspond explicitement à l'activité.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass

# ============================================================================
# MACRO-DOMAINES ET SIGNAUX DE CONTRADICTION GLOBAUX
# ============================================================================

MACRO_SIGNALS = {
    "shopping": {
        "forbidden_signals": [
            "taj mahal", "pyramid", "pyramids", "cathedral interior",
            "castle", "château", "mountain peak", "desert dunes",
            "stage curtain", "auditorium", "theatre stage",
            "climbing wall", "rock climbing", "via ferrata"
        ],
        "required_signals_any": [
            "storefront", "shop window", "vitrine", "mall interior",
            "shopping arcade", "retail", "boutique", "boutiques",
            "shelves", "products display", "magasin", "galerie marchande",
            "enseignes", "commercial signage"
        ]
    },
    
    "culture": {
        "forbidden_signals": [
            "gym holds", "climbing wall", "bouldering",
            "surfboard", "kayak", "ski slope",
            "nightclub dancefloor", "dance floor", "DJ booth",
            "food close-up studio", "cooking closeup",
            "shopping mall interior", "retail shelves"
        ],
        "required_signals_any": [
            "museum gallery", "artwork", "exhibition", "exposition",
            "historic building", "monument", "landmark",
            "cathedral", "church", "temple", "mosque",
            "architecture", "cultural building", "heritage",
            "theatre stage", "performance", "auditorium",
            # Common landmark names (Pexels/Unsplash descriptions)
            "eiffel tower", "tour eiffel", "tower", "colosseum", "coliseum",
            "pyramid", "pyramids", "sphinx", "louvre", "notre dame", "notre-dame",
            "big ben", "statue of liberty", "taj mahal", "machu picchu",
            "acropolis", "parthenon", "sagrada familia", "palace", "palais",
            "castle", "château", "chateau", "fortress", "citadel",
            "statue", "sculpture", "fountain", "fontaine",
            "bridge", "pont", "scenic view", "view of", "famous",
            "iconic", "historical", "historic", "ancient", "old town",
            "city skyline", "skyline", "panoramic", "panorama"
        ]
    },
    
    "food": {
        "forbidden_signals": [
            "mountain summit", "ski slope", "snow sport",
            "museum hall", "gallery exhibit",
            "cathedral interior", "church altar",
            "climbing gear close-up", "via ferrata cable",
            "shopping mall", "retail storefront"
        ],
        "required_signals_any": [
            "food", "nourriture", "plats", "dishes",
            "market stalls", "étals", "restaurant interior",
            "street food", "plates", "cooking", "cuisine",
            "wine cellar", "brewery", "bistro", "café"
        ]
    },
    
    "nature": {
        "forbidden_signals": [
            "auditorium", "theatre seats",
            "shopping mall", "retail interior",
            "restaurant dining room", "tables set",
            "nightclub neon", "bar counter",
            "climbing gym indoor", "bouldering wall"
        ],
        "required_signals_any": [
            "trees", "arbres", "path", "sentier",
            "park", "parc", "garden", "jardin",
            "coastline", "mountain", "montagne",
            "trail", "lake", "lac", "forest", "forêt",
            "botanical greenhouse", "vegetation"
        ]
    },
    
    "sport_adventure": {
        "forbidden_signals": [
            "museum gallery", "artwork exhibit",
            "auditorium seats", "theatre curtains",
            "restaurant tables", "dining setup",
            "mall storefronts", "shopping arcade",
            "spa pool", "thermal bath relaxing"
        ],
        "required_signals_any": [
            "athlete", "sport equipment in use",
            "activity action", "trail", "sentier",
            "water sport", "surfboard", "kayak",
            "snow sport", "ski", "snowboard",
            "climbing action", "climber", "grimpeur",
            "bicycle", "cyclist", "vélo"
        ]
    },
    
    "nightlife": {
        "forbidden_signals": [
            "mountain trail daytime", "hiking path",
            "museum exhibit", "gallery artwork",
            "grocery market stalls", "fresh produce",
            "climbing wall holds", "via ferrata",
            "children playground", "kids workshop"
        ],
        "required_signals_any": [
            "bar counter", "comptoir", "cocktails",
            "pub interior", "night scene", "nuit",
            "club lights", "dance floor", "piste de danse",
            "live music stage", "DJ booth", "rooftop bar"
        ]
    },
    
    "wellness": {
        "forbidden_signals": [
            "nightclub", "dance floor", "DJ",
            "stadium", "arena", "competition",
            "mall", "shopping center",
            "concert crowd", "festival stage"
        ],
        "required_signals_any": [
            "spa", "thermal baths", "bain thermal",
            "massage", "treatment room",
            "yoga pose", "meditation", "zen",
            "relaxation setting", "wellness center"
        ]
    },
    
    "family": {
        "forbidden_signals": [
            "nightclub", "bar counter", "cocktails",
            "casino", "gambling", "slot machines",
            "adult nightlife", "concert mosh pit"
        ],
        "required_signals_any": [
            "kids", "children", "enfants",
            "playground", "play equipment",
            "theme park", "rides", "attractions",
            "family activity", "educational workshop",
            "zoo", "aquarium", "animals"
        ]
    }
}

# ============================================================================
# DÉTECTION "MATERIAL-ONLY" (objet seul sans contexte)
# ============================================================================

MATERIAL_ONLY_INDICATORS = [
    # Équipement seul
    "equipment close-up", "gear closeup", "object isolated",
    "product shot", "studio shot", "white background",
    
    # Sport/aventure
    "rope only", "corde seule", "carabiner only", "mousqueton seul",
    "skis alone", "skis seuls", "helmet only", "casque seul",
    "harness only", "harnais seul",
    
    # Divers
    "bottle only", "bouteille seule", "phone only", "téléphone seul",
    "shoe only", "chaussure seule", "tool close-up", "outil seul",
    
    # Contexte manquant
    "no context", "sans contexte", "isolated object", "objet isolé",
    "plain background", "fond uni"
]

# ============================================================================
# ACTIVITY VISIBILITY - Preuves visuelles d'activité obligatoires
# ============================================================================

ACTIVITY_VISUAL_PROOF = {
    # Escalade & Via Ferrata
    "escalade": ["climber", "grimpeur", "climbing", "person on rock", "harness visible", "rope in use"],
    "climbing": ["climber", "grimpeur", "climbing action", "person ascending", "holds visible with climber"],
    "via ferrata": ["climber", "person on cable", "harness", "helmet worn", "ladder in use", "cable with person"],
    "bouldering": ["climber", "person bouldering", "climbing action", "mat with climber"],
    
    # Sports nautiques
    "kayak": ["kayaker", "person kayaking", "paddle in use", "kayak in water with person"],
    "surf": ["surfer", "person surfing", "surfboard in water", "wave riding", "surf action"],
    "paddle": ["paddler", "person paddling", "paddle boarding", "SUP with person"],
    "plongée": ["diver", "diving", "person underwater", "scuba gear worn", "snorkeling"],
    "voile": ["sailing", "sailor", "boat sailing", "sail active", "person on sailboat"],
    
    # Sports de neige
    "ski": ["skier", "skiing", "person skiing", "ski action", "skis in use on slope"],
    "snowboard": ["snowboarder", "snowboarding", "person snowboarding", "board in action"],
    
    # Cyclisme
    "vélo": ["cyclist", "cycliste", "person cycling", "bicycle in use", "rider on bike"],
    "cycling": ["cyclist", "person on bicycle", "bike ride", "cycling action"],
    "vtt": ["mountain biker", "person biking", "cyclist on trail"],
    
    # Randonnée & Trekking
    "randonnée": ["hiker", "randonneur", "person hiking", "hikers on trail", "trekking"],
    "hiking": ["hiker", "person hiking", "hiking action", "backpack worn", "trail with hikers"],
    "trekking": ["trekker", "person trekking", "hiking group", "expedition"],
    
    # Sports aériens
    "parapente": ["paraglider", "person paragliding", "gliding", "paraglider in flight"],
    "parachute": ["parachuting", "person skydiving", "parachute open"],
    
    # Yoga & Fitness
    "yoga": ["yoga pose", "person doing yoga", "yoga practice", "yogi", "posture"],
    "fitness": ["person exercising", "workout", "exercise", "training in action"],
    "gym": ["person training", "workout", "exercise equipment in use"],
    
    # Sports collectifs & terrains
    "football": ["players", "joueurs", "match", "playing", "game"],
    "tennis": ["player", "joueur", "tennis match", "playing tennis"],
    "basketball": ["players", "game", "basketball action"],
    
    # Activités aquatiques douces
    "baignade": ["swimmers", "people swimming", "bathing", "swimming"],
    "piscine": ["swimmers", "people in pool", "swimming"],
    
    # Running & Jogging
    "running": ["runner", "coureur", "person running", "jogging"],
    "jogging": ["jogger", "person jogging", "running"],
    "course": ["runner", "running", "race"],
    
    # Parcours & exercices
    "parcours santé": ["person exercising", "equipment in use", "outdoor workout", "exercice", "exercising"],
    "parcours": ["people on course", "activity visible", "exercise stations", "exercising", "person exercising", "outdoor equipment", "workout"],
    "exercice": ["person exercising", "workout", "exercise action", "exercising"],
    
    # Observation
    "observation": ["people observing", "observers", "viewing", "binoculars in use", "people watching"],
    "safari": ["safari vehicle with people", "tourists observing", "wildlife viewing"],
    
    # Ateliers & Classes
    "atelier": ["people crafting", "workshop activity", "hands-on", "participants working"],
    "cours": ["class in session", "instructor", "students", "learning activity"],
    "cooking class": ["cooking", "people preparing food", "chef teaching", "kitchen activity"]
}

# Mots-clés d'activité dans les titres (détection)
ACTIVITY_KEYWORDS = list(ACTIVITY_VISUAL_PROOF.keys())

@dataclass
class CategoryRule:
    """Règles de validation pour une catégorie"""
    name: str
    aliases: List[str]
    required_keywords: List[str]  # Au moins UN doit être présent
    forbidden_keywords: List[str]  # Aucun ne doit être présent
    golden_set_slug: str  # Nom du dossier Cloudinary
    description: str  # Description pour le LLM
    sub_visual_types: Optional[List[str]] = None  # Types visuels spécifiques (ex: park_walk, botanical_garden)
    reject_dominant_subjects: bool = False  # Si True, rejeter si humains/animaux/machines dominent (>40%)
    macro: str = "general"  # Macro-domaine (shopping, culture, food, nature, sport_adventure, nightlife, wellness, family)
    subject_priority: str = "place_over_people"  # place_over_people | activity_over_people | people_allowed
    golden_priority: bool = False  # Si True, Golden Set prioritaire (pas fallback) pour catégories à forte ambiguïté

# ============================================================================
# CATÉGORIES CRITIQUES (PHASE 1)
# ============================================================================

CATEGORY_RULES: Dict[str, CategoryRule] = {
    
    # 🛍️ SHOPPING
    "shopping": CategoryRule(
        name="shopping",
        aliases=[
            "shopping", "centre commercial", "mall", "shopping center",
            "galerie marchande", "shopping mall", "retail", "boutiques"
        ],
        required_keywords=[
            "vitrines", "vitrine", "storefront", "shop window",
            "magasins", "boutiques", "stores", "shops",
            "galerie marchande", "shopping gallery", "mall interior",
            "enseignes", "commercial signage", "brand signs",
            "allées commerciales", "shopping aisle",
            "centre commercial", "shopping center"
        ],
        forbidden_keywords=[
            "château", "castle", "palais", "palace",
            "monument historique", "historic monument",
            "église", "church", "cathédrale", "cathedral",
            "escalier vide", "empty stairs", "rampe vide", "empty ramp",
            "parking vide", "empty parking",
            "bâtiment administratif", "administrative building",
            "façade résidentielle", "residential building",
            "architecture abstraite seule", "abstract architecture alone"
        ],
        golden_set_slug="shopping",
        description="Images montrant clairement des lieux de commerce : vitrines, intérieurs de centres commerciaux avec boutiques visibles, galeries marchandes, enseignes commerciales identifiables.",
        macro="shopping",
        subject_priority="place_over_people"
    ),
    
    # 🍽️ GASTRONOMIE (restaurants + street food + marchés)
    "gastronomie": CategoryRule(
        name="gastronomie",
        aliases=[
            "gastronomie", "restaurant", "bistro", "café", "brasserie",
            "street food", "food stall", "marché", "market", "food market",
            "marché alimentaire", "traditional market"
        ],
        required_keywords=[
            "nourriture", "food", "plats", "dishes",
            "restaurant", "café", "bistro",
            "tables dressées", "set tables", "dining tables",
            "étals", "market stalls", "food stands",
            "stand de nourriture", "food stall",
            "cuisine de rue", "street food",
            "produits frais", "fresh products",
            "marché", "market", "vendeurs", "vendors"
        ],
        forbidden_keywords=[
            "montagne", "mountain", "désert", "desert",
            "plage sans nourriture", "beach without food",
            "portrait isolé", "isolated portrait",
            "portrait of person", "person in isolated", "isolated setting",
            "bâtiment administratif", "administrative building",
            "route", "road", "autoroute", "highway",
            "parking", "empty space", "without food", "without restaurant"
        ],
        golden_set_slug="gastronomie",
        description="Images montrant de la nourriture, des restaurants réels, des marchés alimentaires, des étals, des cafés/terrasses, ou de la cuisine de rue. La nourriture ou le lieu de restauration doit être clairement visible."
    ),
    
    # 🏛️ CULTURE (musées + monuments + architecture)
    "culture": CategoryRule(
        name="culture",
        aliases=[
            "culture", "musée", "museum", "monument", "landmark",
            "monument historique", "historic monument", "heritage site",
            "architecture", "galerie", "gallery", "exposition", "exhibition"
        ],
        required_keywords=[
            "musée", "museum", "salle d'exposition", "exhibition hall",
            "monument", "landmark", "monument identifiable", "iconic monument",
            "architecture", "façade distinctive", "distinctive facade",
            "bâtiment culturel", "cultural building",
            "œuvres", "artworks", "exposition", "exhibition",
            "patrimoine", "heritage", "historique", "historic",
            "structure iconique", "iconic structure",
            # Common landmark names and descriptions (for Pexels/Unsplash)
            "tower", "tour", "eiffel", "colosseum", "coliseum",
            "pyramid", "pyramids", "sphinx", "louvre", "notre dame", "notre-dame",
            "big ben", "statue of liberty", "taj mahal", "machu picchu",
            "acropolis", "parthenon", "sagrada familia", "palace", "palais",
            "castle", "château", "chateau", "fortress", "citadel",
            "statue", "sculpture", "fountain", "fontaine",
            "bridge", "pont", "view of", "famous", "iconic",
            "historical", "ancient", "old town", "skyline",
            "panoramic", "panorama", "city view", "cathedral", "church",
            "temple", "mosque", "basilica", "capitol", "capitol building"
        ],
        forbidden_keywords=[
            "route", "road", "trafic", "traffic",
            "voitures au premier plan", "cars in foreground",
            "parking", "bouchon", "traffic jam",
            "rond-point", "roundabout",
            "intérieur vide sans contexte", "empty interior without context",
            "bâtiment moderne sans caractère", "modern building without character"
        ],
        golden_set_slug="culture",
        description="Images montrant des bâtiments culturels, monuments historiques identifiables, musées (avec salles d'exposition ou façade reconnaissable), architecture remarquable. Le sujet culturel doit être clairement identifiable."
    ),
    
    # 🌳 NATURE (parcs/jardins + randonnée)
    "nature": CategoryRule(
        name="nature",
        aliases=[
            "nature", "parc", "park", "jardin", "garden",
            "randonnée", "hiking", "trekking", "sentier", "trail",
            "parc naturel", "natural park", "jardin botanique", "botanical garden"
        ],
        required_keywords=[
            "végétation", "vegetation", "arbres", "trees",
            "parc", "park", "jardin", "garden",
            "sentier", "trail", "chemin", "path",
            "nature", "verdure", "greenery",
            "paysage naturel", "natural landscape",
            "randonnée", "hiking", "forêt", "forest",
            "plantes", "plants", "fleurs", "flowers"
        ],
        forbidden_keywords=[
            "haute montagne extrême", "extreme high mountain",
            "désert", "desert", "canyon",
            "route", "road", "autoroute", "highway",
            "parking", "bâtiment industriel", "industrial building",
            "image macro seule", "macro shot alone",
            "fleur isolée sans contexte", "isolated flower without context"
        ],
        golden_set_slug="nature",
        description="Images montrant des parcs, jardins, sentiers de randonnée, végétation, paysages naturels accessibles. La nature doit être le sujet principal. Éviter les paysages extrêmes non adaptés à la ville.",
        sub_visual_types=["park_walk", "urban_park", "botanical_garden", "forest_trail", "nature_reserve"],
        reject_dominant_subjects=True  # Rejeter si personnes/animaux dominent le cadre
    ),
    
    # 🏖️ PLAGES / DÉTENTE BORD DE MER
    "plage": CategoryRule(
        name="plage",
        aliases=[
            "plage", "beach", "mer", "sea", "océan", "ocean",
            "bord de mer", "seaside", "côte", "coast",
            "détente bord de mer", "beach relaxation"
        ],
        required_keywords=[
            "plage", "beach", "sable", "sand",
            "mer", "sea", "océan", "ocean",
            "bord de mer", "seaside", "côte", "coast",
            "eau", "water", "vagues", "waves",
            "parasol", "umbrella", "transat", "beach chair",
            "baignade", "swimming"
        ],
        forbidden_keywords=[
            "piscine", "swimming pool", "pool",
            "lac", "lake", "rivière", "river",
            "montagne", "mountain", "désert", "desert",
            "ville", "city", "urban",
            "intérieur", "interior",
            "parking", "route", "road"
        ],
        golden_set_slug="plage",
        description="Images montrant clairement une plage, la mer, le sable, l'ambiance bord de mer. Doit être une vraie plage maritime, pas une piscine ou un lac.",
        sub_visual_types=["sandy_beach", "rocky_coast", "beach_panorama", "seaside_relaxation"],
        reject_dominant_subjects=True  # Préférer paysage calme sans foule dominante
    ),
    
    # ============================================================================
    # 🧘 BIEN-ÊTRE & LIFESTYLE
    # ============================================================================
    
    "yoga_meditation": CategoryRule(
        name="yoga_meditation",
        aliases=["yoga", "meditation", "méditation", "mindfulness", "zen"],
        required_keywords=[
            "yoga", "meditation", "méditation",
            "posture", "mat", "tapis de yoga", "yoga mat",
            "zen", "peaceful", "calm", "serene",
            "practice", "pratique", "mindfulness",
            "studio", "outdoor yoga", "yoga extérieur"
        ],
        forbidden_keywords=[
            "gym equipment", "weights", "machines",
            "running", "cardio", "fitness intense",
            "crowded gym", "salle bondée"
        ],
        golden_set_slug="yoga_meditation",
        description="Images montrant la pratique du yoga ou de la méditation : postures, tapis, ambiance calme et sereine.",
        sub_visual_types=["outdoor_yoga", "studio_practice", "meditation_space", "zen_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    "spa_thermal": CategoryRule(
        name="spa_thermal",
        aliases=["spa", "thermal bath", "bain thermal", "hammam", "sauna", "wellness spa"],
        required_keywords=[
            "spa", "thermal", "bain", "bath",
            "hammam", "sauna", "jacuzzi",
            "wellness", "relaxation", "détente",
            "water", "eau", "steam", "vapeur",
            "massage", "treatment room", "salle de soin"
        ],
        forbidden_keywords=[
            "swimming pool", "piscine publique", "pool party",
            "beach", "plage", "ocean",
            "gym", "fitness", "sport"
        ],
        golden_set_slug="spa_thermal",
        description="Images montrant des espaces de spa, bains thermaux, hammams, saunas avec ambiance relaxante.",
        sub_visual_types=["thermal_pool", "hammam_interior", "spa_treatment", "relaxation_area"],
        reject_dominant_subjects=True
    ),
    
    "wellness_retreat": CategoryRule(
        name="wellness_retreat",
        aliases=["wellness", "retreat", "retraite bien-être", "health retreat"],
        required_keywords=[
            "retreat", "retraite", "wellness center",
            "peaceful", "nature", "calm",
            "meditation space", "yoga retreat",
            "holistic", "bien-être", "health"
        ],
        forbidden_keywords=[
            "hospital", "hôpital", "medical",
            "crowded", "foule", "urban",
            "industrial", "factory"
        ],
        golden_set_slug="wellness_retreat",
        description="Images de lieux de retraite bien-être dans des cadres naturels et paisibles.",
        sub_visual_types=["retreat_center", "wellness_architecture", "nature_setting"],
        reject_dominant_subjects=True
    ),
    
    "fitness_outdoor": CategoryRule(
        name="fitness_outdoor",
        aliases=["outdoor fitness", "fitness extérieur", "calisthenics", "street workout"],
        required_keywords=[
            "outdoor", "extérieur", "park fitness",
            "calisthenics", "workout", "exercise",
            "fitness equipment", "bars", "equipment",
            "training", "sport", "athletic"
        ],
        forbidden_keywords=[
            "indoor gym", "salle de sport",
            "machines", "treadmill",
            "swimming pool", "piscine"
        ],
        golden_set_slug="fitness_outdoor",
        description="Images d'équipements ou d'espaces fitness en extérieur.",
        sub_visual_types=["calisthenics_park", "outdoor_equipment", "training_area"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🎶 CULTURE & ÉVÉNEMENTS
    # ============================================================================
    
    "concerts_festivals": CategoryRule(
        name="concerts_festivals",
        aliases=["concert", "festival", "music festival", "festival de musique", "live concert"],
        required_keywords=[
            "concert", "festival", "stage", "scène",
            "crowd", "audience", "public",
            "lights", "lumières", "music",
            "outdoor festival", "festival extérieur",
            "performers", "artistes"
        ],
        forbidden_keywords=[
            "empty stage", "scène vide",
            "rehearsal", "répétition",
            "recording studio", "studio d'enregistrement"
        ],
        golden_set_slug="concerts_festivals",
        description="Images de concerts ou festivals avec public, scène, ambiance festive.",
        sub_visual_types=["outdoor_festival", "concert_hall", "live_stage", "festival_crowd"],
        reject_dominant_subjects=False
    ),
    
    "theatre_shows": CategoryRule(
        name="theatre_shows",
        aliases=["theatre", "theater", "théâtre", "show", "spectacle", "performance"],
        required_keywords=[
            "theatre", "theater", "théâtre",
            "stage", "scène", "performance",
            "actors", "acteurs", "show",
            "seats", "sièges", "auditorium",
            "curtain", "rideau"
        ],
        forbidden_keywords=[
            "cinema", "cinéma", "movie theater",
            "empty stage", "scène vide",
            "construction", "backstage chaos"
        ],
        golden_set_slug="theatre_shows",
        description="Images de salles de théâtre, scènes, spectacles vivants.",
        sub_visual_types=["theatre_interior", "stage_performance", "auditorium"],
        reject_dominant_subjects=False
    ),
    
    "live_music": CategoryRule(
        name="live_music",
        aliases=["live music", "musique live", "music venue", "jazz club", "music bar"],
        required_keywords=[
            "live music", "musicians", "musiciens",
            "instruments", "band", "groupe",
            "performance", "concert", "venue",
            "music bar", "jazz", "acoustic"
        ],
        forbidden_keywords=[
            "recording studio", "studio",
            "DJ equipment", "nightclub lights",
            "empty venue", "lieu vide"
        ],
        golden_set_slug="live_music",
        description="Images de musique live dans des bars, clubs de jazz, petites salles.",
        sub_visual_types=["jazz_club", "music_bar", "acoustic_performance", "small_venue"],
        reject_dominant_subjects=False
    ),
    
    "street_performance": CategoryRule(
        name="street_performance",
        aliases=["street art", "busker", "street performer", "artiste de rue"],
        required_keywords=[
            "street", "rue", "performer", "artiste",
            "performance", "busker", "public space",
            "urban", "outdoor", "extérieur",
            "audience", "crowd", "passers-by"
        ],
        forbidden_keywords=[
            "indoor", "intérieur", "stage",
            "empty street", "rue vide",
            "traffic", "trafic dense"
        ],
        golden_set_slug="street_performance",
        description="Images d'artistes de rue, performances dans l'espace public.",
        sub_visual_types=["musician_street", "artist_performance", "public_space"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🍸 VIE NOCTURNE
    # ============================================================================
    
    "bars_pubs": CategoryRule(
        name="bars_pubs",
        aliases=["bar", "pub", "local bar", "beer bar", "wine bar"],
        required_keywords=[
            "bar", "pub", "counter", "comptoir",
            "drinks", "boissons", "bottles", "bouteilles",
            "interior", "intérieur", "warm lighting",
            "ambiance", "atmosphere", "cozy"
        ],
        forbidden_keywords=[
            "restaurant", "dining tables", "tables de restaurant",
            "nightclub", "dance floor", "piste de danse",
            "empty room", "salle vide", "daylight", "jour"
        ],
        golden_set_slug="bars_pubs",
        description="Images de bars ou pubs avec comptoir, ambiance chaleureuse, éclairage tamisé.",
        sub_visual_types=["bar_interior", "pub_atmosphere", "bar_counter", "cozy_bar"],
        reject_dominant_subjects=False
    ),
    
    "cocktail_bars": CategoryRule(
        name="cocktail_bars",
        aliases=["cocktail bar", "mixology", "bar à cocktails", "speakeasy bar"],
        required_keywords=[
            "cocktail", "mixology", "bar",
            "drinks", "glasses", "verres",
            "bartender", "barman", "elegant",
            "atmosphere", "ambiance", "lighting"
        ],
        forbidden_keywords=[
            "beer bar", "wine cellar",
            "nightclub", "dance floor",
            "restaurant", "dining"
        ],
        golden_set_slug="cocktail_bars",
        description="Images de bars à cocktails élégants avec ambiance raffinée.",
        sub_visual_types=["elegant_bar", "cocktail_preparation", "sophisticated_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    "nightclubs": CategoryRule(
        name="nightclubs",
        aliases=["nightclub", "club", "boîte de nuit", "dance club", "disco"],
        required_keywords=[
            "nightclub", "club", "boîte",
            "dance floor", "piste de danse",
            "DJ", "music", "lights", "lumières",
            "crowd", "foule", "dancing",
            "night", "nuit"
        ],
        forbidden_keywords=[
            "bar counter", "comptoir de bar",
            "restaurant", "quiet", "calme",
            "empty", "vide", "daylight"
        ],
        golden_set_slug="nightclubs",
        description="Images de boîtes de nuit avec piste de danse, DJ, lumières, ambiance festive.",
        sub_visual_types=["dance_floor", "dj_booth", "club_lights", "party_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    "rooftop_bars": CategoryRule(
        name="rooftop_bars",
        aliases=["rooftop", "rooftop bar", "bar en terrasse", "skybar", "terrace bar"],
        required_keywords=[
            "rooftop", "terrace", "terrasse",
            "skyline", "view", "vue",
            "outdoor", "extérieur", "city view",
            "bar", "drinks", "night", "evening"
        ],
        forbidden_keywords=[
            "indoor", "intérieur",
            "ground floor", "rez-de-chaussée",
            "no view", "parking"
        ],
        golden_set_slug="rooftop_bars",
        description="Images de bars en rooftop avec vue sur la ville.",
        sub_visual_types=["skyline_view", "terrace_bar", "city_panorama", "evening_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🧒 FAMILLE & ENFANTS
    # ============================================================================
    
    "kids_workshops": CategoryRule(
        name="kids_workshops",
        aliases=["kids workshop", "atelier enfants", "children activities", "creative workshop"],
        required_keywords=[
            "workshop", "atelier", "children", "enfants",
            "creative", "créatif", "activity",
            "craft", "artisanat", "learning",
            "kids", "educational", "éducatif"
        ],
        forbidden_keywords=[
            "adult only", "adultes seulement",
            "industrial", "dangerous",
            "empty room", "no activity"
        ],
        golden_set_slug="kids_workshops",
        description="Images d'ateliers créatifs pour enfants avec activités éducatives.",
        sub_visual_types=["craft_workshop", "educational_activity", "creative_space"],
        reject_dominant_subjects=False
    ),
    
    "playgrounds": CategoryRule(
        name="playgrounds",
        aliases=["playground", "aire de jeux", "play area", "children playground"],
        required_keywords=[
            "playground", "aire de jeux", "play",
            "swings", "balançoires", "slide", "toboggan",
            "equipment", "équipement", "outdoor",
            "children", "kids", "park"
        ],
        forbidden_keywords=[
            "indoor", "adult gym",
            "construction site", "chantier",
            "abandoned", "abandonné"
        ],
        golden_set_slug="playgrounds",
        description="Images d'aires de jeux pour enfants avec équipements visibles.",
        sub_visual_types=["outdoor_playground", "play_equipment", "park_playground"],
        reject_dominant_subjects=False
    ),
    
    "theme_parks": CategoryRule(
        name="theme_parks",
        aliases=["theme park", "parc d'attractions", "amusement park", "attraction park"],
        required_keywords=[
            "theme park", "parc d'attractions",
            "rides", "attractions", "rollercoaster",
            "amusement", "entertainment",
            "park", "visitors", "fun"
        ],
        forbidden_keywords=[
            "construction", "chantier",
            "parking lot", "empty park",
            "industrial area"
        ],
        golden_set_slug="theme_parks",
        description="Images de parcs d'attractions avec manèges et attractions visibles.",
        sub_visual_types=["rides_attractions", "theme_area", "park_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    "zoos_aquariums": CategoryRule(
        name="zoos_aquariums",
        aliases=["zoo", "aquarium", "wildlife park", "parc animalier"],
        required_keywords=[
            "zoo", "aquarium", "animals", "animaux",
            "enclosure", "enclos", "habitat",
            "wildlife", "marine life",
            "visitors", "educational"
        ],
        forbidden_keywords=[
            "wild nature", "nature sauvage",
            "hunting", "chasse",
            "abandoned", "abandonné"
        ],
        golden_set_slug="zoos_aquariums",
        description="Images de zoos ou aquariums avec infrastructures et espaces pour animaux.",
        sub_visual_types=["zoo_enclosure", "aquarium_tanks", "wildlife_habitat"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🛍️ SHOPPING & ARTISANAT
    # ============================================================================
    
    "local_shops": CategoryRule(
        name="local_shops",
        aliases=["local shop", "boutique locale", "independent shop", "small business"],
        required_keywords=[
            "shop", "boutique", "store", "magasin",
            "local", "independent", "small",
            "storefront", "vitrine", "products",
            "interior", "shelves", "rayons"
        ],
        forbidden_keywords=[
            "shopping mall", "centre commercial",
            "chain stores", "corporate brands",
            "large mall", "grande surface",
            "warehouse", "entrepôt"
        ],
        golden_set_slug="local_shops",
        description="Images de petites boutiques locales indépendantes avec caractère unique.",
        sub_visual_types=["storefront", "shop_interior", "local_products", "independent_store"],
        reject_dominant_subjects=False
    ),
    
    "artisan_markets": CategoryRule(
        name="artisan_markets",
        aliases=["artisan market", "marché artisanal", "craft market", "handmade market"],
        required_keywords=[
            "market", "marché", "artisan", "craft",
            "handmade", "fait main", "stalls", "stands",
            "products", "produits", "vendors",
            "local", "traditional"
        ],
        forbidden_keywords=[
            "supermarket", "supermarché",
            "industrial", "factory",
            "empty market", "marché vide"
        ],
        golden_set_slug="artisan_markets",
        description="Images de marchés artisanaux avec stands et produits faits main.",
        sub_visual_types=["craft_stalls", "handmade_products", "market_atmosphere"],
        reject_dominant_subjects=False
    ),
    
    "souvenirs_crafts": CategoryRule(
        name="souvenirs_crafts",
        aliases=["souvenirs", "crafts", "artisanat", "handicrafts", "gift shop"],
        required_keywords=[
            "souvenirs", "crafts", "artisanat",
            "handmade", "fait main", "local",
            "shop", "boutique", "products",
            "traditional", "authentic"
        ],
        forbidden_keywords=[
            "factory", "usine", "industrial",
            "mass production", "production de masse",
            "warehouse"
        ],
        golden_set_slug="souvenirs_crafts",
        description="Images de boutiques d'artisanat et souvenirs avec produits locaux.",
        sub_visual_types=["craft_shop", "souvenir_display", "handmade_items"],
        reject_dominant_subjects=False
    ),
    
    "luxury_fashion": CategoryRule(
        name="luxury_fashion",
        aliases=["luxury", "fashion", "haute couture", "designer", "luxury boutique"],
        required_keywords=[
            "luxury", "luxe", "fashion", "mode",
            "designer", "haute couture",
            "boutique", "elegant", "élégant",
            "brand", "marque", "high-end"
        ],
        forbidden_keywords=[
            "thrift shop", "friperie",
            "market", "marché",
            "warehouse", "discount"
        ],
        golden_set_slug="luxury_fashion",
        description="Images de boutiques de mode de luxe avec ambiance élégante.",
        sub_visual_types=["luxury_interior", "designer_boutique", "elegant_display"],
        reject_dominant_subjects=False
    ),
    
    "concept_stores": CategoryRule(
        name="concept_stores",
        aliases=["concept store", "lifestyle store", "design shop", "boutique concept"],
        required_keywords=[
            "concept store", "lifestyle", "design",
            "modern", "contemporary", "unique",
            "curated", "sélection", "products",
            "interior", "space", "espace"
        ],
        forbidden_keywords=[
            "traditional shop", "boutique traditionnelle",
            "warehouse", "entrepôt",
            "supermarket"
        ],
        golden_set_slug="concept_stores",
        description="Images de concept stores modernes avec design soigné.",
        sub_visual_types=["modern_interior", "curated_selection", "design_space"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🌍 EXPÉRIENCES & TOURISME ALTERNATIF
    # ============================================================================
    
    "guided_local_tours": CategoryRule(
        name="guided_local_tours",
        aliases=["guided tour", "visite guidée", "local guide", "tour group"],
        required_keywords=[
            "tour", "visite", "guide", "group",
            "tourists", "touristes", "walking",
            "local", "city tour", "guided",
            "exploration", "discovery"
        ],
        forbidden_keywords=[
            "empty street", "rue vide",
            "solo travel", "voyage solo",
            "bus tour", "tour en bus"
        ],
        golden_set_slug="guided_local_tours",
        description="Images de visites guidées avec guide et groupe de touristes.",
        sub_visual_types=["walking_tour", "guide_explanation", "tour_group"],
        reject_dominant_subjects=False
    ),
    
    "local_classes": CategoryRule(
        name="local_classes",
        aliases=["cooking class", "cours de cuisine", "workshop", "atelier", "class"],
        required_keywords=[
            "class", "cours", "workshop", "atelier",
            "cooking", "cuisine", "learning",
            "instructor", "professeur", "participants",
            "hands-on", "pratique"
        ],
        forbidden_keywords=[
            "classroom", "salle de classe vide",
            "conference", "conférence",
            "lecture hall", "amphithéâtre"
        ],
        golden_set_slug="local_classes",
        description="Images de cours locaux avec participants en activité.",
        sub_visual_types=["cooking_class", "craft_workshop", "hands_on_activity"],
        reject_dominant_subjects=False
    ),
    
    "volunteering": CategoryRule(
        name="volunteering",
        aliases=["volunteering", "volontariat", "volunteer work", "community service"],
        required_keywords=[
            "volunteering", "volontariat", "volunteer",
            "community", "communauté", "helping",
            "project", "projet", "teamwork",
            "social", "impact"
        ],
        forbidden_keywords=[
            "office", "bureau",
            "construction site", "chantier",
            "industrial"
        ],
        golden_set_slug="volunteering",
        description="Images d'activités de volontariat et projets communautaires.",
        sub_visual_types=["community_project", "volunteer_activity", "team_work"],
        reject_dominant_subjects=False
    ),
    
    "sustainable_tourism": CategoryRule(
        name="sustainable_tourism",
        aliases=["sustainable", "eco-tourism", "écotourisme", "responsible travel"],
        required_keywords=[
            "sustainable", "durable", "eco",
            "nature", "environment", "environnement",
            "responsible", "responsable",
            "local", "community", "authentic"
        ],
        forbidden_keywords=[
            "mass tourism", "tourisme de masse",
            "industrial", "pollution",
            "overcrowded", "surpeuplé"
        ],
        golden_set_slug="sustainable_tourism",
        description="Images de tourisme durable avec respect de l'environnement et communautés locales.",
        sub_visual_types=["eco_accommodation", "nature_respect", "local_community"],
        reject_dominant_subjects=False
    ),
    
    "digital_nomads": CategoryRule(
        name="digital_nomads",
        aliases=["coworking", "digital nomad", "remote work", "travail à distance"],
        required_keywords=[
            "coworking", "workspace", "remote",
            "laptop", "work", "travail",
            "digital", "nomad", "flexible",
            "coffee shop work", "workspace"
        ],
        forbidden_keywords=[
            "corporate office", "bureau corporate",
            "cubicles", "box",
            "factory", "usine"
        ],
        golden_set_slug="digital_nomads",
        description="Images d'espaces de coworking ou lieux adaptés au travail nomade.",
        sub_visual_types=["coworking_space", "cafe_workspace", "remote_setup"],
        reject_dominant_subjects=False
    ),
    
    # ============================================================================
    # 🚐 VOYAGE & EXPLORATION
    # ============================================================================
    
    "road_trips": CategoryRule(
        name="road_trips",
        aliases=["road trip", "route", "scenic drive", "route panoramique"],
        required_keywords=[
            "road", "route", "highway", "autoroute",
            "drive", "conduite", "scenic", "panoramique",
            "landscape", "paysage", "journey",
            "travel", "voyage"
        ],
        forbidden_keywords=[
            "traffic jam", "embouteillage",
            "parking lot", "parking",
            "construction", "chantier",
            "urban traffic", "trafic urbain"
        ],
        golden_set_slug="road_trips",
        description="Images de routes panoramiques et paysages de road trip.",
        sub_visual_types=["scenic_road", "highway_landscape", "mountain_drive", "coastal_route"],
        reject_dominant_subjects=False
    ),
    
    "van_life": CategoryRule(
        name="van_life",
        aliases=["van life", "camper van", "van aménagé", "vanlife", "camping car"],
        required_keywords=[
            "van", "camper", "camping car",
            "van life", "mobile home",
            "interior", "aménagement",
            "travel", "voyage", "nomad"
        ],
        forbidden_keywords=[
            "truck", "camion",
            "delivery van", "camionnette de livraison",
            "parking lot", "abandoned"
        ],
        golden_set_slug="van_life",
        description="Images de vans aménagés pour le voyage et la vie nomade.",
        sub_visual_types=["van_interior", "van_landscape", "mobile_living"],
        reject_dominant_subjects=False
    ),
    
    "scenic_routes": CategoryRule(
        name="scenic_routes",
        aliases=["scenic route", "panoramic road", "route panoramique", "beautiful drive"],
        required_keywords=[
            "scenic", "panoramic", "panoramique",
            "view", "vue", "landscape", "paysage",
            "route", "road", "drive",
            "nature", "mountains", "coast"
        ],
        forbidden_keywords=[
            "traffic", "trafic",
            "urban", "city center",
            "construction", "industrial"
        ],
        golden_set_slug="scenic_routes",
        description="Images de routes panoramiques avec beaux paysages.",
        sub_visual_types=["mountain_pass", "coastal_drive", "countryside_road"],
        reject_dominant_subjects=True
    ),
    
    "travel_photography": CategoryRule(
        name="travel_photography",
        aliases=["travel photo", "photography spot", "lieu photo", "photo location"],
        required_keywords=[
            "photography", "photo", "scenic",
            "landmark", "monument", "iconic",
            "travel", "voyage", "destination",
            "viewpoint", "point de vue"
        ],
        forbidden_keywords=[
            "studio", "indoor photo studio",
            "construction", "chantier",
            "private property", "propriété privée"
        ],
        golden_set_slug="travel_photography",
        description="Images de lieux photogéniques et points de vue remarquables.",
        sub_visual_types=["viewpoint", "iconic_spot", "photo_location"],
        reject_dominant_subjects=True
    ),
    
    "slow_travel": CategoryRule(
        name="slow_travel",
        aliases=["slow travel", "voyage lent", "mindful travel", "authentic travel"],
        required_keywords=[
            "slow", "lent", "peaceful", "paisible",
            "authentic", "authentique", "local",
            "calm", "calme", "relaxed",
            "traditional", "nature"
        ],
        forbidden_keywords=[
            "crowded", "bondé", "rush", "précipitation",
            "mass tourism", "tourisme de masse",
            "airport", "aéroport"
        ],
        golden_set_slug="slow_travel",
        description="Images évoquant le voyage lent et authentique, ambiance paisible.",
        sub_visual_types=["peaceful_destination", "local_experience", "calm_atmosphere"],
        reject_dominant_subjects=True
    )
}

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def get_category_rule(category: str) -> Optional[CategoryRule]:
    """
    Récupère les règles pour une catégorie donnée.
    Essaie d'abord avec le nom exact, puis cherche dans les aliases.
    """
    category_lower = category.lower().strip()
    
    # Recherche exacte
    if category_lower in CATEGORY_RULES:
        return CATEGORY_RULES[category_lower]
    
    # Recherche dans les aliases
    for rule in CATEGORY_RULES.values():
        if category_lower in [alias.lower() for alias in rule.aliases]:
            return rule
    
    return None

def normalize_category(category: str) -> str:
    """
    Normalise un nom de catégorie vers sa forme canonique.
    """
    rule = get_category_rule(category)
    return rule.name if rule else category.lower()

def get_all_categories() -> List[str]:
    """Retourne la liste de toutes les catégories supportées."""
    return list(CATEGORY_RULES.keys())

# ============================================================================
# VALIDATION
# ============================================================================

def check_required_keywords(description: str, keywords: List[str]) -> bool:
    """
    Vérifie si AU MOINS UN keyword requis est présent dans la description.
    """
    description_lower = description.lower()
    return any(keyword.lower() in description_lower for keyword in keywords)

def check_forbidden_keywords(description: str, keywords: List[str]) -> bool:
    """
    Vérifie si AUCUN keyword interdit n'est présent dans la description.
    Retourne True si aucun keyword interdit trouvé (OK), False sinon.
    """
    description_lower = description.lower()
    return not any(keyword.lower() in description_lower for keyword in keywords)

def check_material_only(description: str) -> bool:
    """
    Vérifie si l'image montre uniquement du matériel/objet sans contexte d'activité.
    
    Returns:
        True si material-only détecté, False sinon
    """
    description_lower = description.lower()
    return any(indicator in description_lower for indicator in MATERIAL_ONLY_INDICATORS)


def detect_activity_in_title(title: str) -> Optional[str]:
    """
    Détecte si une activité explicite est mentionnée dans le titre.
    
    Args:
        title: Titre de l'activité
    
    Returns:
        Nom de l'activité détectée ou None
    """
    title_lower = title.lower()
    
    # Trier les mots-clés par longueur décroissante pour détecter les plus spécifiques d'abord
    # (ex: "parcours santé" avant "parcours")
    sorted_keywords = sorted(ACTIVITY_KEYWORDS, key=len, reverse=True)
    
    # Rechercher les mots-clés d'activité dans le titre
    for activity_keyword in sorted_keywords:
        if activity_keyword.lower() in title_lower:
            return activity_keyword
    
    return None


def check_activity_visibility(activity_title: str, image_description: str) -> tuple[bool, str]:
    """
    Vérifie si l'activité mentionnée dans le titre est visuellement présente dans l'image.
    
    RÈGLE FONDAMENTALE : Si une activité est explicitement mentionnée,
    l'image DOIT montrer cette activité (personne + action OU équipement en usage).
    Un lieu seul n'est PAS suffisant.
    
    Args:
        activity_title: Titre de l'activité
        image_description: Description de l'image
    
    Returns:
        (is_visible: bool, reason: str)
    """
    # Détecter l'activité dans le titre
    detected_activity = detect_activity_in_title(activity_title)
    
    if not detected_activity:
        # Pas d'activité explicite détectée, on passe la validation
        return True, "Aucune activité explicite à valider"
    
    # Récupérer les preuves visuelles requises
    if detected_activity not in ACTIVITY_VISUAL_PROOF:
        # Activité détectée mais pas de règles définies, on passe
        return True, f"Activité '{detected_activity}' sans règles de visibilité"
    
    required_proofs = ACTIVITY_VISUAL_PROOF[detected_activity]
    description_lower = image_description.lower()
    
    # Vérifier si AU MOINS UNE preuve visuelle est présente
    proof_found = any(proof.lower() in description_lower for proof in required_proofs)
    
    if not proof_found:
        return False, f"❌ Activité '{detected_activity}' mentionnée mais non visible (lieu seul insuffisant)"
    
    return True, f"✅ Activité '{detected_activity}' visuellement présente"


def check_macro_contradiction(description: str, macro: str) -> tuple[bool, str]:
    """
    Vérifie si l'image contient des signaux visuels contradictoires avec le macro-domaine.
    
    RÈGLE FONDAMENTALE : Éviter les catégories croisées
    - Théâtre pour escalade → REJET
    - Château pour shopping → REJET
    - Montagne pour marché → REJET
    
    Returns:
        (has_contradiction: bool, reason: str)
    """
    if macro not in MACRO_SIGNALS:
        return False, ""
    
    description_lower = description.lower()
    macro_rules = MACRO_SIGNALS[macro]
    
    # Vérifier signaux interdits (BLOQUANT)
    for forbidden in macro_rules["forbidden_signals"]:
        if forbidden.lower() in description_lower:
            return True, f"Signal contradictoire détecté: '{forbidden}' incompatible avec macro '{macro}'"
    
    # Vérifier qu'AU MOINS UN signal requis est présent
    has_required = any(
        required.lower() in description_lower 
        for required in macro_rules["required_signals_any"]
    )
    
    if not has_required:
        return True, f"Aucun signal visuel requis pour macro '{macro}'"
    
    return False, ""


def check_dominant_subjects(description: str) -> bool:
    """
    Vérifie si des sujets non désirés (humains, animaux, machines) dominent l'image.
    
    Indicateurs de domination (>40% du cadre) :
    - Personnes au premier plan
    - Foule importante
    - Animaux en gros plan
    - Véhicules/machines au premier plan
    
    Returns:
        True si image semble dominée par ces sujets, False sinon
    """
    description_lower = description.lower()
    
    # Indicateurs de domination humaine/animale/mécanique
    dominant_indicators = [
        # Humains dominants
        "people in foreground", "crowd", "crowded", "person in foreground",
        "group of people", "many people", "foule", "gens au premier plan",
        "personnes au premier plan", "beaucoup de monde",
        
        # Animaux dominants
        "animal in foreground", "animal close-up", "close up of animal",
        "animaux au premier plan", "gros plan animal",
        
        # Machines/véhicules dominants
        "vehicle in foreground", "car in foreground", "machine in foreground",
        "véhicule au premier plan", "voiture au premier plan"
    ]
    
    # Vérifier si au moins un indicateur de domination est présent
    return any(indicator in description_lower for indicator in dominant_indicators)


def validate_image_for_category(
    category: str,
    image_description: str,
    image_url: str = ""
) -> tuple[bool, str]:
    """
    Valide une image selon les règles de sa catégorie.
    
    Pipeline de validation (ordre d'exécution) :
    1. CONTRADICTION GUARD (macro-domaine)
    2. MATERIAL-ONLY guard
    3. Keywords interdits (catégorie spécifique)
    4. Keywords requis (catégorie spécifique)
    5. Domination de sujets (si activé)
    
    Returns:
        (is_valid: bool, reason: str)
    """
    rule = get_category_rule(category)
    
    if not rule:
        # Catégorie non supportée, on accepte par défaut
        return True, "Catégorie non définie, validation passée"
    
    # 🚨 ÉTAPE 1 : CONTRADICTION GUARD (macro-domaine)
    has_contradiction, contradiction_reason = check_macro_contradiction(
        image_description, 
        rule.macro
    )
    
    if has_contradiction:
        return False, f"❌ Contradiction macro: {contradiction_reason}"
    
    # 🚨 ÉTAPE 2 : MATERIAL-ONLY guard
    if check_material_only(image_description):
        return False, f"❌ Material-only: Image montre uniquement du matériel sans contexte d'activité/lieu"
    
    # 🚨 ÉTAPE 3 : Vérifier les keywords interdits (catégorie spécifique)
    if not check_forbidden_keywords(image_description, rule.forbidden_keywords):
        return False, f"Image contient un élément interdit pour la catégorie '{category}'"
    
    # 🚨 ÉTAPE 4 : Vérifier les keywords requis (catégorie spécifique)
    if not check_required_keywords(image_description, rule.required_keywords):
        return False, f"Image ne contient aucun élément requis pour la catégorie '{category}'"
    
    # 🚨 ÉTAPE 5 : Vérifier la domination de sujets (si activée pour la catégorie)
    if rule.reject_dominant_subjects:
        if check_dominant_subjects(image_description):
            return False, f"Sujet dominant inapproprié (personnes/animaux/machines au premier plan)"
    
    return True, f"✅ Image valide pour la catégorie '{category}'"
