"""
🖼️ INTELLIGENT IMAGE SEARCH SERVICE
Système automatisé de recherche d'images pertinentes via Unsplash + Pexels

Fonctionnalités :
- Analyse automatique de l'activité (titre, tags, contexte)
- Génération de 10-15 requêtes optimisées
- Recherche multi-sources (Unsplash + Pexels)
- Scoring de pertinence (0-100)
- Fallback géographique (ville → pays → continent → thème)
"""

# 🔥 IMPORTANT: Importer config EN PREMIER pour charger les clés API
from config import (
    UNSPLASH_API_KEY,
    PEXELS_API_KEY,
    GROQ_API_KEY,
    EMERGENT_LLM_KEY
)

import asyncio
import aiohttp
from typing import List, Dict, Optional, Tuple
import re
from urllib.parse import quote
import json
import logging
import os

# Import du système universel de validation
from category_rules import (
    get_category_rule,
    normalize_category,
    validate_image_for_category,
    check_required_keywords,
    check_forbidden_keywords
)
from golden_set_manager import (
    get_golden_set_for_category,
    get_best_golden_image,
    has_golden_set
)

# 🔒 Import du pipeline strict V2 (CORRECTIFS SHOPPING DÉFINITIFS)
from strict_image_pipeline_v2 import (
    route_category_v2,
    detect_shopping_subtype,
    validate_shopping_image_strict,
    hard_context_filter_v2,
    should_use_golden_set_shopping,
    SHOPPING_REQUIRED_SIGNALS,
    SHOPPING_FORBIDDEN_SIGNALS,
    SHOPPING_SUBTYPES
)

# Compatibilité avec ancien code (alias)
route_category_from_content = route_category_v2
hard_context_filter = hard_context_filter_v2

# Configure logger
logger = logging.getLogger(__name__)

# Utiliser les clés depuis config
UNSPLASH_ACCESS_KEY = UNSPLASH_API_KEY

# Log des clés chargées (masquées)
logger.info(f"🔑 API Keys loaded: UNSPLASH={'✅' if UNSPLASH_ACCESS_KEY else '❌'}, PEXELS={'✅' if PEXELS_API_KEY else '❌'}")

# Mapping thématiques
ACTIVITY_THEMES = {
    'café': ['cafe', 'coffee shop', 'interior', 'cozy', 'vintage'],
    'restaurant': ['restaurant', 'dining', 'food', 'cuisine', 'interior'],
    'coworking': ['coworking', 'workspace', 'modern office', 'creative space'],
    'jardin': ['garden', 'park', 'nature', 'outdoor', 'botanical'],
    'musée': ['museum', 'art', 'gallery', 'exhibition', 'cultural'],
    'monument': ['monument', 'architecture', 'landmark', 'historic'],
    'souk': ['market', 'souk', 'bazaar', 'shopping', 'traditional'],
    'plage': ['beach', 'ocean', 'coast', 'sand', 'seaside'],
    'montagne': ['mountain', 'hiking', 'nature', 'outdoor', 'landscape'],
    'spa': ['spa', 'wellness', 'relaxation', 'massage', 'hammam'],
    'détente': ['relaxation', 'calm', 'peaceful', 'zen', 'tranquil'],
    'culture': ['cultural', 'heritage', 'traditional', 'local', 'authentic'],
    'nature': ['nature', 'outdoor', 'landscape', 'natural', 'scenic'],
    'gastronomie': ['food', 'gastronomy', 'culinary', 'cuisine', 'dining']
}

# Continents pour fallback géographique
CONTINENT_MAPPING = {
    'europe': ['france', 'spain', 'italy', 'germany', 'uk', 'portugal', 'greece', 'netherlands'],
    'africa': ['morocco', 'egypt', 'tunisia', 'south africa', 'kenya', 'tanzania'],
    'asia': ['japan', 'china', 'thailand', 'vietnam', 'india', 'indonesia', 'korea'],
    'america': ['usa', 'canada', 'mexico', 'brazil', 'argentina', 'chile', 'colombia'],
    'oceania': ['australia', 'new zealand']
}


def detect_activity_theme(title: str, tags: List[str]) -> List[str]:
    """
    Détecte le thème principal de l'activité
    Returns: Liste de mots-clés pertinents
    """
    title_lower = title.lower()
    detected_themes = []
    
    # Détecter via tags
    for tag in tags:
        tag_lower = tag.lower()
        if tag_lower in ACTIVITY_THEMES:
            detected_themes.extend(ACTIVITY_THEMES[tag_lower])
    
    # Détecter via titre
    for theme_key, theme_words in ACTIVITY_THEMES.items():
        if theme_key in title_lower:
            detected_themes.extend(theme_words)
    
    # Extraire mots-clés du titre
    keywords = re.findall(r'\b[a-zA-ZÀ-ÿ]{4,}\b', title)
    detected_themes.extend([kw.lower() for kw in keywords[:3]])
    
    # Dédupliquer et limiter
    return list(dict.fromkeys(detected_themes))[:10]


def get_continent(country: str) -> Optional[str]:
    """Détecte le continent depuis le pays"""
    country_lower = country.lower()
    for continent, countries in CONTINENT_MAPPING.items():
        if any(c in country_lower for c in countries):
            return continent
    return None


