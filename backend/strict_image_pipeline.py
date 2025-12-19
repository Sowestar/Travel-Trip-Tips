"""
🔒 STRICT IMAGE PIPELINE - Hiérarchie de validation corrigée

RÈGLE FONDAMENTALE : VALIDATION AVANT SCORING, GOLDEN SET APRÈS VALIDATION COMPLÈTE

Pipeline strict :
1. ROUTING CATÉGORIE (marché/food vs shopping)
2. HARD CONTEXT FILTER (blocage immédiat)
3. VALIDATION UNIVERSELLE (keywords, activité visible)
4. SCORING (uniquement si validé)
5. GOLDEN SET (uniquement en dernier recours, APRÈS validation échouée)

Auteur: Correctifs pour bugs image v3
"""

import asyncio
import aiohttp
import logging
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

# Configure logger
logger = logging.getLogger(__name__)

# ============================================================================
# BUG 1 FIX: ROUTING CATÉGORIE (marché/food vs shopping)
# ============================================================================

FOOD_MARKET_SIGNALS = [
    # Français
    "marché", "produits locaux", "street food", "déguster", "gastronomie",
    "food", "stands", "étals", "fruits", "légumes", "fromage", "poisson",
    "boulangerie", "pâtisserie", "traiteur", "épicerie", "primeur",
    # Anglais
    "market", "local products", "food stall", "tasting", "fresh produce",
    "farmers market", "food market", "fishmonger", "butcher", "bakery"
]

SHOPPING_SIGNALS = [
    # Signaux forts pour shopping (pas food)
    "centre commercial", "shopping center", "shopping mall", "mall",
    "galerie marchande", "boutiques", "magasins", "retail", "fashion",
    "mode", "vêtements", "clothes", "shoes", "chaussures", "electronics",
    "grandes surfaces", "hypermarché", "supermarché"
]


def route_category_from_content(title: str, description: str, original_category: str) -> str:
    """
    🔀 BUG 1 FIX: Routing intelligent de catégorie basé sur le contenu
    
    Si titre/desc contient marché, produits locaux, street food, déguster, 
    gastronomie, food, stands → catégorie food_market (pas shopping)
    
    Args:
        title: Titre de l'activité
        description: Description de l'activité
        original_category: Catégorie originale assignée
    
    Returns:
        Catégorie corrigée
    """
    content = f"{title} {description}".lower()
    
    # Compter les signaux food vs shopping
    food_score = sum(1 for signal in FOOD_MARKET_SIGNALS if signal.lower() in content)
    shopping_score = sum(1 for signal in SHOPPING_SIGNALS if signal.lower() in content)
    
    # Si plus de signaux food que shopping → router vers food_market
    if food_score > shopping_score and food_score >= 1:
        logger.info(f"  🔀 ROUTING: '{original_category}' → 'food_market' (food_score={food_score}, shopping_score={shopping_score})")
        return "food_market"
    
    return original_category


# ============================================================================
# BUG 2 FIX: HARD CONTEXT VALIDATION (filtre bloquant minimal)
# ============================================================================

@dataclass
class HardContextRule:
    """Règle de contexte dur pour une catégorie"""
    category: str
    forbidden_contexts: List[str]
    description: str


