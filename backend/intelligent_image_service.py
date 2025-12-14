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


async def search_unsplash(
    session: aiohttp.ClientSession,
    query: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche sur Unsplash"""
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
    except Exception as e:
        print(f"❌ Unsplash error for '{query}': {e}")
    
    return []


async def search_pexels(
    session: aiohttp.ClientSession,
    query: str,
    per_page: int = 5
) -> List[Dict]:
    """Recherche sur Pexels"""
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
    except Exception as e:
        print(f"❌ Pexels error for '{query}': {e}")
    
    return []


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
    
    # 🎯 PROMPT ULTRA-STRICT pour validation d'image
    prompt = f"""Tu es un expert en validation d'images touristiques avec TOLÉRANCE ZÉRO pour les erreurs et images abstraites.

**ACTIVITÉ À ILLUSTRER :**
- Titre : {activity_title}
- Lieu : {city}, {country}
- Catégorie : {category}

**IMAGES CANDIDATES :**
{''.join(images_list)}

**🚫 CRITÈRES DE REJET AUTOMATIQUE (si UNE seule condition = REJETER) :**
1. Monument/lieu ne correspond PAS à la ville (ex: Tour Eiffel pour Sydney = REJET)
2. Photo d'intérieur si activité extérieure (ex: intérieur pour "Sydney Opera House" = REJET)
3. Personnes en premier plan / selfies / portraits (sauf si activité sociale)
4. Nourriture visible (sauf si catégorie = gastronomie)
5. **Véhicules en premier plan** : voitures/routes/parkings/vans/camions (REJET IMMÉDIAT)
6. Image floue, pixelisée, sombre ou surexposée
7. Illustration/dessin/AI generated (sauf musée d'art)
8. Image trop générique (ciel vide, pelouse générique, paysage lambda)
9. Texte/logo/watermark visible
10. **Environnement géographique impossible** (désert pour ville, plage pour montagne, etc.)
11. **Images abstraites/artistiques** (main avec crayon, objets du quotidien, flat lays)
12. **Photos de stock génériques** sans lien avec le lieu (café générique, intérieur anonyme)
13. **Gros plans d'objets** qui ne montrent PAS le lieu/monument/architecture
14. **Paysages naturels pour activités urbaines** (désert/forêt pour ville = REJET)

**✅ CRITÈRES DE SÉLECTION POSITIFS (l'image DOIT avoir) :**
1. Monument/lieu IDENTIFIABLE et CORRESPONDANT à {city}
2. Vue emblématique que tout touriste reconnaîtrait
3. Qualité professionnelle (haute résolution, bien cadrée)
4. Orientation paysage (16:9 idéal)
5. Pas de personnes OU personnes en arrière-plan seulement
6. Correspond EXACTEMENT au type d'activité (monument = vue extérieure, musée = façade, plage = vue océan)
7. **Architecture/paysage urbain VISIBLE** pour activités urbaines
8. **Contexte géographique clair** : on doit comprendre OÙ c'est

**🎯 RÈGLE D'OR :**
Demande-toi : "Si je montre cette photo à un voyageur qui ne connaît pas {city}, va-t-il reconnaître immédiatement {activity_title} ?"
- Si OUI → C'est la bonne image
- Si NON ou DOUTE → REJETER

**EXEMPLES DE REJET :**
- "Place Royale" avec photo de main + crayon → REJET (abstrait, pas de place visible)
- "Centre culturel" avec photo de café générique → REJET (pas spécifique au lieu)
- "Musée" avec photo de table vide → REJET (pas le musée visible)
- **"Jerusalem" avec van dans le désert → REJET ABSOLU** (désert ≠ ville)
- **"Mur des Lamentations" avec route/voiture → REJET** (monument ≠ véhicule)
- **Toute activité urbaine avec paysage naturel/désert → REJET IMMÉDIAT**

**RÈGLES CONTEXTUELLES SUPPLÉMENTAIRES (À APPLIQUER EN PLUS DU RESTE) :**

1) Cohérence avec la ville et le type d'activité
- Si la ville est une ville urbaine de plaine (ex : Nantes, Romainville, Paris, Lyon, etc.), tu dois REJETER :
  - les paysages de haute montagne,
  - les déserts,
  - les plages tropicales,
  - les grands canyons ou paysages extrêmes.
- Pour ces villes, privilégie :
  - rues, bâtiments, façades, marchés, parcs urbains, places, ponts, quais, architecture locale.

2) Règles spécifiques par catégorie :
- Catégorie "gastronomie" ou "marché" :
  - L'image doit montrer de la nourriture, des stands, des étals, un marché, une terrasse de café ou un lieu où l'on mange.
  - Tu dois REJETER les images de paysages naturels (montagnes, forêts, falaises, mer, etc.) si aucun élément gastronomique n'est visible.
- Catégorie "culture" (musée, château, église, bâtiment historique) :
  - L'image doit montrer un bâtiment, une façade, un intérieur de salle, une œuvre d'art, ou un élément architectural.
  - Tu dois REJETER les photos de routes, bouchons, ronds-points, paysages naturels sans bâtiment identifiable.
- Catégorie "parc", "nature", "jardin" :
  - L'image doit montrer un parc, des arbres, des sentiers, de la verdure, éventuellement de l'eau.
  - Évite les paysages extrêmes qui ne correspondent pas à la ville (hautes montagnes pour une ville de plaine, etc.), sauf si l'activité mentionne explicitement un massif ou une randonnée en montagne.

3) Score minimal
- Si l'image ne respecte pas les règles ci-dessus, tu dois lui donner un score de pertinence ≤ 40 et "accept": false, même si elle est esthétiquement belle.