def generate_search_queries(
    title: str,
    city: str,
    country: str,
    tags: List[str]
) -> List[Tuple[str, int]]:
    """
    Génère 10-15 requêtes ULTRA-CALIBRÉES avec score de priorité
    
    Nouveau système (inspiré TripAdvisor/Airbnb):
    - Keywords officiels pour monuments célèbres (pyramides, tour Eiffel, etc.)
    - Prompts avec exclusions explicites
    - Format professionnel pour qualité maximale
    
    Returns: [(query, priority_score), ...]
    """
    queries = []
    themes = detect_activity_theme(title, tags)
    continent = get_continent(country)
    
    # Nettoyer le titre (retirer tirets, descriptions)
    clean_title = re.sub(r'\s*[-–—]\s*.*$', '', title).strip()
    
    # 🎯 NOUVEAUTÉ : Vérifier si c'est un landmark célèbre avec keywords officiels
    # Approche SIMPLE : juste remplacer le titre par les keywords officiels (pas de prompt long)
    landmark_data = None
    try:
        from landmark_keywords import get_landmark_keywords
        landmark_data = get_landmark_keywords(clean_title, city, country)
        
        if landmark_data:
            print(f"  🏛️ Landmark célèbre détecté: {landmark_data['official_keywords'][0]}")
            
            # NIVEAU 1 : Keywords officiels COURTS (Pexels/Unsplash préfèrent 2-4 mots max)
            for keyword in landmark_data['official_keywords'][:3]:
                queries.append((f"{keyword} {city} {country}", 100))
                queries.append((f"{keyword} {city}", 98))
                queries.append((keyword, 96))  # Keyword seul en dernier recours
            
            # Note: On remplace le titre par les keywords officiels
            # Cela évite des requêtes comme "Pyramides de Gizeh" qui donnent des résultats génériques
            clean_title = landmark_data['official_keywords'][0]  # Utiliser le keyword officiel pour la suite
    except ImportError:
        print("  ⚠️ landmark_keywords module not available")
    except Exception as e:
        print(f"  ⚠️ Erreur landmark detection: {e}")
    
    # 🎯 NIVEAU 2 : ULTRA PRÉCIS - Titre + Ville + Pays (standard)
    if clean_title and city and country:
        queries.append((f"{clean_title} {city} {country}", 95))
        queries.append((f"{clean_title} in {city} {country}", 93))
    
    # Niveau 2 : Titre + Ville
    if clean_title and city:
        queries.append((f"{clean_title} {city}", 95))
        queries.append((f"{clean_title} at {city}", 93))
    
    # Niveau 3 : Thème + Ville + Pays (NOUVEAU - plus précis)
    for theme in themes[:3]:
        queries.append((f"{theme} {city} {country}", 90))
        queries.append((f"{theme} in {city}", 88))
    
    # Niveau 4 : Titre + Pays
    if clean_title:
        queries.append((f"{clean_title} {country}", 85))
    
    # Niveau 5 : Thème + Pays
    for theme in themes[:2]:
        queries.append((f"{theme} {country}", 80))
    
    # Niveau 5 : Ville seule (photography)
    queries.append((f"{city} travel photography", 70))
    queries.append((f"{city} street photography", 65))
    
    # Niveau 6 : Pays seul
    queries.append((f"{country} travel", 60))
    
    # Niveau 7 : Continent + thème (fallback)
    if continent:
        for theme in themes[:1]:
            queries.append((f"{theme} {continent}", 50))
    
    # Niveau 8 : Thème pur (fallback final)
    for theme in themes[:2]:
        queries.append((f"{theme}", 40))
    
    # Dédupliquer
    seen = set()
    unique_queries = []
    for query, priority in queries:
        if query not in seen:
            seen.add(query)
            unique_queries.append((query, priority))
    
    return unique_queries[:15]  # Max 15 requêtes


# 🚨 FLAG GLOBAL : Désactiver Unsplash si rate limit atteint
UNSPLASH_DISABLED = False
UNSPLASH_DISABLE_REASON = ""