# Règles de contexte dur par catégorie
HARD_CONTEXT_RULES: Dict[str, HardContextRule] = {
    "shopping": HardContextRule(
        category="shopping",
        forbidden_contexts=[
            # Animaux
            "animal", "wildlife", "otter", "loutre", "bird", "oiseau", "fish", "poisson",
            "cat", "chat", "dog", "chien", "lion", "tiger", "elephant", "bear", "ours",
            "deer", "cerf", "fox", "renard", "rabbit", "lapin", "squirrel", "écureuil",
            # Sports/stades
            "stadium", "stade", "sports field", "terrain de sport", "football field",
            "soccer field", "tennis court", "basketball court", "rugby", "golf course",
            "athletic track", "piste athlétisme",
            # Nature extrême
            "mountain", "montagne", "peak", "sommet", "summit", "alpine", "alpin",
            "beach", "plage", "ocean", "océan", "sea", "mer", "coastal", "côtier",
            "snow", "neige", "glacier", "ice", "glace", "skiing", "ski",
            "desert", "désert", "dune", "sand dune", "sahara",
            "underwater", "sous-marin", "diving", "plongée", "coral", "corail",
            # Paysages naturels purs
            "forest", "forêt", "jungle", "rainforest", "wilderness", "nature sauvage",
            "lake", "lac", "river", "rivière", "waterfall", "cascade", "falls"
        ],
        description="Shopping ne doit pas montrer animaux, stades, nature extrême"
    ),
    
    "food_market": HardContextRule(
        category="food_market",
        forbidden_contexts=[
            # Animaux gros plan (variations multiples)
            "animal close-up", "animal portrait", "wildlife close", "gros plan animal",
            "pet portrait", "portrait animal", "close-up portrait of a cat",
            "close-up portrait of a dog", "portrait of a cat", "portrait of a dog",
            "cat looking", "dog looking", "animal looking",
            # Sports
            "sports field", "terrain de sport", "stadium", "stade", "athletic",
            "football", "soccer", "tennis", "basketball", "rugby", "goal posts",
            # Vues aériennes nature (variations multiples)
            "mountain aerial", "aerial mountain", "vue aérienne montagne",
            "drone mountain", "drone landscape", "aerial wilderness",
            "aerial drone shot of mountain", "drone shot of mountain",
            "aerial shot of mountain"
        ],
        description="Food market ne doit pas montrer animaux gros plan, terrains de sport, montagnes aériennes"
    ),
    
    "shopping_mall": HardContextRule(
        category="shopping_mall",
        forbidden_contexts=[
            # Tout ce qui n'est pas un centre commercial
            "castle", "château", "palace", "palais", "cathedral", "cathédrale",
            "church", "église", "temple", "monument", "historic building",
            "park", "parc", "garden", "jardin", "nature", "forest", "forêt",
            "mountain", "montagne", "beach", "plage", "lake", "lac",
            "animal", "wildlife", "stadium", "stade", "sports"
        ],
        description="Shopping mall ne doit montrer que des centres commerciaux"
    )
}


def hard_context_filter(image_description: str, category: str) -> Tuple[bool, str]:
    """
    🚫 BUG 2 FIX: Filtre de contexte dur BLOQUANT
    
    Appliqué AVANT tout scoring. Si un contexte interdit est détecté → REJET IMMÉDIAT.
    
    Args:
        image_description: Description de l'image
        category: Catégorie de l'activité
    
    Returns:
        (passes_filter: bool, reason: str)
    """
    description_lower = image_description.lower()
    
    # Récupérer les règles pour cette catégorie
    rule = HARD_CONTEXT_RULES.get(category.lower())
    
    if not rule:
        # Pas de règles dures pour cette catégorie
        return True, "No hard context rules for this category"
    
    # Vérifier chaque contexte interdit
    for forbidden in rule.forbidden_contexts:
        if forbidden.lower() in description_lower:
            reason = f"❌ HARD REJECT: '{forbidden}' incompatible avec '{category}'"
            logger.info(f"  {reason}")
            return False, reason
    
    return True, "Passes hard context filter"


# ============================================================================
# BUG 3 FIX: REQUÊTES STRICTES POUR SHOPPING MALL
# ============================================================================

SHOPPING_MALL_STRICT_QUERIES = [
    # Requêtes positives (ce qu'on veut)
    "shopping mall interior",
    "shopping center",
    "storefront",
    "retail store",
    "mall corridor",
    "shopping arcade",
    "boutique interior",
    "commercial center"
]

SHOPPING_MALL_EXCLUSIONS = [
    # Exclusions explicites
    "castle", "chateau", "palace", "cathedral", "church",
    "park", "garden", "nature", "mountain", "beach"
]


