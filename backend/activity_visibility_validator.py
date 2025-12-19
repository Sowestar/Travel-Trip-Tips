"""
🔒 ACTIVITY VISIBILITY VALIDATOR - Règle Bloquante Universelle

RÈGLE FONDAMENTALE :
Une image est valide UNIQUEMENT si l'activité décrite est DIRECTEMENT OBSERVABLE dans l'image.

Toute image sans preuve visuelle explicite (étal, boutique, œuvre, produit, client, 
activité en cours) doit être REJETÉE, même si le lieu est connu ou esthétique.

Pipeline :
1. Extraire l'activité principale du titre
2. Définir les preuves visuelles requises pour cette activité
3. Vérifier si AU MOINS UNE preuve est présente dans la description de l'image
4. REJETER si aucune preuve visuelle de l'activité
"""

import logging
import re
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# ============================================================================
# MAPPING ACTIVITÉ → PREUVES VISUELLES REQUISES
# ============================================================================

@dataclass
class ActivityVisualRequirements:
    """Preuves visuelles requises pour une activité"""
    activity_keywords: List[str]  # Mots-clés pour détecter l'activité dans le titre
    required_visual_proofs: List[str]  # AU MOINS 1 doit être présent
    forbidden_visuals: List[str]  # Si présent → REJET
    description: str