async def search_unsplash(
    session: aiohttp.ClientSession,
    query: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche sur Unsplash - avec gestion du rate limit"""
    global UNSPLASH_DISABLED, UNSPLASH_DISABLE_REASON
    
    # Si Unsplash est désactivé (rate limit), skip immédiatement
    if UNSPLASH_DISABLED:
        logger.debug(f"⏭️ Unsplash skipped (disabled): {UNSPLASH_DISABLE_REASON}")
        return []
    
    if not UNSPLASH_ACCESS_KEY:
        print("⚠️ Unsplash API key missing")
        return []
    
    url = "https://api.unsplash.com/search/photos"
    params = {
        'query': query,
        'per_page': per_page,
        'orientation': 'landscape'
    }
    headers = {
        'Authorization': f'Client-ID {UNSPLASH_ACCESS_KEY}'
    }
    
    try:
        async with session.get(url, params=params, headers=headers, timeout=10) as resp:
            # 🚨 Gérer le rate limit (429)
            if resp.status == 429:
                UNSPLASH_DISABLED = True
                UNSPLASH_DISABLE_REASON = "Rate limit exceeded (429)"
                print(f"🚫 UNSPLASH RATE LIMITED - Switching to Pexels only")
                logger.warning("Unsplash API rate limit exceeded - disabled for this session")
                return []
            
            # Gérer les erreurs d'authentification (401, 403)
            if resp.status in [401, 403]:
                UNSPLASH_DISABLED = True
                UNSPLASH_DISABLE_REASON = f"Auth error ({resp.status})"
                print(f"🚫 UNSPLASH AUTH ERROR ({resp.status}) - Switching to Pexels only")
                logger.warning(f"Unsplash API auth error {resp.status} - disabled for this session")
                return []
            
            if resp.status == 200:
                data = await resp.json()
                results = []
                for photo in data.get('results', []):
                    results.append({
                        'url': photo['urls']['regular'],
                        'thumb': photo['urls']['thumb'],
                        'width': photo['width'],
                        'height': photo['height'],
                        'color': photo.get('color', '#000000'),
                        'description': photo.get('description', '') or photo.get('alt_description', ''),
                        'source': 'unsplash',
                        'photographer': photo['user']['name']
                    })
                return results
            else:
                print(f"⚠️ Unsplash returned status {resp.status} for '{query}'")
    except asyncio.TimeoutError:
        print(f"⏱️ Unsplash timeout for '{query}'")
    except Exception as e:
        print(f"❌ Unsplash error for '{query}': {e}")
    
    return []


async def search_pexels(
    session: aiohttp.ClientSession,
    query: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche sur Pexels - source principale de fallback"""
    if not PEXELS_API_KEY:
        print("⚠️ Pexels API key missing")
        return []
    
    url = "https://api.pexels.com/v1/search"
    params = {
        'query': query,
        'per_page': per_page,
        'orientation': 'landscape'
    }
    headers = {
        'Authorization': PEXELS_API_KEY
    }
    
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
                        'color': photo.get('avg_color', '#000000'),
                        'description': photo.get('alt', ''),
                        'source': 'pexels',
                        'photographer': photo['photographer']
                    })
                return results
            elif resp.status == 429:
                print(f"🚫 Pexels rate limited for '{query}'")
            else:
                print(f"⚠️ Pexels returned status {resp.status} for '{query}'")
    except asyncio.TimeoutError:
        print(f"⏱️ Pexels timeout for '{query}'")
    except Exception as e:
        print(f"❌ Pexels error for '{query}': {e}")
    
    return []


def universal_image_validation(
    image: Dict,
    category: str,
    activity_title: str
) -> Tuple[bool, int, str]:
    """
    🚨 VALIDATION UNIVERSELLE BLOQUANTE V2 - CORRECTIFS SHOPPING DÉFINITIFS
    
    Pipeline STRICT V2 :
    0. ROUTING CATÉGORIE (Parc → nature, marché → food)
    1. VALIDATION STRICTE SHOPPING (signaux requis + forbidden)
    2. HARD CONTEXT FILTER (autres catégories)
    3. ACTIVITY VISIBILITY (strictement bloquant)
    4. Keywords interdits/requis (catégories standards)
    
    Args:
        image: Dict avec 'description', 'url', etc.
        category: Catégorie de l'activité
        activity_title: Titre de l'activité
    
    Returns:
        (is_valid: bool, penalty_score: int, reason: str)
    """
    
    # Récupérer la description de l'image
    description = (image.get('description', '') or '').lower()
    
    if not description:
        logger.warning(f"  ⚠️ Image has no description, cannot validate")
        return False, 20, "No description available for validation"
    
    # ============================================================
    # 🔀 ÉTAPE 0 : ROUTING CATÉGORIE V2
    # Parc → nature (JAMAIS shopping), marché → food_market
    # ============================================================
    routed_category = route_category_v2(activity_title, description, category)
    
    if routed_category != category:
        logger.info(f"  🔀 ROUTING: '{category}' → '{routed_category}'")
    
    # Normaliser la catégorie routée
    normalized_category = normalize_category(routed_category)
    
    # ============================================================
    # 🛒 ÉTAPE 1 : VALIDATION STRICTE SHOPPING (V2)
    # Si catégorie shopping → validation spéciale avec signaux requis
    # ============================================================
    if normalized_category.lower() in ["shopping", "shopping_mall", "covered_passage", "shopping_street"]:
        # Détecter le sous-type
        subtype = detect_shopping_subtype(activity_title)
        
        # Validation stricte shopping
        is_valid, reason = validate_shopping_image_strict(description, activity_title, subtype)
        
        if not is_valid:
            logger.info(f"  ❌ SHOPPING STRICT REJECT: {reason}")
            return False, 30, reason
        
        # Vérifier si Golden Set prioritaire
        score = 75  # Score par défaut
        has_visual_proof = "storefront" in description or "shop" in description or "mall" in description
        
        if should_use_golden_set_shopping(score, subtype, has_visual_proof):
            logger.info(f"  🏆 GOLDEN SET RECOMMANDÉ pour {subtype}")
            # On retourne valide mais avec un score bas pour forcer Golden Set
            return True, 0, f"Valid but Golden Set recommended for {subtype}"
        
        logger.info(f"  ✅ SHOPPING VALID: {reason}")
        return True, 0, f"Valid shopping image: {reason}"
    
    # ============================================================
    # 🚨 ÉTAPE 2 : HARD CONTEXT FILTER V2 (autres catégories)
    # ============================================================
    passes_hard, hard_reason = hard_context_filter_v2(description, routed_category, activity_title)
    
    if not passes_hard:
        logger.info(f"  ❌ HARD REJECT: {hard_reason}")
        return False, 30, hard_reason
    
    # ============================================================
    # 🚨 ÉTAPE 3 : ACTIVITY VISIBILITY (STRICTEMENT BLOQUANT)
    # ============================================================
    from category_rules import check_activity_visibility
    
    activity_visible, activity_reason = check_activity_visibility(activity_title, description)
    
    if not activity_visible:
        logger.info(f"  ❌ REJECTED (activity not visible): {activity_reason}")
        return False, 25, activity_reason
    
    # ============================================================
    # 🚫 ÉTAPE 4 : VALIDATION STANDARD (autres catégories)
    # ============================================================
    rule = get_category_rule(normalized_category)
    
    if not rule:
        logger.debug(f"  ℹ️ No rules for category '{category}', accepting by default")
        return True, 0, "No specific rules for this category"
    
    # Vérifier keywords interdits
    has_forbidden = not check_forbidden_keywords(description, rule.forbidden_keywords)
    
    if has_forbidden:
        found_forbidden = [kw for kw in rule.forbidden_keywords if kw.lower() in description]
        logger.info(f"  ❌ REJECTED: Forbidden keyword(s) found: {found_forbidden[:2]}")
        return False, 10, f"Contains forbidden element: {found_forbidden[0]}"
    
    # Vérifier keywords requis
    has_required = check_required_keywords(description, rule.required_keywords)
    
    if not has_required:
        logger.info(f"  ❌ REJECTED: No required keyword found for category '{normalized_category}'")
        return False, 15, f"Missing required visual elements for {normalized_category}"
    
    # ✅ Image valide !
    logger.debug(f"  ✅ Image VALID for category '{normalized_category}'")
    return True, 0, f"Valid image for {normalized_category}"