def generate_strict_queries(
    title: str,
    city: str,
    country: str,
    category: str,
    tags: List[str]
) -> List[Tuple[str, int]]:
    """
    🎯 BUG 3 FIX: Génère des requêtes STRICTES avec exclusions
    
    Pour shopping_mall : requêtes doivent inclure shopping mall interior / 
    shopping center / storefront / retail + exclure castle/chateau/palace/cathedral
    
    Args:
        title: Titre de l'activité
        city: Ville
        country: Pays
        category: Catégorie
        tags: Tags
    
    Returns:
        [(query, priority), ...]
    """
    queries = []
    
    # Nettoyer le titre
    clean_title = re.sub(r'\s*[-–—]\s*.*$', '', title).strip()
    
    # Déterminer si c'est une catégorie shopping
    is_shopping = category.lower() in ["shopping", "shopping_mall", "centre commercial", "mall"]
    is_food_market = category.lower() in ["food_market", "marché", "gastronomie", "food"]
    
    if is_shopping:
        # 🎯 REQUÊTES STRICTES POUR SHOPPING
        for strict_query in SHOPPING_MALL_STRICT_QUERIES:
            queries.append((f"{strict_query} {city}", 100))
            queries.append((f"{city} {strict_query}", 98))
        
        # Ajouter le titre nettoyé + ville
        queries.append((f"{clean_title} {city} store", 95))
        queries.append((f"{clean_title} {city} shop", 93))
        
        # Fallback ville + shopping générique
        queries.append((f"{city} shopping", 85))
        queries.append((f"{city} {country} retail", 80))
        
    elif is_food_market:
        # 🎯 REQUÊTES STRICTES POUR FOOD MARKET
        food_queries = [
            "food market stalls",
            "fresh produce market",
            "local market vendors",
            "street food stalls",
            "farmers market produce"
        ]
        
        for food_query in food_queries:
            queries.append((f"{food_query} {city}", 100))
            queries.append((f"{city} {food_query}", 98))
        
        queries.append((f"{clean_title} {city}", 95))
        queries.append((f"{city} market food", 90))
        queries.append((f"{city} {country} local market", 85))
        
    else:
        # Catégories standard
        queries.append((f"{clean_title} {city} {country}", 95))
        queries.append((f"{clean_title} {city}", 93))
        
        for tag in tags[:2]:
            queries.append((f"{tag} {city}", 85))
        
        queries.append((f"{city} {country}", 70))
    
    # Dédupliquer
    seen = set()
    unique_queries = []
    for query, priority in queries:
        if query not in seen:
            seen.add(query)
            unique_queries.append((query, priority))
    
    return unique_queries[:12]


# ============================================================================
# PIPELINE STRICT PRINCIPAL
# ============================================================================

async def strict_validate_and_score_image(
    image: Dict,
    category: str,
    activity_title: str,
    city: str,
    country: str,
    query_priority: int
) -> Tuple[bool, int, str]:
    """
    🔒 VALIDATION STRICTE AVANT SCORING
    
    Ordre :
    1. HARD CONTEXT FILTER (blocage immédiat)
    2. VALIDATION UNIVERSELLE (keywords, activité visible)
    3. SCORING (uniquement si validé)
    
    Returns:
        (is_valid: bool, score: int, reason: str)
    """
    description = (image.get('description', '') or '').lower()
    
    if not description:
        return False, 0, "No description available"
    
    # ============================================================
    # ÉTAPE 1 : HARD CONTEXT FILTER (BLOCAGE IMMÉDIAT)
    # ============================================================
    passes_hard, hard_reason = hard_context_filter(description, category)
    
    if not passes_hard:
        return False, 0, hard_reason
    
    # ============================================================
    # ÉTAPE 2 : VALIDATION UNIVERSELLE (keywords, activité visible)
    # ============================================================
    from category_rules import (
        get_category_rule,
        check_forbidden_keywords,
        check_required_keywords,
        check_activity_visibility,
        check_macro_contradiction,
        check_material_only
    )
    
    rule = get_category_rule(category)
    
    if rule:
        # 2a. Contradiction macro
        has_contradiction, contradiction_reason = check_macro_contradiction(description, rule.macro)
        if has_contradiction:
            return False, 0, f"Macro contradiction: {contradiction_reason}"
        
        # 2b. Material-only
        if check_material_only(description):
            return False, 0, "Material-only image (no context)"
        
        # 2c. Keywords interdits
        if not check_forbidden_keywords(description, rule.forbidden_keywords):
            return False, 0, "Contains forbidden keyword"
        
        # 2d. Keywords requis
        if not check_required_keywords(description, rule.required_keywords):
            return False, 0, "Missing required keywords"
    
    # 2e. Activity visibility (STRICTEMENT BLOQUANT)
    activity_visible, activity_reason = check_activity_visibility(activity_title, description)
    if not activity_visible:
        return False, 0, activity_reason
    
    # ============================================================
    # ÉTAPE 3 : SCORING (uniquement si validé)
    # ============================================================
    score = query_priority  # Base
    
    # Bonus résolution
    width = image.get('width', 0)
    if width >= 1920:
        score += 8
    elif width >= 1200:
        score += 4
    
    # Bonus ratio 16:9
    height = image.get('height', 0)
    if height > 0:
        ratio = width / height
        if 1.5 <= ratio <= 1.9:
            score += 4
    
    # Bonus pertinence description (ville/pays dans description)
    if city.lower() in description:
        score += 8
    elif country.lower() in description:
        score += 4
    
    # PAS DE BONUS ESTHÉTIQUE (paysages, monuments, vues aériennes)
    # On ne veut QUE des images contextuellement pertinentes
    
    return True, min(score, 100), "Valid"