# 🔒 DÉFINITION DES ACTIVITÉS ET LEURS PREUVES VISUELLES OBLIGATOIRES
ACTIVITY_VISUAL_REQUIREMENTS: Dict[str, ActivityVisualRequirements] = {
    
    # ============================================================
    # SHOPPING / MARCHÉS
    # ============================================================
    "market": ActivityVisualRequirements(
        activity_keywords=["marché", "market", "étals", "stalls", "étal", "stand"],
        required_visual_proofs=[
            # Étals/stands
            "stall", "étal", "stand", "vendor", "vendeur",
            "booth", "kiosk", "counter", "comptoir",
            # Produits visibles
            "produce", "fruits", "vegetables", "légumes", "food items",
            "merchandise", "products", "produits", "goods",
            # Clients/activité
            "customers", "shoppers", "buying", "selling", "acheter",
            "crowd", "people shopping", "market scene"
        ],
        forbidden_visuals=[
            "snow", "neige", "winter landscape", "paysage hivernal",
            "mountain", "montagne", "beach", "plage", "aerial view",
            "empty street", "rue vide", "building only", "architecture only"
        ],
        description="Marché doit montrer étals, produits ou vendeurs"
    ),
    
    "shopping": ActivityVisualRequirements(
        activity_keywords=["shopping", "boutique", "boutiques", "magasin", "store", "souvenirs", "artisanat"],
        required_visual_proofs=[
            # 🔒 PREUVES TRANSACTIONNELLES OBLIGATOIRES
            # Vitrines avec produits visibles
            "shop window", "vitrine", "storefront", "store front",
            "window display", "display window",
            # Enseignes commerciales
            "shop sign", "store sign", "enseigne", "signage", "brand sign",
            # Intérieur magasin avec produits
            "store interior", "shop interior", "inside shop", "inside store",
            "shelves", "rayons", "products", "merchandise", "goods",
            # Produits visibles
            "products display", "merchandise display", "items for sale",
            # Activité transactionnelle
            "customer", "shopper", "shopping bag", "buying", "selling",
            "vendor", "seller", "vendeur", "client"
        ],
        forbidden_visuals=[
            # 🚫 VUES CONTEXTUELLES INTERDITES
            "landscape", "paysage", "aerial view", "vue aérienne", "aerial",
            "drone", "bird's eye", "from above", "panorama", "panoramic",
            "cityscape", "city view", "urban landscape",
            # Jardins/parcs
            "garden", "jardin", "park", "parc", "botanical", "bahai",
            "terraced garden", "jardins en terrasse",
            # Places/espaces publics sans commerce
            "plaza", "square", "place", "esplanade", "fountain", "fontaine",
            # Architecture seule
            "building facade", "architecture only", "monument", "statue",
            "historic building", "old building",
            # Nature
            "beach", "plage", "mountain", "montagne", "snow", "neige",
            "forest", "lake", "river"
        ],
        description="Shopping DOIT montrer produits, vitrines ou activité transactionnelle"
    ),
    
    "mall": ActivityVisualRequirements(
        activity_keywords=["centre commercial", "mall", "shopping center", "galerie marchande"],
        required_visual_proofs=[
            "mall interior", "shopping mall", "mall corridor",
            "stores", "boutiques", "shops", "retail",
            "escalator", "escalier roulant", "atrium",
            "food court", "shoppers", "shopping bags"
        ],
        forbidden_visuals=[
            "castle", "château", "palace", "monument",
            "exterior only", "building facade", "parking",
            "landscape", "park", "garden"
        ],
        description="Centre commercial doit montrer intérieur avec magasins"
    ),
    
    # ============================================================
    # PRODUITS LOCAUX / ARTISANS / COMMERCE
    # ============================================================
    "local_products": ActivityVisualRequirements(
        activity_keywords=["produits locaux", "local products", "spécialités", "specialties", "artisanat local"],
        required_visual_proofs=[
            # 🔒 PREUVES TRANSACTIONNELLES OBLIGATOIRES
            # Produits visibles
            "products", "produits", "goods", "merchandise", "items",
            "local goods", "artisanal products", "handmade",
            # Étals/stands
            "stall", "stand", "étal", "booth", "kiosk",
            "market stand", "vendor stall",
            # Vitrines avec produits
            "shop window", "vitrine", "display", "showcase",
            # Vendeurs/acheteurs
            "vendor", "vendeur", "seller", "merchant",
            "customer", "buyer", "client", "shopper",
            # Activité transactionnelle
            "selling", "buying", "transaction", "commerce"
        ],
        forbidden_visuals=[
            # 🚫 VUES CONTEXTUELLES INTERDITES
            "aerial", "vue aérienne", "drone", "bird's eye", "from above",
            "panorama", "panoramic", "cityscape", "city view",
            "landscape", "paysage", "scenic view",
            # Jardins/parcs (Bahai gardens!)
            "garden", "jardin", "park", "parc", "botanical", "bahai",
            "terraced garden", "jardins en terrasse", "green space",
            # Places/espaces publics sans commerce
            "plaza", "square", "place", "esplanade", "public space",
            "fountain", "fontaine", "monument", "statue",
            # Architecture seule
            "building facade", "architecture", "historic building",
            "exterior view", "street view only"
        ],
        description="Produits locaux DOIT montrer produits, étals ou activité transactionnelle"
    ),
    
    "artisans": ActivityVisualRequirements(
        activity_keywords=["artisans", "artisan", "artisanat", "crafts", "handmade", "fait main", "saveurs"],
        required_visual_proofs=[
            # 🔒 PREUVES TRANSACTIONNELLES OBLIGATOIRES
            # Artisan au travail
            "artisan", "craftsman", "craftsperson", "maker",
            "working", "creating", "handmade", "fait main",
            # Produits artisanaux
            "crafts", "artisanat", "handcraft", "handwork",
            "pottery", "céramique", "jewelry", "bijoux",
            "textile", "leather", "cuir", "wood", "bois",
            # Atelier/boutique
            "workshop", "atelier", "craft shop", "boutique artisanale",
            "studio", "workbench",
            # Étals/stands
            "stall", "stand", "étal", "booth",
            # Vendeurs/clients
            "vendor", "seller", "customer", "buyer"
        ],
        forbidden_visuals=[
            # 🚫 VUES CONTEXTUELLES INTERDITES
            "aerial", "drone", "panorama", "cityscape",
            "landscape", "paysage", "garden", "jardin", "park", "parc",
            "plaza", "square", "fountain", "monument",
            "mosaic", "mosaïque",  # Art décoratif n'est pas artisanat en vente
            "floor pattern", "pavement", "tile floor"
        ],
        description="Artisans DOIT montrer artisan au travail, produits ou atelier"
    ),
    
    "commerce": ActivityVisualRequirements(
        activity_keywords=["commerce", "commercial", "trade", "négoce"],
        required_visual_proofs=[
            # 🔒 PREUVES TRANSACTIONNELLES OBLIGATOIRES
            "shop", "store", "boutique", "magasin",
            "products", "merchandise", "goods",
            "stall", "stand", "étal",
            "vendor", "seller", "customer", "buyer",
            "storefront", "vitrine", "shop window",
            "shelves", "display", "transaction"
        ],
        forbidden_visuals=[
            "aerial", "drone", "panorama", "cityscape",
            "landscape", "garden", "park", "plaza", "square",
            "monument", "fountain", "architecture only"
        ],
        description="Commerce DOIT montrer activité transactionnelle visible"
    ),
    
    # ============================================================
    # ART / CULTURE
    # ============================================================
    "gallery": ActivityVisualRequirements(
        activity_keywords=["galerie", "gallery", "galeries d'art", "art gallery", "exposition"],
        required_visual_proofs=[
            # Œuvres d'art
            "artwork", "œuvre", "painting", "tableau", "peinture",
            "sculpture", "exhibition", "exposition", "art piece",
            # Intérieur galerie
            "gallery interior", "museum interior", "exhibition room",
            "art display", "gallery wall", "mur galerie",
            # Visiteurs
            "visitors viewing", "looking at art", "art appreciation"
        ],
        forbidden_visuals=[
            "louvre", "pyramide", "pyramid",  # Monument externe, pas galerie locale
            "exterior", "extérieur", "building facade",
            "landscape", "street", "rue"
        ],
        description="Galerie d'art doit montrer œuvres ou intérieur avec expositions"
    ),
    
    "museum": ActivityVisualRequirements(
        activity_keywords=["musée", "museum", "muséum"],
        required_visual_proofs=[
            "museum interior", "exhibition", "exposition",
            "artifacts", "artefacts", "display case", "vitrine",
            "artwork", "sculpture", "painting",
            "visitors", "museum hall", "gallery room"
        ],
        forbidden_visuals=[
            "exterior only", "building only", "facade only",
            "parking", "street view"
        ],
        description="Musée doit montrer intérieur avec expositions"
    ),
    
    # ============================================================
    # FOOD / RESTAURANTS
    # ============================================================
    "restaurant": ActivityVisualRequirements(
        activity_keywords=["restaurant", "café", "cafe", "bistro", "brasserie", "pause gourmande"],
        required_visual_proofs=[
            # Intérieur
            "restaurant interior", "café interior", "dining room",
            "tables", "chairs", "seating", "terrace", "terrasse",
            # Nourriture
            "food", "dish", "plat", "meal", "repas", "menu",
            "coffee", "café", "drinks", "boissons",
            # Service
            "waiter", "serveur", "customers dining", "eating"
        ],
        forbidden_visuals=[
            "empty building", "exterior only", "street view only",
            "monument", "landscape"
        ],
        description="Restaurant/café doit montrer intérieur, nourriture ou service"
    ),
    
    # ============================================================
    # PORT / MARITIME
    # ============================================================
    "port": ActivityVisualRequirements(
        activity_keywords=["port", "harbor", "harbour", "marina", "quai", "dock"],
        required_visual_proofs=[
            # Bateaux
            "boat", "bateau", "ship", "navire", "yacht", "fishing boat",
            "sailing", "voilier", "vessel", "boats",
            # Infrastructure portuaire
            "dock", "quai", "pier", "jetée", "marina",
            "harbor", "port", "waterfront", "harbour",
            # Activité portuaire
            "fishermen", "pêcheurs", "loading", "unloading",
            "fisherman", "sailor", "marin",
            # Boutiques de port/souvenirs (si mentionné dans titre)
            "souvenir", "souvenirs", "shop near", "boutique port"
        ],
        forbidden_visuals=[
            "aerial view only", "vue aérienne seule",
            "landscape only", "paysage seul",
            "sunset only", "coucher de soleil seul",
            "panorama", "aerial", "drone"
        ],
        description="Port doit montrer bateaux ou activité portuaire"
    ),
    
    # ============================================================
    # VIEILLE VILLE / QUARTIER HISTORIQUE
    # ============================================================
    "old_town": ActivityVisualRequirements(
        activity_keywords=["vieille ville", "old town", "old city", "quartier historique", "historic"],
        required_visual_proofs=[
            # Architecture historique
            "old buildings", "historic architecture", "ancient walls",
            "cobblestone", "pavés", "narrow streets", "ruelles",
            "historic facades", "façades anciennes",
            # Vie locale
            "local shops", "boutiques locales", "cafés", "terrasses",
            "people walking", "street life", "vie de rue",
            # Éléments distinctifs
            "archway", "arcade", "old door", "vieille porte"
        ],
        forbidden_visuals=[
            "modern building", "bâtiment moderne",
            "inappropriate content", "adult content"
        ],
        description="Vieille ville doit montrer architecture historique ou vie locale"
    ),
}