def score_image(
    image: Dict,
    query: str,
    query_priority: int,
    city: str,
    country: str
) -> int:
    """
    Score une image de 0 à 100
    Critères : priorité requête, résolution, pertinence description
    """
    score = query_priority  # Base : priorité de la requête (40-100)
    
    # Bonus résolution (max +10)
    width = image.get('width', 0)
    if width >= 1920:
        score += 10
    elif width >= 1200:
        score += 5
    
    # Bonus ratio 16:9 (max +5)
    width = image.get('width', 0)
    height = image.get('height', 0)
    if height > 0:
        ratio = width / height
        if 1.5 <= ratio <= 1.9:  # Proche de 16:9
            score += 5
    
    # Bonus pertinence description (max +10)
    description = (image.get('description', '') or '').lower()
    query_lower = query.lower()
    city_lower = city.lower()
    country_lower = country.lower()
    
    if city_lower in description:
        score += 10
    elif country_lower in description:
        score += 5
    elif any(word in description for word in query_lower.split()):
        score += 3
    
    # Bonus source (Unsplash légèrement préféré pour qualité)
    if image.get('source') == 'unsplash':
        score += 2
    
    return min(score, 100)


async def llm_guided_selection(
    activity_title: str,
    city: str,
    country: str,
    category: str,
    candidate_images: List[Dict]
) -> Optional[Dict]:
    """
    🎯 Sélection guidée par LLM avec prompt strict
    
    Un expert LLM choisit LA meilleure image parmi les candidates,
    en se comportant comme un humain qui connaît parfaitement la destination.
    
    Args:
        candidate_images: [{'url': str, 'description': str, 'photographer': str, 'source': str}, ...]
    
    Returns: {
        'selected_url': str,
        'justification': str,
        'confidence': int (0-100)
    } ou None si aucune image appropriée
    """
    if not candidate_images:
        return None
    
    import logging
    logging.info(f"\n🤖 Sélection guidée par LLM pour: {activity_title}")
    
    # Charger la clé API à chaque appel (au cas où elle change)
    groq_key = os.getenv('GROQ_API_KEY', '')
    if not groq_key:
        logging.error("  ❌ GROQ_API_KEY not set")
        return None
    
    # Construire la liste des images candidates
    images_list = []
    for i, img in enumerate(candidate_images[:10]):  # Max 10 candidates
        images_list.append(f"""
Image {i+1}:
- URL: {img['url']}
- Description: {img.get('description', 'Aucune description')}
- Photographe: {img.get('photographer', 'Inconnu')}
- Source: {img.get('source', 'Unknown')}
""")
    
    # 🎯 PROMPT ULTRA-STRICT pour validation d'image (VERSION SAFE - AMÉLIORATION CIBLÉE)
    prompt = f"""Tu es un moteur de sélection d'images pour activités locales.
Ta priorité est la cohérence CONTEXTUELLE entre l'activité, la ville et l'image.

**ACTIVITÉ À ILLUSTRER :**
- Titre : {activity_title}
- Lieu : {city}, {country}
- Catégorie : {category}

**IMAGES CANDIDATES :**
{''.join(images_list)}

**🚫 RÈGLES DE REJET AUTOMATIQUE (HARD FILTERS) :**

1) COHÉRENCE GÉOGRAPHIQUE STRICTE
- Si l'activité est locale/urbaine (ex: centre commercial, marché, café, galerie) :
  → REJETER tout monument mondial célèbre NON lié à la ville (ex: Taj Mahal pour Loon op Zand = REJET IMMÉDIAT)
  → REJETER paysages extrêmes (montagnes, déserts, plages lointaines) si la ville ne s'y prête pas
- Favoriser des scènes plausibles pour la ville donnée (façades, intérieurs, rues commerçantes locales)

2) 🚨 RÈGLE BLOQUANTE – CATÉGORIE SHOPPING (PRIORITÉ ABSOLUE)
Si category = "shopping", l'image DOIT montrer AU MOINS UN des éléments suivants :
  → Vitrines de magasins avec enseignes visibles
  → Enseignes commerciales (Leclerc, Carrefour, boutiques identifiables)
  → Intérieur de centre commercial avec boutiques visibles
  → Galerie marchande avec commerces ouverts
  → Allées commerciales avec magasins
  → Façade de centre commercial avec logo/enseigne

⛔ INTERDICTIONS ABSOLUES POUR SHOPPING (score = 0-30 + accept=false) :
  → Châteaux, monuments historiques, bâtiments patrimoniaux
  → Bâtiments administratifs, mairies, églises
  → Escaliers vides, rampes, parkings vides
  → Architectures abstraites ou décoratives SANS commerce visible
  → Images purement esthétiques (verrières, structure) SANS boutiques
  → Façades de logements résidentiels
  
🔍 VÉRIFICATION OBLIGATOIRE : "Est-ce que je vois clairement un lieu de COMMERCE ?"
  → Si NON → REJET IMMÉDIAT même si l'image est belle

3) RÈGLES PAR CATÉGORIE (AUTRES)
- Catégorie "shopping" : VOIR RÈGLE BLOQUANTE CI-DESSUS (prioritaire)
  
- Catégorie "gastronomie" :
  → DOIT montrer : nourriture, étals, cafés/restaurants, marchés alimentaires
  → REJETER : paysages sans nourriture, portraits isolés
  
- Catégorie "culture" :
  → DOIT montrer : bâtiment culturel, façade, salle, œuvre d'art
  → REJETER : routes, trafic, paysages naturels sans bâtiment identifiable
  
- Catégorie "nature/parc" :
  → DOIT montrer : verdure, sentiers, parc urbain
  → REJETER : haute montagne si ville de plaine

3) FILTRES D'EXCLUSION UNIVERSELS
- Portrait gros plan / selfie / sport / scène sans lien direct → REJET
- Texte publicitaire dominant → REJET
- Image "stock générique" sans contexte → REJET
- Véhicules en premier plan (voitures, routes, parkings) → REJET
- Image floue, pixelisée, sombre ou surexposée → REJET
- Illustration/dessin/AI generated (sauf musée d'art) → REJET

**✅ CRITÈRES DE SÉLECTION POSITIFS :**
1. Scène PLAUSIBLE et IDENTIFIABLE pour {city}
2. Correspond EXACTEMENT à la catégorie {category}
3. Qualité professionnelle (haute résolution, bien cadrée)
4. Orientation paysage (16:9 idéal)
5. Pas de personnes OU personnes en arrière-plan seulement
6. Contexte géographique cohérent avec la ville

**🎯 RÈGLE D'OR :**
Demande-toi : "Cette image a-t-elle du SENS pour {activity_title} à {city} ?"
- Si OUI → Sélectionne
- Si NON ou DOUTE → REJETER

**EXEMPLES DE REJET CRITIQUES (À APPLIQUER STRICTEMENT) :**
- "Centre Commercial Leclerc Romainville" avec château → REJET ABSOLU (château ≠ commerce)
- "Centre Commercial Val d'Europe" avec rampe vide → REJET ABSOLU (pas de commerce visible)
- "Galerie marchande" avec architecture seule → REJET ABSOLU (pas de boutiques visibles)
- "Shopping Center à Loon op Zand" avec Taj Mahal → REJET ABSOLU (monument mondial hors contexte)
- "Marché de Talensac à Nantes" avec montagne → REJET (Nantes = ville de plaine)
- "Café local" avec portrait gros plan → REJET (pas le lieu visible)

**SCORING STRICT :**
- Si UNE règle ci-dessus est violée → score ≤ 40 et "accept": false
- Seuil d'acceptation minimum : 70/100
- En cas de doute → score < 70 et REJET

**VALIDATION FINALE :**
- Si AUCUNE image ne passe tous les critères → retourne null
- Ne choisis une image que si tu es SÛR à 85%+ qu'elle illustre parfaitement l'activité
- Privilégie TOUJOURS la cohérence contextuelle sur l'esthétique

**RÉPONDS AU FORMAT JSON STRICT (NE PAS MODIFIER CE FORMAT) :**
{{
  "selected_image_index": <1-{len(images_list)} ou null si aucune appropriée>,
  "justification": "Pourquoi cette image correspond au contexte de {city} et à la catégorie {category}",
  "confidence": <0-100, mets <70 si moindre doute>,
  "rejected_reasons": ["Raison du rejet des autres images"]
}}

Réponds UNIQUEMENT le JSON, rien d'autre."""

    try:
        # Utiliser Groq pour la validation LLM avec GROQ_API_KEY
        if groq_key:
            from groq import Groq
            client = Groq(api_key=groq_key)
            
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": "Tu es un expert en sélection d'images touristiques. Tu appliques des critères stricts comme un humain."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            response_text = completion.choices[0].message.content
        else:
            logging.error("  ❌ GROQ_API_KEY not available for LLM")
            return None
        
        # Parser JSON
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        
        if json_match:
            result = json.loads(json_match.group())
            
            selected_idx = result.get('selected_image_index')
            
            if selected_idx is None or selected_idx < 1 or selected_idx > len(candidate_images):
                logging.warning("  ❌ LLM: Aucune image appropriée trouvée")
                return None
            
            # Index 1-based dans le prompt, convertir en 0-based
            selected_img = candidate_images[selected_idx - 1]
            
            logging.info(f"  ✅ LLM a choisi l'image {selected_idx}/{len(candidate_images)}")
            logging.info(f"  📝 Justification: {result.get('justification', 'N/A')}")
            logging.info(f"  🎯 Confiance: {result.get('confidence', 0)}%")
            
            return {
                'selected_url': selected_img['url'],
                'justification': result.get('justification', ''),
                'confidence': result.get('confidence', 0),
                'metadata': selected_img
            }
        else:
            logging.error(f"  ⚠️ Erreur parsing réponse LLM: {response_text[:200]}")
            return None
    
    except Exception as e:
        import traceback
        logging.error(f"  ❌ Erreur LLM: {e}")
        logging.error(f"  📋 Traceback: {traceback.format_exc()}")
        return None


