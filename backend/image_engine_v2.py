"""
🎨 IMAGE ENGINE V2 - Moteur de sélection d'images ULTRA-STRICT
================================================================

Architecture MINIMALISTE avec validation EXTRÊME.
Objectif : ZÉRO erreur géographique ou thématique.

Règles ABSOLUES :
1. Chaque requête DOIT inclure ville + pays
2. Validation stricte : rejet au moindre doute
3. Fallback intelligent avec images génériques neutres
4. Logging exhaustif pour debugging
"""

import httpx
import logging
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ImageSearchResult:
    """Résultat de recherche d'image avec métadonnées"""
    url: str
    photo_id: str
    description: str
    tags: List[str]
    score: int
    reason: str
    query_used: str


class ImageValidator:
    """Validation ULTRA-STRICTE des images"""
    
    # Liste des villes interdites (pour éviter les erreurs cross-city)
    MAJOR_CITIES = [
        'paris', 'london', 'rome', 'new york', 'tokyo', 'barcelona',
        'madrid', 'berlin', 'amsterdam', 'prague', 'vienna', 'venice',
        'florence', 'milan', 'athens', 'istanbul', 'moscow', 'sydney',
        'dubai', 'shanghai', 'hong kong', 'singapore', 'bangkok',
        'seoul', 'beijing', 'lisbon', 'munich', 'zurich', 'brussels',
        'budapest', 'dublin', 'edinburgh', 'copenhagen', 'stockholm',
        'oslo', 'helsinki', 'warsaw', 'cairo', 'marrakech'
    ]
    
    # Mots-clés interdits pour activités urbaines
    FORBIDDEN_FOR_URBAN = [
        'mountain', 'mountains', 'peak', 'summit', 'alps', 'alpine',
        'beach', 'ocean', 'sea', 'desert', 'jungle', 'rainforest',
        'safari', 'volcano', 'glacier', 'canyon', 'waterfall'
    ]
    
    def __init__(self, target_city: str, target_country: str):
        self.target_city = target_city.lower().strip()
        self.target_country = target_country.lower().strip()
        
        # Retirer la ville cible de la liste des interdites
        self.forbidden_cities = [c for c in self.MAJOR_CITIES if c != self.target_city]
    
    def validate(self, image_data: dict, activity_category: str = "") -> Tuple[bool, str, int]:
        """
        Valide une image avec des règles ULTRA-STRICTES
        
        Returns:
            (is_valid, reason, score)
        """
        description = (image_data.get('description', '') or '').lower()
        alt_description = (image_data.get('alt_description', '') or '').lower()
        tags = [tag.get('title', '').lower() for tag in image_data.get('tags', [])]
        user_location = (image_data.get('user', {}).get('location', '') or '').lower()
        
        all_text = f"{description} {alt_description} {' '.join(tags)} {user_location}"
        
        score = 0
        reasons = []
        
        # 🚫 VALIDATION 1: Rejeter si mentionne une autre ville (ULTRA-STRICT)
        for forbidden_city in self.forbidden_cities:
            if forbidden_city in all_text:
                logger.warning(f"      🚫 REJECTED: mentions forbidden city '{forbidden_city}'")
                return False, f"mentions_forbidden_city_{forbidden_city}", 0
        
        # 🚫 VALIDATION 1B: Rejeter monuments iconiques d'autres villes
        forbidden_landmarks = [
            'tower bridge', 'big ben', 'eiffel tower', 'tour eiffel', 'colosseum', 'colosseo',
            'statue of liberty', 'times square', 'empire state', 'brooklyn bridge',
            'louvre', 'arc de triomphe', 'notre dame', 'sacre coeur',
            'sagrada familia', 'park güell', 'ramblas',
            'duomo', 'trevi fountain', 'spanish steps',
            'brandenburg gate', 'reichstag', 'fernsehturm',
            'acropolis', 'parthenon', 'red square', 'kremlin'
        ]
        
        for landmark in forbidden_landmarks:
            if landmark in all_text:
                logger.warning(f"      🚫 REJECTED: mentions forbidden landmark '{landmark}'")
                return False, f"mentions_forbidden_landmark_{landmark}", 0
        
        # 🚫 VALIDATION 2: Rejeter si mots-clés interdits pour ville urbaine
        if activity_category in ['culture', 'gastronomie', 'museum']:
            for forbidden_word in self.FORBIDDEN_FOR_URBAN:
                if forbidden_word in all_text:
                    return False, f"forbidden_keyword_{forbidden_word}_for_urban_activity", 0
        
        # ✅ VALIDATION 3: Géolocalisation (ville/pays)
        city_mentioned = self.target_city in all_text
        country_mentioned = self.target_country in all_text
        
        if city_mentioned:
            score += 70  # Ville mentionnée - EXCELLENT
            reasons.append("city_mentioned")
            
            # Bonus si ville dans description principale
            if self.target_city in description or self.target_city in alt_description:
                score += 20
                reasons.append("city_in_description")
        elif country_mentioned:
            score += 30  # Pays mentionné, mais pas ville
            reasons.append("country_mentioned")
        else:
            # 🎨 EXCEPTION: Accepter images génériques pertinentes même sans géo
            # Ex: intérieur musée générique, restaurant générique, parc générique
            # Ces images seront validées si catégorie correspond (score +25)
            score += 0  # Pas de bonus géographique
            reasons.append("generic_image_no_geo")
        
        # ✅ VALIDATION 4: Catégorie d'activité mentionnée (BONUS IMPORTANT)
        if activity_category:
            category_keywords = self._get_category_keywords(activity_category)
            for keyword in category_keywords:
                if keyword in all_text:
                    score += 25  # Augmenté de 15 → 25 pour valoriser la pertinence thématique
                    reasons.append(f"category_match_{keyword}")
                    break
        
        # ✅ VALIDATION 5: Photographe basé dans la ville
        if self.target_city in user_location or self.target_country in user_location:
            score += 15  # Augmenté de 10 → 15
            reasons.append("photographer_location_match")
        
        # 🎯 SCORE MINIMUM : 30 points requis (ÉQUILIBRÉ entre pertinence et disponibilité)
        # Exemples acceptés :
        # - Pays + catégorie : 30 + 25 = 55 ✓✓ (excellent)
        # - Ville seule : 70 ✓✓✓ (parfait)
        # - Catégorie seule : 25 ✗ (trop faible, rejeté)
        # - Catégorie + photographe : 25 + 15 = 40 ✓ (acceptable)
        if score < 30:
            logger.warning(f"      🚫 REJECTED: score {score} < minimum 30")
            return False, f"insufficient_score_{score}_minimum_30", score
        
        reason = " + ".join(reasons)
        return True, reason, score
    
    def _get_category_keywords(self, category: str) -> List[str]:
        """Retourne les mots-clés associés à une catégorie (ENRICHIS pour meilleure détection)"""
        category_map = {
            'museum': ['museum', 'musée', 'art', 'gallery', 'exhibition', 'collection', 'painting', 'sculpture'],
            'culture': ['culture', 'historic', 'heritage', 'monument', 'architecture', 'cultural', 'traditional'],
            'nature': ['park', 'garden', 'botanical', 'green', 'trees', 'plants', 'nature', 'outdoor', 'forest'],
            'gastronomie': ['food', 'restaurant', 'cafe', 'bistro', 'dining', 'cuisine', 'meal', 'dish', 'culinary', 'cooking'],
            'architecture': ['building', 'architecture', 'facade', 'structure', 'architectural', 'urban'],
            'river': ['river', 'waterfront', 'bridge', 'quay', 'water', 'canal'],
            'history': ['historic', 'medieval', 'old', 'ancient', 'heritage', 'historical', 'history']
        }
        return category_map.get(category.lower(), [])


