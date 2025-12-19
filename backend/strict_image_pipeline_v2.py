"""
🔒 STRICT IMAGE PIPELINE V2 - Correctifs Shopping Définitifs

RÈGLE FONDAMENTALE : Aucune image sans preuve visuelle de l'activité

Pipeline v2 :
1. ROUTING CATÉGORIE (Parc → nature, marché → food)
2. SOUS-TYPE SHOPPING (mall, passage, street)
3. SIGNAUX REQUIS OBLIGATOIRES (au moins 1)
4. CONTRADICTION GUARD (monuments, stades, paysages → REJET)
5. GOLDEN SET PRIORITAIRE (si score < 85)

Auteur: Correctifs shopping v2
"""

import logging
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# ============================================================================
# 1. PREUVES COMMERCIALES OBLIGATOIRES (au moins 1 REQUIS pour shopping)
# ============================================================================

# 🔒 PREUVES COMMERCIALES FORTES - Éléments de vente visibles OBLIGATOIRES
COMMERCIAL_PROOF_SIGNALS = [
    # Enseignes commerciales (preuve forte)
    "store sign", "shop sign", "retail sign", "brand sign", "neon sign",
    "enseigne", "signage", "logo store", "shop logo", "brand logo",
    # Vitrines avec produits (preuve forte)
    "shop window", "store window", "display window", "window display",
    "vitrine", "showcase", "étalage", "window shopping",
    # Intérieur magasin (preuve forte)
    "store interior", "shop interior", "retail interior", "inside store",
    "inside shop", "mall interior", "shopping mall interior",
    "intérieur magasin", "intérieur boutique",
    # Rayons / produits (preuve forte)
    "shelves with products", "retail shelves", "merchandise display",
    "products on shelves", "goods display", "présentoirs", "rayons",
    # Étals de marché (preuve forte)
    "market stall", "vendor stall", "food stall", "étal", "stand marché",
    # Façades commerciales actives (avec enseignes visibles)
    "storefront with sign", "shop front sign", "retail storefront"
]

# 🔒 SIGNAUX SHOPPING GÉNÉRAUX (moins stricts, utilisés en backup)
SHOPPING_REQUIRED_SIGNALS = [
    # Façades de boutiques
    "shopfront", "storefront", "shop front", "store front",
    "façade boutique", "facade boutique", "boutique facade",
    # Vitrines
    "shop window", "display window", "vitrine", "window display",
    "store window", "showcase", "étalage",
    # Intérieur centre commercial
    "mall interior", "shopping mall interior", "mall corridor",
    "centre commercial intérieur", "galerie marchande",
    # Galeries couvertes
    "shopping arcade", "covered passage", "passage couvert",
    "arcade", "covered gallery", "galerie couverte",
    # Enseignes commerciales
    "retail signage", "brand sign", "store sign", "shop sign",
    "enseigne", "commercial signage", "neon sign store",
    # Rayons / présentoirs
    "shelves", "products display", "retail shelves", "rayons",
    "présentoirs", "merchandise", "goods display",
    # Autres preuves shopping
    "retail store", "clothing store", "fashion store",
    "boutiques", "shops", "stores", "magasins"
]

# 🚫 SIGNAUX ARCHITECTURE/URBAIN SANS COMMERCE (à REJETER)
ARCHITECTURE_ONLY_SIGNALS = [
    # Bâtiments sans activité commerciale
    "building facade", "building exterior", "architecture only",
    "architectural", "façade bâtiment", "modern building",
    "historic building", "old building", "classical building",
    # Scènes urbaines sans commerce
    "urban scene", "city scene", "street scene", "cityscape",
    "city view", "urban landscape", "downtown", "city center",
    # Transport/véhicules (pas shopping)
    "bicycle", "bike", "vélo", "car", "voiture", "bus", "tram",
    "metro", "subway", "train", "parking",
    # Espaces publics sans commerce
    "public square", "plaza", "place publique", "esplanade",
    "fountain", "fontaine", "statue", "sculpture",
    # Vues extérieures génériques
    "exterior view", "outside view", "outdoor", "exterior"
]

# ============================================================================
# 2. CONTRADICTION GUARD - SIGNAUX INTERDITS (any 1 = REJECT)
# ============================================================================