async def search_best_image(
    title: str,
    city: str,
    country: str,
    tags: List[str],
    exclude_urls: List[str] = [],
    use_cache: bool = True,
    debug: bool = False
) -> Dict:
    """
    Fonction principale : recherche la meilleure image avec cache 3 tiers
    
    Tiers:
    1. DB_EXACT: Correspondance exacte par cacheKey
    2. DB_FUZZY: Correspondance par city/category avec scoring
    3. PROVIDERS: Unsplash/Pexels puis persistance Cloudinary
    
    Args:
        exclude_urls: Liste d'URLs à exclure (pour éviter doublons)
        use_cache: Si True, utilise le cache (défaut: True)
        debug: Si True, inclut les infos de debug dans la réponse
    
    Returns: {
        'bestImage': str,
        'alternatives': List[str],
        'metadata': Dict
    }
    """
    print(f"\n🔍 Recherche image pour: {title} ({city}, {country})")
    print(f"📌 Tags: {tags}")
    if exclude_urls:
        print(f"🚫 {len(exclude_urls)} URL(s) à exclure")
    
    # Extraire category et keywords
    category = tags[0] if tags else 'general'
    keywords = tags[1:] if len(tags) > 1 else []
    
    # ============================================================
    # 🗄️ TIER 1 & 2: CACHE CLOUDINARY/MONGO (Nouveau système)
    # ============================================================
    if use_cache:
        try:
            from image_cache_store import (
                resolve_image_from_cache,
                extract_keywords_from_title,
                SourceTier
            )
            
            # Enrichir keywords avec ceux extraits du titre
            all_keywords = list(set(keywords + extract_keywords_from_title(title)))
            
            cached_result = await resolve_image_from_cache(
                city=city,
                category=category,
                place_name=title,
                keywords=all_keywords,
                try_fuzzy=True
            )
            
            if cached_result and cached_result['url'] not in exclude_urls:
                source_tier = cached_result.get('source_tier', 'CACHE')
                print(f"  ✅ Image depuis {source_tier}: {cached_result['url'][:60]}...")
                
                metadata = {
                    'source': 'cloudinary_cache',
                    'source_tier': source_tier,
                    'from_cache': True,
                    **cached_result.get('metadata', {})
                }
                
                if debug:
                    metadata['cache_hit_type'] = source_tier
                    metadata['fuzzy_score'] = cached_result.get('fuzzy_score')
                
                return {
                    'bestImage': cached_result['url'],
                    'alternatives': [],
                    'metadata': metadata
                }
            
            print(f"  ⏭️ Cache miss, passage aux providers externes...")
            
        except ImportError as e:
            print(f"  ⚠️ image_cache_store non disponible: {e}")
        except Exception as e:
            print(f"  ⚠️ Erreur cache Cloudinary (ignorée): {e}")
    
    # ============================================================
    # 📦 FALLBACK: Ancien cache (image_cache_service)
    # ============================================================
    if use_cache:
        try:
            from image_cache_service import get_cached_image
            
            cached = await get_cached_image(title, city, country, tags)
            if cached and cached['image_url'] not in exclude_urls:
                print(f"  ✅ Image depuis cache legacy ({cached['source']})")
                return {
                    'bestImage': cached['image_url'],
                    'alternatives': [],
                    'metadata': {
                        **cached['metadata'],
                        'from_cache': True,
                        'source_tier': 'LEGACY_CACHE'
                    }
                }
        except Exception as e:
            print(f"  ⚠️ Erreur cache legacy (ignorée): {e}")
    
    # Générer requêtes
    queries = generate_search_queries(title, city, country, tags)
    print(f"📝 {len(queries)} requêtes générées")
    
    all_images = []
    
    async with aiohttp.ClientSession() as session:
        # Rechercher sur les 5 premières requêtes (les plus prioritaires)
        for query, priority in queries[:5]:
            print(f"  🔎 '{query}' (priorité: {priority})")
            
            # Recherche parallèle Unsplash + Pexels
            # Note: Si Unsplash est rate-limited, il retournera [] immédiatement
            unsplash_task = search_unsplash(session, query, per_page=3)
            pexels_task = search_pexels(session, query, per_page=5)  # Plus de résultats Pexels comme compensation
            
            unsplash_results, pexels_results = await asyncio.gather(
                unsplash_task, pexels_task, return_exceptions=True
            )
            
            # Gérer exceptions
            if isinstance(unsplash_results, Exception):
                print(f"  ⚠️ Unsplash exception: {unsplash_results}")
                unsplash_results = []
            if isinstance(pexels_results, Exception):
                print(f"  ⚠️ Pexels exception: {pexels_results}")
                pexels_results = []
            
            # Log des résultats
            unsplash_count = len(unsplash_results) if unsplash_results else 0
            pexels_count = len(pexels_results) if pexels_results else 0
            print(f"    📊 Résultats: Unsplash={unsplash_count}, Pexels={pexels_count}")
            
            # Combiner et scorer - Pexels en premier si Unsplash échoue
            combined_results = list(pexels_results) + list(unsplash_results)
            
            for img in combined_results:
                # Exclure les URLs déjà utilisées
                if img['url'] in exclude_urls:
                    print(f"    🚫 Image exclue (doublon): {img['url'][:60]}...")
                    continue
                
                img_score = score_image(img, query, priority, city, country)
                img['score'] = img_score
                all_images.append(img)
            
            # Si on a déjà de bons résultats (score > 80), stop
            if any(img['score'] >= 80 for img in all_images):
                print("  ✅ Bonne image trouvée (score >= 80)")
                break
        
        # 🚨 FALLBACK SUPPLÉMENTAIRE : Si pas assez de résultats, élargir la recherche Pexels
        if len(all_images) < 3 and not UNSPLASH_DISABLED:
            print(f"  ⚠️ Peu de résultats ({len(all_images)}), recherche élargie sur Pexels...")
            for query, priority in queries[5:8]:  # Requêtes suivantes
                pexels_results = await search_pexels(session, query, per_page=5)
                for img in pexels_results:
                    if img['url'] not in exclude_urls:
                        img['score'] = score_image(img, query, priority, city, country)
                        all_images.append(img)
    
    # Trier par score basique
    all_images.sort(key=lambda x: x['score'], reverse=True)
    
    if not all_images:
        print("  ❌ Aucune image trouvée")
        return {
            'bestImage': None,
            'alternatives': [],
            'metadata': {'searched_queries': [q[0] for q in queries[:5]]}
        }
    
    # 🎯 PIPELINE UNIVERSEL DE VALIDATION (Phase 1: 5 catégories critiques)
    print(f"\n🔍 PIPELINE UNIVERSEL DE VALIDATION")
    
    # Déterminer la catégorie à partir des tags
    category = tags[0] if tags else 'general'
    normalized_cat = normalize_category(category)
    
    print(f"📂 Catégorie: {category} → {normalized_cat}")
    
    # 🚨 ÉTAPE 1 : VALIDATION BLOQUANTE sur toutes les images
    print(f"🚨 ÉTAPE 1: Validation bloquante sur {len(all_images)} images...")
    
    validated_images = []
    rejected_count = 0
    
    for img in all_images:
        is_valid, penalty, reason = universal_image_validation(img, category, title)
        
        if is_valid:
            validated_images.append(img)
        else:
            rejected_count += 1
            logger.debug(f"  ❌ Rejected: {img['url'][:50]}... - {reason}")
    
    print(f"  ✅ {len(validated_images)} images validées | ❌ {rejected_count} rejetées")
    
    # 🏆 ÉTAPE 2 : Si aucune image valide → Fallback Golden Set (APRÈS validation complète uniquement)
    if not validated_images:
        print(f"⚠️ AUCUNE IMAGE VALIDE après validation stricte → Fallback Golden Set")
        
        golden_url = get_best_golden_image(normalized_cat)
        
        if golden_url:
            print(f"  🏆 Utilisation Golden Set: {golden_url[:60]}...")
            
            return {
                'bestImage': golden_url,
                'alternatives': [],
                'metadata': {
                    'source': 'golden_set',
                    'category': normalized_cat,
                    'fallback_reason': 'No valid candidate after strict validation',
                    'searched_queries': [q[0] for q in queries[:5]],
                    'from_cache': False,
                    'validation_passed': False
                }
            }
        else:
            print(f"  ❌ Pas de Golden Set disponible pour '{normalized_cat}'")
            # 🚫 NE PAS accepter d'images non validées - retourner None
            print(f"  ❌ ÉCHEC: Aucune image valide trouvée")
            return {
                'bestImage': None,
                'alternatives': [],
                'metadata': {
                    'error': 'No valid image found after strict validation',
                    'searched_queries': [q[0] for q in queries[:5]],
                    'validation_passed': False
                }
            }
    
    # 🎯 ÉTAPE 3 : Sélection finale (scoring + LLM optionnel)
    top_candidates = validated_images[:8]
    
    print(f"\n🤖 ÉTAPE 3: Sélection LLM parmi {len(top_candidates)} images validées...")
    
    llm_selection = await llm_guided_selection(
        activity_title=title,
        city=city,
        country=country,
        category=category,
        candidate_images=top_candidates
    )
    
    # Si le LLM a choisi une image, l'utiliser
    if llm_selection and llm_selection.get('selected_url'):
        best_url = llm_selection['selected_url']
        
        # Retrouver l'image complète dans all_images
        best = next((img for img in all_images if img['url'] == best_url), all_images[0])
        
        print(f"  ✅ Image sélectionnée par LLM: {best['url'][:60]}...")
        print(f"  📝 {llm_selection.get('justification', '')}")
        
        # 🚫 SOFT OVERRIDE SUPPRIMÉ (v3)
        # Le Golden Set n'intervient qu'en dernier recours après validation complète
        # Les images validées sont TOUJOURS préférées au Golden Set
        best_score = best.get('score', 0)
        llm_confidence = llm_selection.get('confidence', 0)
        
        # Log sans override
        print(f"  📊 Score: {best_score}, LLM confidence: {llm_confidence}")
        
        result_metadata = {
            'score': best.get('score', 0),
            'llm_confidence': llm_selection.get('confidence', 0),
            'llm_justification': llm_selection.get('justification', ''),
            'source': best['source'],
            'photographer': best['photographer'],
            'color': best.get('color'),
            'description': best.get('description'),
            'searched_queries': [q[0] for q in queries[:5]],
            'from_cache': False,
            'selected_by_llm': True
        }
    else:
        # 🚫 v3: PAS de Golden Set après LLM - utiliser les images VALIDÉES uniquement
        print("  ⚠️ LLM n'a pas trouvé d'image appropriée parmi les validées")
        
        # Utiliser la meilleure image VALIDÉE (pas le Golden Set)
        if validated_images:
            best = validated_images[0]
            print(f"  📊 Utilisation meilleure image validée: {best['url'][:60]}...")
            
            result_metadata = {
                'score': best['score'],
                'source': best['source'],
                'photographer': best['photographer'],
                'color': best.get('color'),
                'description': best.get('description'),
                'searched_queries': [q[0] for q in queries[:5]],
                'from_cache': False,
                'selected_by_llm': False,
                'validation_passed': True
            }
        else:
            # Ce cas ne devrait pas arriver car on a déjà géré le cas "pas d'images validées"
            print("  ❌ ERREUR: Aucune image validée disponible")
            return {
                'bestImage': None,
                'alternatives': [],
                'metadata': {
                    'error': 'No validated images available',
                    'searched_queries': [q[0] for q in queries[:5]]
                }
            }
    
    alternatives = [img['url'] for img in all_images[1:4]]
    
    print(f"  ✅ Meilleure image finale: {best['url'][:60]}...")
    print(f"  📸 Source: {best['source']}, par {best['photographer']}")
    
    # Ajouter source_tier aux metadata
    result_metadata['source_tier'] = 'UNSPLASH' if best['source'] == 'unsplash' else 'PEXELS'
    
    # ============================================================
    # ☁️ PERSISTANCE CLOUDINARY (Tier 3 - après sélection)
    # ============================================================
    if use_cache:
        try:
            from image_cache_store import (
                persist_chosen_image_to_cloudinary_and_cache,
                extract_keywords_from_title
            )
            
            all_keywords = list(set(tags[1:] if len(tags) > 1 else []) | set(extract_keywords_from_title(title)))
            
            persist_result = await persist_chosen_image_to_cloudinary_and_cache(
                image_url=best['url'],
                city=city,
                country=country,
                category=category,
                place_name=title,
                keywords=all_keywords,
                source_provider=best['source'],
                photographer=best.get('photographer'),
                source_url=best['url'],
                llm_confidence=result_metadata.get('llm_confidence'),
                llm_justification=result_metadata.get('llm_justification'),
                validation_score=best.get('score')
            )
            
            if persist_result:
                print(f"  ☁️ Persisté vers Cloudinary: {persist_result.get('cloudinary_url', '')[:50]}...")
                # Remplacer l'URL par celle de Cloudinary pour les prochains appels
                result_metadata['cloudinary_url'] = persist_result.get('cloudinary_url')
                result_metadata['cloudinary_public_id'] = persist_result.get('cloudinary_public_id')
        except ImportError:
            print(f"  ⚠️ image_cache_store non disponible pour persistance")
        except Exception as e:
            print(f"  ⚠️ Erreur persistance Cloudinary (ignorée): {e}")
    
    # 💾 SAUVEGARDER EN CACHE LEGACY (backup)
    if use_cache:
        try:
            from image_cache_service import set_cached_image
            await set_cached_image(title, city, country, tags, best['url'], result_metadata)
        except Exception as e:
            print(f"  ⚠️ Erreur sauvegarde cache legacy (ignorée): {e}")
    
    return {
        'bestImage': best['url'],
        'alternatives': alternatives,
        'metadata': result_metadata
    }