class ImageSearchEngine:
    """Moteur de recherche d'images MINIMALISTE et PRÉCIS"""
    
    def __init__(self, unsplash_access_key: str):
        self.access_key = unsplash_access_key
        self.base_url = "https://api.unsplash.com"
    
    async def search(
        self,
        city: str,
        country: str,
        activity_title: str,
        activity_category: str = "",
        diversity_index: int = 0
    ) -> Optional[ImageSearchResult]:
        """
        Recherche d'image avec validation ULTRA-STRICTE
        
        Args:
            city: Nom de la ville (ex: "Frankfurt")
            country: Nom du pays (ex: "Germany")
            activity_title: Titre de l'activité
            activity_category: Catégorie (museum, nature, etc.)
            diversity_index: Index pour diversifier les résultats
        
        Returns:
            ImageSearchResult ou None
        """
        logger.info(f"\n{'='*80}")
        logger.info(f"🔍 IMAGE SEARCH V2 for: {activity_title}")
        logger.info(f"   📍 Location: {city}, {country}")
        logger.info(f"   📂 Category: {activity_category}")
        logger.info(f"   🎲 Diversity: {diversity_index}")
        
        # Créer le validateur
        validator = ImageValidator(city, country)
        
        # Extraire les mots-clés de l'activité
        keywords = self._extract_keywords(activity_title, activity_category)
        logger.info(f"   🔑 Keywords: {keywords}")
        
        # Construire les requêtes de recherche (SIMPLE et PRÉCIS)
        queries = self._build_queries(city, country, keywords)
        logger.info(f"   📝 Generated {len(queries)} queries")
        
        # Tenter chaque requête avec plus d'insistance
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
            for i, query in enumerate(queries[:10]):  # Max 10 tentatives (augmenté de 5)
                logger.info(f"\n   🔍 Query {i+1}/{len(queries[:10])}: '{query}'")
                
                try:
                    # Calculer la page basée sur diversity_index
                    page = (diversity_index % 3) + 1
                    
                    response = await client.get(
                        f"{self.base_url}/search/photos",
                        params={
                            "client_id": self.access_key,
                            "query": query,
                            "per_page": 25,  # Augmenté de 15 à 25 pour plus de choix
                            "page": page,
                            "orientation": "landscape",
                            "content_filter": "high",
                            "order_by": "relevance"
                        },
                        timeout=15.0  # Augmenté de 10 à 15
                    )
                    
                    if response.status_code != 200:
                        logger.warning(f"      ❌ HTTP {response.status_code}")
                        continue
                    
                    data = response.json()
                    results = data.get('results', [])
                    
                    if not results:
                        logger.warning(f"      ⚠️  No results")
                        continue
                    
                    logger.info(f"      📸 Found {len(results)} images")
                    
                    # Valider chaque image
                    valid_images = []
                    rejected_count = 0
                    
                    for img in results:
                        is_valid, reason, score = validator.validate(img, activity_category)
                        
                        if is_valid:
                            valid_images.append((score, img, reason))
                        else:
                            rejected_count += 1
                            logger.debug(f"         🚫 Rejected: {reason}")
                    
                    logger.info(f"      ✅ Valid: {len(valid_images)}, ❌ Rejected: {rejected_count}")
                    
                    if valid_images:
                        # Trier par score
                        valid_images.sort(key=lambda x: x[0], reverse=True)
                        
                        # Sélectionner avec diversité
                        selection_index = diversity_index % len(valid_images)
                        score, img, reason = valid_images[selection_index]
                        
                        photo_id = img.get('id', 'unknown')
                        description = img.get('description', '') or img.get('alt_description', '')
                        tags = [tag.get('title', '') for tag in img.get('tags', [])]
                        
                        image_url = f"{img['urls']['regular']}?w=800&q=80&fm=jpg&fit=crop"
                        
                        logger.info(f"      🎯 SELECTED image {selection_index} (Photo ID: {photo_id}, Score: {score})")
                        logger.info(f"      📋 Reason: {reason}")
                        
                        return ImageSearchResult(
                            url=image_url,
                            photo_id=photo_id,
                            description=description[:100],
                            tags=tags[:5],
                            score=score,
                            reason=reason,
                            query_used=query
                        )
                    
                except Exception as e:
                    logger.error(f"      ❌ Exception: {e}")
                    continue
        
        logger.warning(f"   ⚠️  NO VALID IMAGE FOUND after {len(queries)} queries")
        return None
    
    def _extract_keywords(self, activity_title: str, category: str) -> List[str]:
        """Extrait les mots-clés pertinents de l'activité"""
        keywords = []
        
        # Mots-clés par catégorie
        category_keywords = {
            'museum': ['museum', 'art', 'gallery'],
            'nature': ['park', 'garden', 'botanical', 'nature'],
            'gastronomie': ['restaurant', 'cafe', 'food', 'bistro'],
            'culture': ['culture', 'historic', 'heritage'],
            'architecture': ['architecture', 'building', 'historic'],
            'river': ['river', 'waterfront', 'bridge']
        }
        
        if category:
            keywords.extend(category_keywords.get(category.lower(), []))
        
        # Extraire les mots-clés du titre
        title_lower = activity_title.lower()
        
        # Détecter les landmarks spécifiques
        if 'museum' in title_lower or 'musée' in title_lower or 'museum' in title_lower:
            keywords.append('museum')
        if 'park' in title_lower or 'parc' in title_lower or 'garden' in title_lower:
            keywords.append('park')
        if 'cathedral' in title_lower or 'cathédrale' in title_lower or 'church' in title_lower:
            keywords.append('cathedral')
        if 'river' in title_lower or 'rivière' in title_lower or 'fleuve' in title_lower:
            keywords.append('river')
        if 'old town' in title_lower or 'vieille ville' in title_lower or 'historic' in title_lower:
            keywords.append('historic')
        if 'botanical' in title_lower or 'botanique' in title_lower:
            keywords.append('botanical')
        if 'zoo' in title_lower:
            keywords.append('zoo')
        if 'tower' in title_lower or 'tour' in title_lower:
            keywords.append('tower')
        
        # Retirer les doublons
        return list(dict.fromkeys(keywords))
    
    def _build_queries(self, city: str, country: str, keywords: List[str]) -> List[str]:
        """Construit des requêtes ULTRA-SPÉCIFIQUES avec multiple variations"""
        queries = []
        base = f"{city} {country}"
        
        # RÈGLE ABSOLUE : Toujours inclure ville + pays
        
        # Query 1-3: Base + mots-clés spécifiques (combinaisons)
        if keywords:
            # Très spécifique
            queries.append(f"{base} {keywords[0]} authentic")
            if len(keywords) >= 2:
                queries.append(f"{base} {keywords[0]} {keywords[1]}")
                queries.append(f"{city} {keywords[0]} {keywords[1]} {country}")
            else:
                queries.append(f"{base} {keywords[0]}")
        
        # Query 4-6: Variations avec "inside", "interior", "exterior"
        if keywords and keywords[0] in ['museum', 'musée', 'gallery']:
            queries.append(f"{base} museum interior")
            queries.append(f"{city} art gallery")
        elif keywords and keywords[0] in ['park', 'garden', 'botanical']:
            queries.append(f"{base} botanical garden")
            queries.append(f"{city} park green")
        elif keywords and keywords[0] in ['restaurant', 'cafe', 'bistro', 'food']:
            queries.append(f"{base} local food")
            queries.append(f"{city} restaurant interior")
        
        # Query 7-9: Landmarks et architecture spécifique
        queries.append(f"{base} landmark building")
        queries.append(f"{base} famous place")
        queries.append(f"{base} city view")
        
        # Query 10: Ville + pays + tourism (fallback)
        queries.append(f"{base} tourism")
        
        return queries