async def search_best_image_strict(
    title: str,
    city: str,
    country: str,
    tags: List[str],
    exclude_urls: List[str] = []
) -> Dict:
    """
    🔒 PIPELINE STRICT DE RECHERCHE D'IMAGE
    
    Hiérarchie corrigée :
    1. ROUTING CATÉGORIE
    2. GÉNÉRATION REQUÊTES STRICTES
    3. RECHERCHE + VALIDATION STRICTE (pas de scoring sans validation)
    4. SÉLECTION MEILLEURE IMAGE VALIDÉE
    5. GOLDEN SET (UNIQUEMENT si aucune image valide)
    """
    from config import UNSPLASH_API_KEY, PEXELS_API_KEY
    from golden_set_manager import get_best_golden_image, has_golden_set
    from category_rules import normalize_category
    
    print(f"\n🔒 STRICT PIPELINE pour: {title} ({city}, {country})")
    print(f"📌 Tags: {tags}")
    
    # ============================================================
    # ÉTAPE 0 : ROUTING CATÉGORIE
    # ============================================================
    original_category = tags[0] if tags else 'general'
    routed_category = route_category_from_content(title, "", original_category)
    normalized_cat = normalize_category(routed_category)
    
    print(f"📂 Catégorie: {original_category} → {routed_category} → {normalized_cat}")
    
    # ============================================================
    # ÉTAPE 1 : GÉNÉRATION REQUÊTES STRICTES
    # ============================================================
    queries = generate_strict_queries(title, city, country, routed_category, tags)
    print(f"📝 {len(queries)} requêtes strictes générées")
    
    # ============================================================
    # ÉTAPE 2 : RECHERCHE + VALIDATION STRICTE
    # ============================================================
    validated_images = []
    rejected_count = 0
    
    async with aiohttp.ClientSession() as session:
        for query, priority in queries[:5]:
            print(f"  🔎 '{query}' (priorité: {priority})")
            
            # Recherche Unsplash
            unsplash_results = await _search_unsplash_strict(session, query, UNSPLASH_API_KEY)
            # Recherche Pexels
            pexels_results = await _search_pexels_strict(session, query, PEXELS_API_KEY)
            
            all_results = unsplash_results + pexels_results
            
            for img in all_results:
                if img['url'] in exclude_urls:
                    continue
                
                # VALIDATION STRICTE AVANT SCORING
                is_valid, score, reason = await strict_validate_and_score_image(
                    img, routed_category, title, city, country, priority
                )
                
                if is_valid:
                    img['score'] = score
                    img['validation_reason'] = reason
                    validated_images.append(img)
                else:
                    rejected_count += 1
                    logger.debug(f"    ❌ Rejected: {reason}")
            
            # Si on a suffisamment d'images validées, arrêter
            if len(validated_images) >= 5:
                break
    
    print(f"  ✅ {len(validated_images)} images validées | ❌ {rejected_count} rejetées")
    
    # ============================================================
    # ÉTAPE 3 : SÉLECTION MEILLEURE IMAGE VALIDÉE
    # ============================================================
    if validated_images:
        # Trier par score
        validated_images.sort(key=lambda x: x['score'], reverse=True)
        best = validated_images[0]
        
        print(f"  ✅ Meilleure image: {best['url'][:60]}... (score: {best['score']})")
        
        return {
            'bestImage': best['url'],
            'alternatives': [img['url'] for img in validated_images[1:4]],
            'metadata': {
                'score': best['score'],
                'source': best.get('source', 'unknown'),
                'photographer': best.get('photographer', 'unknown'),
                'description': best.get('description'),
                'routed_category': routed_category,
                'validation_passed': True
            }
        }
    
    # ============================================================
    # ÉTAPE 4 : GOLDEN SET (UNIQUEMENT en dernier recours)
    # ============================================================
    print(f"⚠️ AUCUNE IMAGE VALIDE → Tentative Golden Set")
    
    golden_url = get_best_golden_image(normalized_cat)
    
    if golden_url and has_golden_set(normalized_cat):
        print(f"  🏆 Golden Set: {golden_url[:60]}...")
        return {
            'bestImage': golden_url,
            'alternatives': [],
            'metadata': {
                'source': 'golden_set',
                'category': normalized_cat,
                'fallback_reason': 'No valid candidate after strict validation',
                'validation_passed': False
            }
        }
    
    # ============================================================
    # ÉTAPE 5 : ÉCHEC TOTAL
    # ============================================================
    print(f"  ❌ Aucune image trouvée")
    return {
        'bestImage': None,
        'alternatives': [],
        'metadata': {
            'error': 'No valid image found',
            'routed_category': routed_category
        }
    }