async def search_diverse_images_batch(
    activities: List[Dict]
) -> List[Dict]:
    """
    Recherche des images diverses pour un batch d'activités
    Garantit qu'il n'y a pas de doublons visuels
    
    Args:
        activities: [{
            'title': str,
            'city': str,
            'country': str,
            'tags': List[str]
        }, ...]
    
    Returns:
        List of activities with 'image_url' added
    """
    print(f"\n🎨 Recherche d'images diversifiées pour {len(activities)} activités...")
    
    used_urls = []
    results = []
    
    for i, activity in enumerate(activities):
        print(f"\n📍 Activité {i+1}/{len(activities)}: {activity['title']}")
        
        # Rechercher image en excluant celles déjà utilisées
        image_result = await search_best_image(
            title=activity['title'],
            city=activity.get('city', ''),
            country=activity.get('country', ''),
            tags=activity.get('tags', []),
            exclude_urls=used_urls
        )
        
        if image_result.get('bestImage'):
            activity['image_url'] = image_result['bestImage']
            activity['image_metadata'] = image_result.get('metadata', {})
            used_urls.append(image_result['bestImage'])
            
            print(f"  ✅ Image assignée: {image_result['bestImage'][:60]}...")
        else:
            print("  ⚠️ Aucune image trouvée")
            activity['image_url'] = None
        
        results.append(activity)
    
    return results


# Test standalone
if __name__ == '__main__':
    async def test():
        result = await search_best_image(
            title="Café de la Poste - ambiance charmante",
            city="Marrakech",
            country="Morocco",
            tags=["détente", "café", "vintage"]
        )
        print("\n📊 RÉSULTAT:")
        print(result)
    
    asyncio.run(test())
