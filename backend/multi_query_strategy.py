"""
🎯 STRATÉGIE MULTI-QUERY POUR RECHERCHE D'IMAGES

Ce module implémente une stratégie avancée de génération de requêtes multiples
pour maximiser les chances de trouver l'image parfaite.

Principe : Ne jamais utiliser 1 seule requête, toujours générer 5-10 requêtes
variées qui couvrent différents angles/perspectives du même lieu.

Auteur: Emergent AI
Date: Décembre 2025
"""

from typing import List, Tuple, Optional, Dict
import re
from landmark_aliases import find_landmark_match, get_all_keywords_for_landmark


def generate_multi_queries(
    activity_title: str,
    city: str,
    country: str,
    activity_category: str
) -> List[Tuple[str, int, str]]:
    """
    Génère 5-10 requêtes variées pour maximiser les chances de succès
    
    Stratégie :
    - Query A : Officielle (nom exact du monument)
    - Query B : Synonyme/Alias
    - Query C : Angle iconique (ex: "view from", "panorama")
    - Query D : Vue panoramique
    - Query E : Requête technique (architecture, matériau, style)
    
    Args:
        activity_title: Titre de l'activité
        city: Ville
        country: Pays
        activity_category: Catégorie
        
    Returns:
        List[(query: str, priority: int, strategy: str)]
        priority: 100 (meilleure) à 50 (fallback)
        strategy: "official", "synonym", "iconic_view", etc.
    """
    queries = []
    title_clean = re.sub(r'\s*[-–—]\s*.*$', '', activity_title).strip()
    
    # 🏛️ STRATÉGIE MONUMENTS : Utiliser les alias et keywords exclusifs
    landmark_match = find_landmark_match(title_clean, city, country)
    
    if landmark_match:
        print(f"  🏛️ Monument détecté: {landmark_match['landmark_key']}")
        
        # Query A : Keywords officiels (priorité max)
        for keyword in landmark_match['keywords_exclusive'][:3]:
            queries.append((
                f"{keyword}",
                100,
                "official_keyword"
            ))
            
            # Query A bis : Keyword + ville
            queries.append((
                f"{keyword} {city}",
                98,
                "official_keyword_city"
            ))
        
        # Query B : Alias français
        for alias in landmark_match['aliases_fr'][:2]:
            queries.append((
                f"{alias} {city}",
                95,
                "alias_fr"
            ))
        
        # Query C : Angle iconique
        monument_type = landmark_match.get('type', 'monument')
        if monument_type == 'monument':
            queries.append((
                f"{landmark_match['landmark_key']} panorama",
                93,
                "iconic_panorama"
            ))
            queries.append((
                f"{landmark_match['landmark_key']} sunset view",
                91,
                "iconic_sunset"
            ))
        elif monument_type == 'pont':
            queries.append((
                f"{landmark_match['landmark_key']} arch view",
                93,
                "iconic_arch"
            ))
        
        # Query D : Vue panoramique avec ville
        queries.append((
            f"{city} skyline {landmark_match['landmark_key']}",
            90,
            "skyline_view"
        ))
        
        # Query E : Détails techniques/architecture
        if monument_type in ['monument', 'palais']:
            queries.append((
                f"{landmark_match['landmark_key']} architecture",
                88,
                "architecture_detail"
            ))
    
    # 🏙️ STRATÉGIE GÉNÉRALE (si pas de monument connu)
    else:
        # Query A : Titre complet + ville + pays
        queries.append((
            f"{title_clean} {city} {country}",
            95,
            "full_context"
        ))
        
        # Query B : Titre + ville
        queries.append((
            f"{title_clean} {city}",
            93,
            "city_context"
        ))
        
        # Query C : Titre avec "view"
        queries.append((
            f"{title_clean} view {city}",
            91,
            "view_perspective"
        ))
        
        # Query D : Catégorie + ville (pour activités)
        if activity_category != 'culture':
            queries.append((
                f"{activity_category} {city} {country}",
                88,
                "category_context"
            ))
        
        # Query E : Panorama de la ville (fallback)
        queries.append((
            f"{city} panorama",
            85,
            "city_panorama"
        ))
    
    # Query F : Fallback géographique (pays + paysage)
    queries.append((
        f"{country} landscape",
        70,
        "country_fallback"
    ))
    
    # Dédupliquer (garder la meilleure priorité pour chaque query unique)
    unique_queries = {}
    for query, priority, strategy in queries:
        query_lower = query.lower()
        if query_lower not in unique_queries or unique_queries[query_lower][1] < priority:
            unique_queries[query_lower] = (query, priority, strategy)
    
    # Convertir en liste et trier par priorité
    final_queries = sorted(unique_queries.values(), key=lambda x: x[1], reverse=True)
    
    print(f"  📋 Générées {len(final_queries)} requêtes multi-stratégies")
    for q, p, s in final_queries[:5]:
        print(f"    • {s:20s} (P{p}): {q}")
    
    return final_queries


def calculate_notoriety_bonus(activity_title: str, city: str, country: str) -> Tuple[int, str]:
    """
    Calcule un bonus de score basé sur la notoriété du lieu
    
    Principe : Plus le lieu est célèbre, plus on est strict sur la validation
    
    Returns:
        (bonus_points, reason)
    """
    landmark_match = find_landmark_match(activity_title, city, country)
    
    if not landmark_match:
        return 0, "Lieu non reconnu comme monument célèbre"
    
    notoriety = landmark_match.get('notoriety_score', 50)
    
    if notoriety >= 90:
        # Monuments ultra-célèbres : bonus +20 si validé, mais rejet strict si doute
        return 20, f"Monument ultra-célèbre (score: {notoriety}) - validation stricte requise"
    elif notoriety >= 70:
        # Monuments connus : bonus +10
        return 10, f"Monument connu (score: {notoriety})"
    else:
        # Monuments moins connus : bonus +5
        return 5, f"Monument local (score: {notoriety})"