SHOPPING_FORBIDDEN_SIGNALS = [
    # Monuments célèbres
    "castle", "château", "chateau", "palace", "palais",
    "abbey", "abbaye", "cathedral", "cathédrale", "church", "église",
    "temple", "mosque", "mosquée", "monastery", "monastère",
    # Landmarks mondiaux célèbres
    "mont-saint-michel", "mont saint michel", "taj mahal", "pyramids", "pyramides",
    "eiffel tower", "tour eiffel", "colosseum", "colisée",
    "big ben", "statue of liberty", "great wall", "machu picchu",
    "sagrada familia", "notre-dame", "versailles",
    # Nature / Paysages
    "mountain", "montagne", "mountains", "peak", "summit", "sommet",
    "snow", "neige", "glacier", "alpine", "alpin",
    "beach", "plage", "coastline", "côte", "ocean", "océan", "sea", "mer",
    "desert", "désert", "dune", "sahara",
    "forest", "forêt", "jungle", "rainforest", "woods", "bois",
    "lake", "lac", "river", "rivière", "waterfall", "cascade",
    "landscape", "paysage", "scenic view", "panorama", "vista",
    # Vues aériennes
    "aerial view", "vue aérienne", "drone view", "drone shot",
    "bird's eye", "bird eye", "from above", "overhead view",
    # Stades / Sports
    "stadium", "stade", "arena", "arène", "sports field", "terrain de sport",
    "football field", "soccer field", "tennis court", "basketball court",
    "rugby", "golf course", "athletic track", "piste",
    # Animaux
    "animal", "wildlife", "fauna", "zoo", "safari",
    "otter", "loutre", "bird", "oiseau", "deer", "cerf",
    # Parcs naturels
    "park landscape", "parc paysage", "garden landscape", "jardin paysage",
    "nature reserve", "réserve naturelle", "botanical garden", "jardin botanique"
]

# ============================================================================
# 3. SOUS-TYPES SHOPPING AVEC MAPPING AUTOMATIQUE
# ============================================================================

@dataclass
class ShoppingSubType:
    """Sous-type de shopping avec règles spécifiques"""
    name: str
    required_signals: List[str]
    forbidden_signals: List[str]
    golden_priority: bool = True
    score_threshold: int = 85


SHOPPING_SUBTYPES: Dict[str, ShoppingSubType] = {
    "shopping_mall": ShoppingSubType(
        name="shopping_mall",
        required_signals=[
            "mall interior", "shopping mall", "centre commercial",
            "mall corridor", "shopping center", "storefronts corridor",
            "retail stores", "mall shops", "commercial center"
        ],
        forbidden_signals=SHOPPING_FORBIDDEN_SIGNALS,
        golden_priority=True,
        score_threshold=85
    ),
    
    "covered_passage": ShoppingSubType(
        name="covered_passage",
        required_signals=[
            "covered arcade", "passage couvert", "galerie marchande",
            "covered passage", "shopping arcade", "glass roof arcade",
            "covered gallery", "verrière", "passage vitré",
            "shop windows arcade", "vitrines passage"
        ],
        forbidden_signals=SHOPPING_FORBIDDEN_SIGNALS,
        golden_priority=True,
        score_threshold=85
    ),
    
    "shopping_street": ShoppingSubType(
        name="shopping_street", 
        required_signals=[
            "storefronts", "shop fronts", "facades boutiques",
            "retail street", "commercial street", "rue commerçante",
            "street shops", "street retail", "boutiques rue",
            "shop signage street", "enseignes rue"
        ],
        forbidden_signals=SHOPPING_FORBIDDEN_SIGNALS + [
            "architecture only", "building facade only", "façade seule"
        ],
        golden_priority=False,
        score_threshold=80
    )
}