# ============================================================================
# FONCTIONS DE RECHERCHE STRICTES
# ============================================================================

async def _search_unsplash_strict(
    session: aiohttp.ClientSession,
    query: str,
    api_key: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche Unsplash avec parsing strict"""
    if not api_key:
        return []
    
    url = "https://api.unsplash.com/search/photos"
    params = {
        'query': query,
        'per_page': per_page,
        'orientation': 'landscape'
    }
    headers = {'Authorization': f'Client-ID {api_key}'}
    
    try:
        async with session.get(url, params=params, headers=headers, timeout=10) as resp:
            if resp.status == 200:
                data = await resp.json()
                results = []
                for photo in data.get('results', []):
                    results.append({
                        'url': photo['urls']['regular'],
                        'thumb': photo['urls']['thumb'],
                        'width': photo['width'],
                        'height': photo['height'],
                        'description': photo.get('description', '') or photo.get('alt_description', ''),
                        'source': 'unsplash',
                        'photographer': photo['user']['name']
                    })
                return results
    except Exception as e:
        logger.error(f"Unsplash error: {e}")
    
    return []


async def _search_pexels_strict(
    session: aiohttp.ClientSession,
    query: str,
    api_key: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche Pexels avec parsing strict"""
    if not api_key:
        return []
    
    url = "https://api.pexels.com/v1/search"
    params = {
        'query': query,
        'per_page': per_page,
        'orientation': 'landscape'
    }
    headers = {'Authorization': api_key}
    
    try:
        async with session.get(url, params=params, headers=headers, timeout=10) as resp:
            if resp.status == 200:
                data = await resp.json()
                results = []
                for photo in data.get('photos', []):
                    results.append({
                        'url': photo['src']['large'],
                        'thumb': photo['src']['medium'],
                        'width': photo['width'],
                        'height': photo['height'],
                        'description': photo.get('alt', ''),
                        'source': 'pexels',
                        'photographer': photo['photographer']
                    })
                return results
    except Exception as e:
        logger.error(f"Pexels error: {e}")
    
    return []


# ============================================================================
# EXPORT
# ============================================================================

__all__ = [
    'route_category_from_content',
    'hard_context_filter',
    'generate_strict_queries',
    'strict_validate_and_score_image',
    'search_best_image_strict',
    'HARD_CONTEXT_RULES',
    'FOOD_MARKET_SIGNALS',
    'SHOPPING_SIGNALS'
]