# ============================================================================
# SIGNAUX GÉNÉRIQUES INTERDITS (POUR TOUTES LES ACTIVITÉS)
# ============================================================================

UNIVERSAL_FORBIDDEN_VISUALS = [
    # Images inappropriées
    "inappropriate", "adult", "nsfw", "explicit",
    # Contenu non pertinent
    "random", "unrelated", "stock photo generic",
    # Vues trop génériques
    "blank", "empty", "white background",
]

# ============================================================================
# FONCTION PRINCIPALE DE VALIDATION
# ============================================================================

def detect_activity_from_title(title: str) -> Optional[str]:
    """
    🔍 Détecte l'activité principale à partir du titre
    
    ORDRE DE PRIORITÉ IMPORTANT :
    1. Activités TRANSACTIONNELLES en premier (produits locaux, artisans)
    2. Activités spécifiques (port, vieille ville, galerie)
    3. Activités génériques (shopping)
    
    Returns:
        activity_type: str ou None
    """
    title_lower = title.lower()
    
    # PRIORITÉ 1: Activités SPÉCIFIQUES (à détecter en premier)
    # Ces mots-clés ont priorité sur les autres
    specific_checks = [
        ("mall", ["centre commercial", "shopping center", "galerie marchande"]),  # Mall avant commerce
        ("port", ["port ", " port", "harbor", "marina", "quai", "dock"]),
        ("old_town", ["vieille ville", "old town", "old city", "quartier historique", "historic district"]),
        ("gallery", ["galerie d'art", "galeries d'art", "art gallery", "exhibition", "exposition d'art"]),
        ("museum", ["musée", "museum", "muséum"]),
        ("market", ["marché", "market", "étals", "stalls", "étal"]),
        ("restaurant", ["restaurant", "café", "cafe", "bistro", "pause gourmande", "brasserie"]),
    ]
    
    for activity_type, keywords in specific_checks:
        if any(kw in title_lower for kw in keywords):
            return activity_type
    
    # PRIORITÉ 2: Activités TRANSACTIONNELLES (produits, artisans, commerce)
    # Ces catégories exigent des PREUVES DE VENTE VISIBLES
    transactional_checks = [
        ("local_products", ["produits locaux", "local products", "spécialités locales", "spécialités israéliennes"]),
        ("artisans", [" artisans ", " artisan ", " saveurs ", "fait main", "handmade", "crafts"]),  # Espaces pour éviter "artisanales"
        ("commerce", [" et commerce", "culture et commerce"]),  # Patterns spécifiques
    ]
    
    for activity_type, keywords in transactional_checks:
        if any(kw in title_lower for kw in keywords):
            return activity_type
    
    # PRIORITÉ 3: Shopping générique (seulement si rien de spécifique détecté)
    shopping_keywords = ["shopping", "boutique", "souvenirs", "artisanat", "artisanales", "magasin", "mall"]
    if any(kw in title_lower for kw in shopping_keywords):
        return "shopping"
    
    return None