def detect_shopping_subtype(title: str) -> str:
    """
    🏷️ Mapping automatique du sous-type shopping par titre
    
    - "centre commercial", "mall" → shopping_mall
    - "passage", "galerie marchande" → covered_passage
    - "rue", "avenue", "zone commerçante" → shopping_street
    """
    title_lower = title.lower()
    
    # Shopping Mall
    mall_patterns = [
        "centre commercial", "shopping center", "shopping mall", "mall",
        "les halles", "val d'europe", "galeries lafayette", "le printemps",
        "carrefour", "leclerc", "auchan"
    ]
    if any(p in title_lower for p in mall_patterns):
        return "shopping_mall"
    
    # Covered Passage
    passage_patterns = [
        "passage", "galerie marchande", "arcade", "passage couvert",
        "passage du havre", "passage des panoramas", "passage jouffroy"
    ]
    if any(p in title_lower for p in passage_patterns):
        return "covered_passage"
    
    # Shopping Street
    street_patterns = [
        "rue", "avenue", "boulevard", "zone commerçante", "quartier",
        "street", "district", "neighborhood"
    ]
    if any(p in title_lower for p in street_patterns):
        return "shopping_street"
    
    # Default: shopping_mall (le plus strict)
    return "shopping_mall"


# ============================================================================
# 4. ROUTING CATÉGORIE (Parc → nature, marché → food)
# ============================================================================

PARK_SIGNALS = [
    "parc", "park", "jardin", "garden", "square", "esplanade",
    "buttes-chaumont", "buttes chaumont", "bois de", "forêt de"
]

FOOD_MARKET_SIGNALS = [
    "marché", "market", "produits locaux", "local products",
    "street food", "food stall", "déguster", "tasting",
    "gastronomie", "gastronomy", "food", "alimentaire",
    "étals", "stalls", "fruits", "légumes", "fromage"
]


def route_category_v2(title: str, description: str, original_category: str) -> str:
    """
    🔀 Routing catégorie v2 avec règles strictes
    
    - Si titre contient "Parc" → nature/park_walk (JAMAIS shopping)
    - Si titre contient "marché/food" → food_market
    """
    content = f"{title} {description}".lower()
    title_lower = title.lower()
    
    # RÈGLE 1: Parc → nature (JAMAIS shopping)
    if any(p in title_lower for p in PARK_SIGNALS):
        if original_category.lower() in ["shopping", "shopping_mall", "covered_passage", "shopping_street"]:
            logger.info(f"  🔀 ROUTING: '{title}' contient 'parc' → 'nature' (pas shopping)")
            return "nature"
        return "nature"
    
    # RÈGLE 2: Marché/Food → food_market
    food_score = sum(1 for signal in FOOD_MARKET_SIGNALS if signal in content)
    if food_score >= 1 and original_category.lower() in ["shopping", "shopping_mall"]:
        logger.info(f"  🔀 ROUTING: '{title}' → 'food_market' (food_score={food_score})")
        return "food_market"
    
    return original_category


# ============================================================================
# 5. VALIDATION STRICTE SHOPPING (signaux requis + forbidden)
# ============================================================================