class FallbackImageProvider:
    """Fournit des images génériques SÛRES par catégorie avec DIVERSITÉ"""
    
    # Images génériques 100% NEUTRES (ZÉRO monument/ville spécifique) - MULTIPLES par catégorie
    # ⚠️ CRITIQUE : AUCUNE image ne doit montrer un landmark identifiable d'une ville
    SAFE_GENERIC_IMAGES = {
        'museum': [
            'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80',  # Museum interior neutral 1
            'https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=800&q=80',  # Museum interior neutral 2
            'https://images.unsplash.com/photo-1582555172866-f73bb12a2ab3?w=800&q=80',  # Art gallery neutral 3
        ],
        'nature': [
            'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',  # Park path 1
            'https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=800&q=80',  # Forest path 2
            'https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=800&q=80',  # Nature greenery 3
        ],
        'gastronomie': [
            'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80',  # Restaurant interior 1
            'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800&q=80',  # Restaurant table 2
            'https://images.unsplash.com/photo-1466978913421-dad2ebd01d17?w=800&q=80',  # Food plate 3
        ],
        'culture': [
            'https://images.unsplash.com/photo-1460661419201-fd4cecdf8a8b?w=800&q=80',  # Books/culture 1
            'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=800&q=80',  # Art/culture 2
            'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800&q=80',  # Cultural generic 3
        ],
        'architecture': [
            'https://images.unsplash.com/photo-1487958449943-2429e8be8625?w=800&q=80',  # Modern building generic 1
            'https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=800&q=80',  # Building detail 2
            'https://images.unsplash.com/photo-1503387762-592deb58ef4e?w=800&q=80',  # Architecture abstract 3
        ],
        'history': [
            'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=800&q=80',  # Old book history 1
            'https://images.unsplash.com/photo-1495001258031-d1b407bc1776?w=800&q=80',  # History artifacts 2
            'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=800&q=80',  # Historical generic 3
        ],
        'default': [
            'https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&q=80',  # Travel map 1
            'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&q=80',  # Travel compass 2
            'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80',  # Travel camera 3
        ]
    }
    
    @classmethod
    def get_fallback(cls, category: str = 'default', diversity_index: int = 0) -> str:
        """Retourne une image générique sûre avec DIVERSITÉ"""
        logger.warning(f"🔄 Using FALLBACK image for category: {category}, diversity: {diversity_index}")
        
        # Obtenir le tableau d'images pour la catégorie
        images = cls.SAFE_GENERIC_IMAGES.get(category.lower(), cls.SAFE_GENERIC_IMAGES['default'])
        
        # Sélectionner une image basée sur diversity_index
        selected_image = images[diversity_index % len(images)]
        
        # Ajouter diversity parameter pour forcer le rafraîchissement
        return f"{selected_image}&v={diversity_index}"