**VALIDATION STRICTE :**
- Si AUCUNE image ne passe tous les critères → retourne null
- Ne choisis une image que si tu es SÛR à 90%+ qu'elle illustre parfaitement l'activité
- En cas de doute → REJETER
- **Privilégie TOUJOURS les photos de monuments/architecture/lieux réels**

**RÉPONDS AU FORMAT JSON STRICT :**
{{
  "selected_image_index": <1-{len(images_list)} ou null si aucune appropriée>,
  "justification": "Pourquoi cette image correspond EXACTEMENT (monument visible, ville correcte, qualité professionnelle)",
  "confidence": <0-100, mets <70 si moindre doute>,
  "rejected_reasons": ["Raison du rejet des autres images"]
}}

Réponds UNIQUEMENT le JSON, rien d'autre."""

    try:
        # 🆕 Utiliser Litellm avec Emergent LLM Key (compatible Claude)
        if EMERGENT_LLM_KEY:
            import litellm
            import os
            
            # Configure proxy pour Emergent LLM Key
            proxy_url = os.getenv("INTEGRATION_PROXY_URL", "https://integrations.emergentagent.com")
            
            completion = litellm.completion(
                model="claude/claude-sonnet-4-20250514",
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
                api_key=EMERGENT_LLM_KEY,
                api_base=proxy_url + "/llm",
                custom_llm_provider="openai",
                temperature=0.1,
                max_tokens=500
            )
            response_text = completion.choices[0].message.content
        else:
            # Fallback sur Groq si Emergent LLM Key non disponible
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
    use_cache: bool = True
) -> Dict:
    """
    Fonction principale : recherche la meilleure image
    
    Args:
        exclude_urls: Liste d'URLs à exclure (pour éviter doublons)
        use_cache: Si True, utilise le cache (défaut: True)
    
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
    
    # 💾 VÉRIFIER CACHE D'ABORD
    if use_cache:
        try:
            from image_cache_service import get_cached_image, set_cached_image
            
            cached = await get_cached_image(title, city, country, tags)
            if cached and cached['image_url'] not in exclude_urls:
                print(f"  ✅ Image depuis cache ({cached['source']})")
                return {
                    'bestImage': cached['image_url'],
                    'alternatives': [],
                    'metadata': {**cached['metadata'], 'from_cache': True}
                }
        except Exception as e:
            print(f"  ⚠️ Erreur cache (ignorée): {e}")
    
    # Générer requêtes
    queries = generate_search_queries(title, city, country, tags)
    print(f"📝 {len(queries)} requêtes générées")
    
    all_images = []
    
    async with aiohttp.ClientSession() as session:
        # Rechercher sur les 5 premières requêtes (les plus prioritaires)
        for query, priority in queries[:5]:
            print(f"  🔎 '{query}' (priorité: {priority})")
            
            # Recherche parallèle Unsplash + Pexels
            unsplash_task = search_unsplash(session, query, per_page=3)
            pexels_task = search_pexels(session, query, per_page=3)
            
            unsplash_results, pexels_results = await asyncio.gather(
                unsplash_task, pexels_task, return_exceptions=True
            )
            
            # Gérer exceptions
            if isinstance(unsplash_results, Exception):
                unsplash_results = []
            if isinstance(pexels_results, Exception):
                pexels_results = []
            
            # Combiner et scorer
            for img in unsplash_results + pexels_results:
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
    
    # Trier par score basique
    all_images.sort(key=lambda x: x['score'], reverse=True)
    
    if not all_images:
        print("  ❌ Aucune image trouvée")
        return {
            'bestImage': None,
            'alternatives': [],
            'metadata': {'searched_queries': [q[0] for q in queries[:5]]}
        }
    
    # 🎯 Quality Scoring désactivé pour l'instant (trop restrictif)
    # TODO: Affiner les règles de scoring avant réactivation
    # Le LLM validation est suffisant pour sélectionner les bonnes images
    
    # 🎯 ÉTAPE CRITIQUE : Sélection guidée par LLM avec prompt strict
    # Prendre les 8 meilleures images selon le scoring (basique + quality)
    top_candidates = all_images[:8]
    
    print(f"\n🤖 Appel LLM pour sélection stricte parmi {len(top_candidates)} candidates...")
    
    # Déterminer la catégorie à partir des tags
    category = tags[0] if tags else 'general'
    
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
        # Fallback : utiliser le meilleur selon le scoring basique
        print("  ⚠️ LLM n'a pas trouvé d'image appropriée, fallback sur scoring basique")
        best = all_images[0]
        
        result_metadata = {
            'score': best['score'],
            'source': best['source'],
            'photographer': best['photographer'],
            'color': best.get('color'),
            'description': best.get('description'),
            'searched_queries': [q[0] for q in queries[:5]],
            'from_cache': False,
            'selected_by_llm': False
        }
    
    alternatives = [img['url'] for img in all_images[1:4]]
    
    print(f"  ✅ Meilleure image finale: {best['url'][:60]}...")
    print(f"  📸 Source: {best['source']}, par {best['photographer']}")
    
    # 💾 SAUVEGARDER EN CACHE
    if use_cache:
        try:
            from image_cache_service import set_cached_image
            await set_cached_image(title, city, country, tags, best['url'], result_metadata)
        except Exception as e:
            print(f"  ⚠️ Erreur sauvegarde cache (ignorée): {e}")
    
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