def validate_shopping_image_strict(
    image_description: str,
    title: str,
    subtype: str = None
) -> Tuple[bool, str]:
    """
    🔒 VALIDATION STRICTE SHOPPING - PREUVE COMMERCIALE OBLIGATOIRE
    
    Pipeline de validation :
    1. CONTRADICTION GUARD (forbidden signals) → REJET
    2. ARCHITECTURE/URBAIN SANS COMMERCE → REJET
    3. PREUVE COMMERCIALE EXPLICITE OBLIGATOIRE → REJET si absente
    
    Une image sans preuve d'activité commerciale (enseigne, vitrine, étal, 
    intérieur magasin) est REJETÉE même si le contexte est urbain/architectural.
    
    Returns:
        (is_valid: bool, reason: str)
    """
    desc_lower = image_description.lower()
    
    # Détecter le sous-type si non spécifié
    if not subtype:
        subtype = detect_shopping_subtype(title)
    
    subtype_rule = SHOPPING_SUBTYPES.get(subtype, SHOPPING_SUBTYPES["shopping_mall"])
    
    # ============================================================
    # ÉTAPE 1: CONTRADICTION GUARD (any 1 forbidden = REJECT)
    # ============================================================
    for forbidden in subtype_rule.forbidden_signals:
        if forbidden.lower() in desc_lower:
            reason = f"❌ CONTRADICTION: '{forbidden}' interdit pour {subtype}"
            logger.info(f"  {reason}")
            return False, reason
    
    # Vérification supplémentaire pour monuments célèbres
    for forbidden in SHOPPING_FORBIDDEN_SIGNALS[:30]:
        if forbidden.lower() in desc_lower:
            reason = f"❌ MONUMENT INTERDIT: '{forbidden}' dans image shopping"
            logger.info(f"  {reason}")
            return False, reason
    
    # ============================================================
    # ÉTAPE 2: REJETER IMAGES ARCHITECTURE/URBAIN SANS COMMERCE
    # ============================================================
    has_architecture_only = False
    found_architecture_signal = None
    
    for arch_signal in ARCHITECTURE_ONLY_SIGNALS:
        if arch_signal.lower() in desc_lower:
            has_architecture_only = True
            found_architecture_signal = arch_signal
            break
    
    # ============================================================
    # ÉTAPE 3: PREUVE COMMERCIALE EXPLICITE OBLIGATOIRE
    # ============================================================
    has_commercial_proof = False
    found_commercial_signal = None
    
    # D'abord vérifier les preuves commerciales fortes
    for proof in COMMERCIAL_PROOF_SIGNALS:
        if proof.lower() in desc_lower:
            has_commercial_proof = True
            found_commercial_signal = proof
            break
    
    # Si pas de preuve forte, vérifier les signaux généraux
    if not has_commercial_proof:
        for signal in SHOPPING_REQUIRED_SIGNALS:
            if signal.lower() in desc_lower:
                has_commercial_proof = True
                found_commercial_signal = signal
                break
    
    # Si pas de preuve forte, vérifier les signaux du sous-type
    if not has_commercial_proof:
        for signal in subtype_rule.required_signals:
            if signal.lower() in desc_lower:
                has_commercial_proof = True
                found_commercial_signal = signal
                break
    
    # ============================================================
    # DÉCISION FINALE
    # ============================================================
    
    # REJET si architecture/urbain SANS preuve commerciale
    if has_architecture_only and not has_commercial_proof:
        reason = f"❌ ARCHITECTURE SANS COMMERCE: '{found_architecture_signal}' sans preuve de vente"
        logger.info(f"  {reason}")
        return False, reason
    
    # REJET si aucune preuve commerciale
    if not has_commercial_proof:
        reason = f"❌ AUCUNE PREUVE COMMERCIALE: pas d'enseigne/vitrine/étal/intérieur visible"
        logger.info(f"  {reason}")
        return False, reason
    
    # ✅ Image valide avec preuve commerciale
    logger.info(f"  ✅ VALID: Preuve commerciale trouvée: '{found_commercial_signal}'")
    return True, f"Valid: {found_commercial_signal}"


def has_commercial_proof(description: str) -> Tuple[bool, str]:
    """
    🔒 Vérifie si une description contient une preuve commerciale explicite
    
    Returns:
        (has_proof: bool, proof_found: str or None)
    """
    desc_lower = description.lower()
    
    # Vérifier preuves fortes
    for proof in COMMERCIAL_PROOF_SIGNALS:
        if proof.lower() in desc_lower:
            return True, proof
    
    # Vérifier signaux généraux
    for signal in SHOPPING_REQUIRED_SIGNALS:
        if signal.lower() in desc_lower:
            return True, signal
    
    return False, None


# Variable pour l'export
has_required_signal = False
found_signal = None
    
    # Si pas trouvé dans sous-type, vérifier signaux généraux
    if not has_required_signal:
        for signal in SHOPPING_REQUIRED_SIGNALS:
            if signal.lower() in desc_lower:
                has_required_signal = True
                found_signal = signal
                break
    
    if not has_required_signal:
        reason = f"❌ AUCUNE PREUVE SHOPPING: pas de vitrine/enseigne/mall visible"
        logger.info(f"  {reason}")
        return False, reason
    
    # ✅ Image valide
    logger.info(f"  ✅ VALID: Signal shopping trouvé: '{found_signal}'")
    return True, f"Valid: {found_signal}"


# ============================================================================
# 6. HARD CONTEXT FILTER ÉTENDU (toutes catégories)
# ============================================================================