def validate_activity_visibility(
    image_description: str,
    activity_title: str
) -> Tuple[bool, str]:
    """
    🔒 VALIDATION UNIVERSELLE : L'activité est-elle OBSERVABLE dans l'image?
    
    Une image est valide UNIQUEMENT si l'activité décrite est DIRECTEMENT OBSERVABLE.
    
    Args:
        image_description: Description de l'image (Unsplash/Pexels)
        activity_title: Titre de l'activité
    
    Returns:
        (is_valid: bool, reason: str)
    """
    desc_lower = image_description.lower()
    
    # ============================================================
    # ÉTAPE 0: REJETER SI DESCRIPTION VIDE
    # ============================================================
    if not desc_lower or len(desc_lower) < 5:
        return False, "❌ REJET: Description image vide ou trop courte"
    
    # ============================================================
    # ÉTAPE 1: VÉRIFIER SIGNAUX INTERDITS UNIVERSELS
    # ============================================================
    for forbidden in UNIVERSAL_FORBIDDEN_VISUALS:
        if forbidden in desc_lower:
            return False, f"❌ REJET: Signal interdit universel '{forbidden}'"
    
    # ============================================================
    # ÉTAPE 2: DÉTECTER L'ACTIVITÉ PRINCIPALE
    # ============================================================
    activity_type = detect_activity_from_title(activity_title)
    
    if not activity_type:
        # Activité non reconnue → validation basique
        logger.debug(f"  ℹ️ Activité non reconnue: '{activity_title}', validation basique")
        return True, "OK (activité non catégorisée)"
    
    # ============================================================
    # ÉTAPE 3: RÉCUPÉRER LES PREUVES REQUISES
    # ============================================================
    requirements = ACTIVITY_VISUAL_REQUIREMENTS.get(activity_type)
    
    if not requirements:
        return True, "OK (pas de règles spécifiques)"
    
    logger.info(f"  🔍 Validation activité '{activity_type}' pour: {activity_title}")
    
    # ============================================================
    # ÉTAPE 4: VÉRIFIER SIGNAUX INTERDITS POUR CETTE ACTIVITÉ
    # ============================================================
    for forbidden in requirements.forbidden_visuals:
        if forbidden.lower() in desc_lower:
            reason = f"❌ REJET: '{forbidden}' interdit pour {activity_type} ({requirements.description})"
            logger.info(f"  {reason}")
            return False, reason
    
    # ============================================================
    # ÉTAPE 5: VÉRIFIER QU'AU MOINS 1 PREUVE VISUELLE EST PRÉSENTE
    # ============================================================
    found_proof = None
    
    for proof in requirements.required_visual_proofs:
        if proof.lower() in desc_lower:
            found_proof = proof
            break
    
    if not found_proof:
        reason = f"❌ REJET: Aucune preuve visuelle de '{activity_type}' ({requirements.description})"
        logger.info(f"  {reason}")
        return False, reason
    
    # ============================================================
    # ✅ IMAGE VALIDE
    # ============================================================
    logger.info(f"  ✅ VALID: Preuve '{found_proof}' trouvée pour {activity_type}")
    return True, f"Valid: {found_proof}"


def validate_image_for_activity(
    image: Dict,
    activity_title: str,
    city: str = ""
) -> Tuple[bool, int, str]:
    """
    🔒 VALIDATION COMPLÈTE D'UNE IMAGE POUR UNE ACTIVITÉ
    
    Pipeline complet :
    1. Validation de la visibilité de l'activité
    2. Validation géographique (optionnelle)
    3. Score final
    
    Returns:
        (is_valid: bool, score: int, reason: str)
    """
    description = (image.get('description', '') or image.get('alt_description', '') or '').lower()
    
    # Validation de la visibilité de l'activité
    is_valid, reason = validate_activity_visibility(description, activity_title)
    
    if not is_valid:
        return False, 0, reason
    
    # Score de base
    score = 70
    
    # Bonus si ville mentionnée
    if city and city.lower() in description:
        score += 15
    
    # Bonus résolution
    width = image.get('width', 0)
    if width >= 1920:
        score += 10
    elif width >= 1200:
        score += 5
    
    return True, min(score, 100), reason


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'detect_activity_from_title',
    'validate_activity_visibility',
    'validate_image_for_activity',
    'ACTIVITY_VISUAL_REQUIREMENTS',
    'UNIVERSAL_FORBIDDEN_VISUALS'
]
