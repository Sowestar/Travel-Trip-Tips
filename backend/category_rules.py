"""
🏷️ CATEGORY RULES - Système universel de validation d'images par catégorie

Définit pour chaque catégorie :
- Aliases (noms alternatifs)
- Keywords visuels OBLIGATOIRES (présence vérifiée)
- Interdictions visuelles BLOQUANTES
- Golden Set slug (référence Cloudinary)

Règle fondamentale : Une image est acceptée UNIQUEMENT si son contenu visuel 
correspond explicitement à l'activité.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass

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
        description="Images montrant clairement des lieux de commerce : vitrines, intérieurs de centres commerciaux avec boutiques visibles, galeries marchandes, enseignes commerciales identifiables."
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
            "structure iconique", "iconic structure"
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
    
    Returns:
        (is_valid: bool, reason: str)
    """
    rule = get_category_rule(category)
    
    if not rule:
        # Catégorie non supportée, on accepte par défaut
        return True, "Catégorie non définie, validation passée"
    
    # Vérifier les keywords interdits
    if not check_forbidden_keywords(image_description, rule.forbidden_keywords):
        return False, f"Image contient un élément interdit pour la catégorie '{category}'"
    
    # Vérifier les keywords requis
    if not check_required_keywords(image_description, rule.required_keywords):
        return False, f"Image ne contient aucun élément requis pour la catégorie '{category}'"
    
    # Nouvelle règle : Vérifier la domination de sujets (si activée pour la catégorie)
    if rule.reject_dominant_subjects:
        if check_dominant_subjects(image_description):
            return False, f"Sujet dominant inapproprié (personnes/animaux/machines au premier plan)"
    
    return True, f"Image valide pour la catégorie '{category}'"
