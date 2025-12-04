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

import os
import asyncio
import aiohttp
from typing import List, Dict, Optional, Tuple
import re
from urllib.parse import quote
import json
from emergentintegrations.llm.chat import LlmChat, UserMessage

# Configuration APIs
UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY', '')
PEXELS_API_KEY = os.getenv('PEXELS_API_KEY', '')
EMERGENT_LLM_KEY = os.getenv('EMERGENT_LLM_KEY', '')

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
    Génère 10-15 requêtes optimisées avec score de priorité
    Returns: [(query, priority_score), ...]
    """
    queries = []
    themes = detect_activity_theme(title, tags)
    continent = get_continent(country)
    
    # Nettoyer le titre (retirer tirets, descriptions)
    clean_title = re.sub(r'\s*[-–—]\s*.*$', '', title).strip()
    
    # Niveau 1 : Titre + Ville (priorité max)
    if clean_title and city:
        queries.append((f"{clean_title} {city}", 100))
        queries.append((f"{clean_title} {city} interior", 95))
    
    # Niveau 2 : Thème + Ville
    for theme in themes[:3]:
        queries.append((f"{theme} {city}", 90))
        queries.append((f"{theme} {city} {country}", 85))
    
    # Niveau 3 : Titre + Pays
    if clean_title:
        queries.append((f"{clean_title} {country}", 80))
    
    # Niveau 4 : Thème + Pays
    for theme in themes[:2]:
        queries.append((f"{theme} {country}", 75))
    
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
                print(f"  ✅ Bonne image trouvée (score >= 80)")
                break
    
    # Trier par score
    all_images.sort(key=lambda x: x['score'], reverse=True)
    
    if not all_images:
        print("  ❌ Aucune image trouvée")
        return {
            'bestImage': None,
            'alternatives': [],
            'metadata': {'searched_queries': [q[0] for q in queries[:5]]}
        }
    
    # Top résultats
    best = all_images[0]
    alternatives = [img['url'] for img in all_images[1:4]]
    
    print(f"  ✅ Meilleure image: {best['url']} (score: {best['score']})")
    print(f"  📸 Source: {best['source']}, par {best['photographer']}")
    
    result_metadata = {
        'score': best['score'],
        'source': best['source'],
        'photographer': best['photographer'],
        'color': best.get('color'),
        'description': best.get('description'),
        'searched_queries': [q[0] for q in queries[:5]],
        'from_cache': False
    }
    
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
            print(f"  ⚠️ Aucune image trouvée")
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