def hard_context_filter_v2(
    image_description: str,
    category: str,
    title: str
) -> Tuple[bool, str]:
    """
    🚫 HARD CONTEXT FILTER V2
    
    Filtre bloquant pour toutes les catégories sensibles
    """
    desc_lower = image_description.lower()
    category_lower = category.lower()
    
    # ============================================================
    # SHOPPING (toutes variantes)
    # ============================================================
    if category_lower in ["shopping", "shopping_mall", "covered_passage", "shopping_street"]:
        return validate_shopping_image_strict(desc_lower, title, category_lower)
    
    # ============================================================
    # NATURE / PARK
    # ============================================================
    if category_lower in ["nature", "park", "park_walk", "jardin"]:
        # Interdire stades
        stade_signals = ["stadium", "stade", "arena", "football field", "soccer", "psg", "ici c'est paris"]
        for signal in stade_signals:
            if signal in desc_lower:
                return False, f"❌ STADE INTERDIT pour nature: '{signal}'"
    
    # ============================================================
    # FOOD MARKET
    # ============================================================
    if category_lower in ["food_market", "gastronomie", "marché"]:
        forbidden_food = ["stadium", "stade", "mountain aerial", "drone mountain", "wildlife close"]
        for signal in forbidden_food:
            if signal in desc_lower:
                return False, f"❌ '{signal}' interdit pour food_market"
    
    return True, "OK"


# ============================================================================
# 7. GOLDEN SET PRIORITAIRE POUR SHOPPING
# ============================================================================

def should_use_golden_set_shopping(
    score: int,
    subtype: str,
    has_visual_proof: bool
) -> bool:
    """
    🏆 Détermine si Golden Set doit être utilisé pour shopping
    
    - Si score < 85 → Golden Set
    - Si pas de preuve visuelle certaine → Golden Set
    - Si sous-type mall/passage → Golden Set prioritaire
    """
    subtype_rule = SHOPPING_SUBTYPES.get(subtype, SHOPPING_SUBTYPES["shopping_mall"])
    
    # Golden Set prioritaire pour mall et passage
    if subtype_rule.golden_priority:
        if score < subtype_rule.score_threshold:
            logger.info(f"  🏆 GOLDEN SET: score {score} < {subtype_rule.score_threshold}")
            return True
        if not has_visual_proof:
            logger.info(f"  🏆 GOLDEN SET: pas de preuve visuelle certaine")
            return True
    
    return False


# ============================================================================
# 8. PIPELINE PRINCIPAL V2
# ============================================================================

def strict_validate_image_v2(
    image: Dict,
    category: str,
    title: str,
    description: str = ""
) -> Tuple[bool, int, str]:
    """
    🔒 PIPELINE DE VALIDATION STRICT V2
    
    1. Routing catégorie (Parc → nature)
    2. Détection sous-type shopping
    3. Hard context filter
    4. Signaux requis obligatoires
    5. Golden Set prioritaire si nécessaire
    
    Returns:
        (is_valid: bool, score: int, reason: str)
    """
    img_description = (image.get('description', '') or '').lower()
    
    if not img_description:
        return False, 0, "No description available"
    
    # ============================================================
    # ÉTAPE 1: ROUTING CATÉGORIE
    # ============================================================
    routed_category = route_category_v2(title, description, category)
    
    if routed_category != category:
        logger.info(f"  🔀 Catégorie routée: {category} → {routed_category}")
    
    # ============================================================
    # ÉTAPE 2: HARD CONTEXT FILTER
    # ============================================================
    passes_hard, hard_reason = hard_context_filter_v2(img_description, routed_category, title)
    
    if not passes_hard:
        return False, 0, hard_reason
    
    # ============================================================
    # ÉTAPE 3: SCORING (uniquement si validé)
    # ============================================================
    score = 70  # Base
    
    # Bonus résolution
    width = image.get('width', 0)
    if width >= 1920:
        score += 10
    elif width >= 1200:
        score += 5
    
    # Bonus description contient ville/pays
    # (pas de bonus esthétique)
    
    return True, min(score, 100), "Valid"


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'route_category_v2',
    'detect_shopping_subtype',
    'validate_shopping_image_strict',
    'hard_context_filter_v2',
    'should_use_golden_set_shopping',
    'strict_validate_image_v2',
    'SHOPPING_REQUIRED_SIGNALS',
    'SHOPPING_FORBIDDEN_SIGNALS',
    'SHOPPING_SUBTYPES'
]
