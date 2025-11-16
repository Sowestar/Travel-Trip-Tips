"""
Enhanced Image Search with Semantic Validation
Recherche d'images améliorée avec validation sémantique pour TTT
"""

import httpx
import logging
from typing import List, Dict, Optional, Tuple
import time


class EnhancedImageSearch:
    """Advanced image search with semantic validation for activity images"""
    
    def __init__(self, unsplash_service):
        self.unsplash = unsplash_service
        
    async def search_activity_images(
        self, 
        activity_title: str, 
        city: str, 
        country: str, 
        category: str,
        language: str = "en"
    ) -> List[str]:
        """
        Search for 1-3 highly relevant HD images for an activity
        
        Pipeline obligatoire :
        1. Construire requête spécifique
        2. Validation sémantique
        3. Sélectionner 3 photos (principale, ambiance, détail)
        4. Rejet automatique si non pertinent
        """
        
        logging.info(f"🔍 Enhanced image search for: {activity_title} in {city}, {country}")
        
        # Step 1: Build specific search queries
        search_queries = self._build_search_queries(
            activity_title, city, country, category, language
        )
        
        # Step 2: Search and validate images
        validated_images = []
        
        for query in search_queries[:3]:  # Try top 3 queries
            images = await self._search_unsplash(query)
            
            if images:
                # Validate each image semantically
                for img in images[:10]:  # Check top 10 results
                    if self._validate_image_semantically(img, city, country, category):
                        validated_images.append(img)
                        
                        if len(validated_images) >= 3:
                            break
            
            if len(validated_images) >= 3:
                break
        
        # Step 3: Select best 3 images (main, ambiance, detail)
        selected_images = self._select_best_images(validated_images, category)
        
        # Step 4: Format URLs
        image_urls = [self._format_image_url(img) for img in selected_images]
        
        logging.info(f"✅ Selected {len(image_urls)} validated images for {activity_title}")
        return image_urls
    
    def _build_search_queries(
        self, 
        activity_title: str, 
        city: str, 
        country: str, 
        category: str,
        language: str
    ) -> List[str]:
        """
        Build highly specific search queries
        Format: "[activité] + [lieu] + [mot-clé catégorie]"
        """
        
        queries = []
        title_lower = activity_title.lower()
        city_clean = city.strip()
        country_clean = country.strip()
        
        # Extract key concepts from title
        concepts = self._extract_concepts(title_lower)
        
        # Category keywords
        category_keywords = {
            'culture': ['museum', 'art', 'gallery', 'heritage', 'monument'],
            'food': ['food', 'cuisine', 'restaurant', 'market', 'cooking'],
            'gastronomie': ['food', 'cuisine', 'restaurant', 'dish', 'meal'],
            'nature': ['nature', 'landscape', 'outdoor', 'hiking', 'forest'],
            'adventure': ['adventure', 'activity', 'outdoor', 'sport'],
            'architecture': ['architecture', 'building', 'monument', 'historic'],
            'family': ['family', 'park', 'entertainment', 'children'],
            'boat': ['boat', 'cruise', 'water', 'river', 'sailing'],
            'shopping': ['market', 'shopping', 'bazaar', 'vendor']
        }
        
        cat_keywords = category_keywords.get(category.lower(), [category])
        
        # Priority 1: Specific landmark + city + category
        if concepts['landmark']:
            for cat_kw in cat_keywords[:2]:
                queries.append(f"{concepts['landmark']} {city_clean} {country_clean} {cat_kw}")
        
        # Priority 2: Activity type + city + category
        if concepts['activity_type']:
            for cat_kw in cat_keywords[:2]:
                queries.append(f"{concepts['activity_type']} {city_clean} {country_clean} {cat_kw}")
        
        # Priority 3: Category + city + authentic
        queries.append(f"{category} {city_clean} {country_clean} authentic local")
        
        # Priority 4: City + category + experience
        queries.append(f"{city_clean} {country_clean} {category} experience")
        
        # Priority 5: Country + category (fallback for rare cities)
        queries.append(f"{country_clean} {category} traditional")
        
        # ENHANCED: Add unique fallback queries using activity title keywords
        # This ensures different activities get different images even with generic searches
        title_words = [w for w in activity_title.lower().split() if len(w) > 3 and w not in ['dans', 'avec', 'pour', 'the', 'and', 'with', 'for', 'para', 'con', 'und', 'mit']]
        if title_words:
            # Use first unique keyword from title
            unique_keyword = title_words[0]
            queries.append(f"{unique_keyword} {city_clean} {category}")
            queries.append(f"{city_clean} {unique_keyword}")
        
        logging.info(f"📝 Built {len(queries)} search queries. Top 3: {queries[:3]}")
        return queries
    
    def _extract_concepts(self, title: str) -> Dict[str, Optional[str]]:
        """Extract key concepts from activity title - MULTILINGUAL (FR/EN/ES/DE)"""
        
        title_lower = title.lower()
        
        # Famous landmarks - MULTILINGUAL
        landmarks = {
            # English
            'eiffel': 'Eiffel Tower', 'louvre': 'Louvre Museum', 'notre-dame': 'Notre Dame',
            'notre dame': 'Notre Dame', 'sagrada familia': 'Sagrada Familia', 'colosseum': 'Colosseum',
            'big ben': 'Big Ben', 'tower bridge': 'Tower Bridge',
            'statue liberty': 'Statue of Liberty', 'mount fuji': 'Mount Fuji',
            'taj mahal': 'Taj Mahal', 'great wall': 'Great Wall',
            'machu picchu': 'Machu Picchu', 'christ redeemer': 'Christ the Redeemer',
            
            # French
            'colisée': 'Colosseum', 'colisee': 'Colosseum', 'forum romain': 'Roman Forum',
            'panthéon': 'Pantheon', 'pantheon': 'Pantheon', 'vatican': 'Vatican',
            'fontaine trevi': 'Trevi Fountain', 'trevi': 'Trevi Fountain',
            'versailles': 'Palace of Versailles', 'arc triomphe': 'Arc de Triomphe',
            'sacré-coeur': 'Sacre Coeur', 'sacre coeur': 'Sacre Coeur',
            'mont saint-michel': 'Mont Saint Michel', 'mont saint michel': 'Mont Saint Michel',
            'tour eiffel': 'Eiffel Tower', 'musée orsay': 'Musee Orsay', 'orsay': 'Musee Orsay',
            
            # Spanish  
            'coliseo': 'Colosseum', 'vaticano': 'Vatican', 'torre eiffel': 'Eiffel Tower',
            'sagrada familia': 'Sagrada Familia', 'alhambra': 'Alhambra',
            
            # German
            'kolosseum': 'Colosseum', 'eiffelturm': 'Eiffel Tower', 'vatikan': 'Vatican'
        }
        
        landmark = None
        for key, value in landmarks.items():
            if key in title_lower:
                landmark = value
                break
        
        # Activity types - MULTILINGUAL
        activity_types = {
            # English
            'museum': 'museum', 'gallery': 'art gallery', 'cooking': 'cooking class',
            'cruise': 'boat cruise', 'tour': 'guided tour', 'tasting': 'food tasting',
            'hiking': 'hiking trail', 'diving': 'scuba diving', 'snorkeling': 'snorkeling',
            'market': 'local market', 'temple': 'temple', 'palace': 'palace',
            'shopping': 'shopping', 'walk': 'walking tour', 'bike': 'cycling tour',
            
            # French
            'musée': 'museum', 'musee': 'museum', 'galerie': 'art gallery',
            'visite': 'tour', 'balade': 'walk', 'promenade': 'walk',
            'croisière': 'boat cruise', 'croisiere': 'boat cruise',
            'dégustation': 'food tasting', 'degustation': 'food tasting',
            'cours cuisine': 'cooking class', 'atelier': 'workshop',
            'marché': 'market', 'marche': 'market',
            'randonnée': 'hiking', 'randonnee': 'hiking',
            'plongée': 'diving', 'plongee': 'diving',
            'shopping': 'shopping', 'boutique': 'shopping',
            
            # Spanish
            'museo': 'museum', 'galería': 'art gallery', 'galeria': 'art gallery',
            'visita': 'tour', 'paseo': 'walk', 'crucero': 'cruise',
            'degustación': 'food tasting', 'degustacion': 'food tasting',
            'mercado': 'market', 'compras': 'shopping',
            
            # German
            'museum': 'museum', 'galerie': 'art gallery',
            'rundgang': 'tour', 'spaziergang': 'walk',
            'kreuzfahrt': 'cruise', 'verkostung': 'food tasting',
            'markt': 'market', 'einkaufen': 'shopping'
        }
        
        activity_type = None
        for key, value in activity_types.items():
            if key in title_lower:
                activity_type = value
                break
        
        return {
            'landmark': landmark,
            'activity_type': activity_type
        }
    
    async def _search_unsplash(self, query: str) -> List[Dict]:
        """Search Unsplash API with specific query"""
        
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
                response = await client.get(
                    f"{self.unsplash.base_url}/search/photos",
                    params={
                        "client_id": self.unsplash.access_key,
                        "query": query,
                        "per_page": 20,
                        "orientation": "landscape",
                        "content_filter": "high",
                        "order_by": "relevance"
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    results = data.get("results", [])
                    logging.info(f"   Query '{query}': {len(results)} results")
                    return results
                else:
                    logging.warning(f"   Unsplash API returned {response.status_code} for query: {query}")
                    return []
                    
        except Exception as e:
            logging.error(f"   Error searching Unsplash for '{query}': {e}")
            return []
    
    def _validate_image_semantically(
        self, 
        image: Dict, 
        city: str, 
        country: str, 
        category: str
    ) -> bool:
        """
        Validation sémantique obligatoire :
        L'image doit correspondre simultanément à :
        - la ville ou la région (pays accepté si ville rare)
        - le type d'activité
        - l'ambiance réelle du lieu
        """
        
        # Get image metadata
        description = (image.get('description', '') or '').lower()
        alt_description = (image.get('alt_description', '') or '').lower()
        tags = [tag.get('title', '').lower() for tag in image.get('tags', [])]
        
        # Combine all text
        all_text = f"{description} {alt_description} {' '.join(tags)}"
        
        # Check 1: Location validation
        city_lower = city.lower()
        country_lower = country.lower()
        
        location_match = False
        
        # Direct city match
        if city_lower in all_text:
            location_match = True
        # Country match (acceptable for rare cities)
        elif country_lower in all_text:
            location_match = True
        # Known location keywords
        elif city_lower in self.unsplash.location_keywords:
            keywords = self.unsplash.location_keywords[city_lower]
            if any(kw in all_text for kw in keywords):
                location_match = True
        
        if not location_match:
            logging.debug(f"   ❌ Location mismatch: {city}, {country} not in {all_text[:100]}")
            return False
        
        # Check 2: Category/Activity validation
        category_lower = category.lower()
        
        category_match = False
        
        # Direct category match
        if category_lower in all_text:
            category_match = True
        # Activity keywords match
        elif category_lower in self.unsplash.activity_keywords:
            keywords = self.unsplash.activity_keywords[category_lower]
            if any(kw in all_text for kw in keywords):
                category_match = True
        
        if not category_match:
            logging.debug(f"   ❌ Category mismatch: {category} not in {all_text[:100]}")
            return False
        
        # Check 3: Reject non-authentic images
        reject_keywords = [
            'stock photo', 'generic', 'corporate', 'business', 'office',
            'meeting', 'conference', 'presentation', 'laptop', 'computer screen'
        ]
        
        if any(reject_kw in all_text for reject_kw in reject_keywords):
            logging.debug(f"   ❌ Rejected: Contains generic/corporate keywords")
            return False
        
        # Check 4: Image quality checks
        width = image.get('width', 0)
        height = image.get('height', 0)
        
        if width < 800 or height < 600:
            logging.debug(f"   ❌ Low resolution: {width}x{height}")
            return False
        
        likes = image.get('likes', 0)
        if likes < 10:
            logging.debug(f"   ❌ Low engagement: {likes} likes")
            return False
        
        logging.debug(f"   ✅ Validated: {description[:60]}...")
        return True
    
    def _select_best_images(self, validated_images: List[Dict], category: str) -> List[Dict]:
        """
        Select up to 3 best images:
        - Photo 1: Main immersive image
        - Photo 2: Ambiance/experience
        - Photo 3: Specific detail
        """
        
        if not validated_images:
            return []
        
        if len(validated_images) <= 3:
            return validated_images
        
        # Score each image
        scored_images = []
        
        for img in validated_images:
            score = 0
            description = (img.get('description', '') or '').lower()
            alt_description = (img.get('alt_description', '') or '').lower()
            all_text = f"{description} {alt_description}"
            
            # Score based on likes (popularity)
            likes = img.get('likes', 0)
            score += min(likes / 100, 10)  # Max 10 points
            
            # Score based on description length (more descriptive = better)
            if len(description) > 50:
                score += 5
            
            # Score based on category relevance
            if category.lower() in all_text:
                score += 10
            
            # Prefer images with people for ambiance
            people_keywords = ['people', 'person', 'crowd', 'visitor', 'tourist', 'family']
            if any(kw in all_text for kw in people_keywords):
                score += 3
            
            scored_images.append((score, img))
        
        # Sort by score
        scored_images.sort(reverse=True, key=lambda x: x[0])
        
        # Select top 3 with diversity
        selected = []
        
        # Image 1: Highest scored (main)
        if scored_images:
            selected.append(scored_images[0][1])
        
        # Image 2: Different perspective (prefer with people)
        for score, img in scored_images[1:]:
            desc = (img.get('description', '') or '').lower()
            if 'people' in desc or 'person' in desc or 'crowd' in desc:
                selected.append(img)
                break
        
        if len(selected) < 2 and len(scored_images) > 1:
            selected.append(scored_images[1][1])
        
        # Image 3: Detail or different angle
        if len(scored_images) > 2:
            # Try to find an image with different characteristics
            for score, img in scored_images[2:]:
                if img not in selected:
                    selected.append(img)
                    break
        
        return selected[:3]
    
    def _format_image_url(self, image: Dict) -> str:
        """Format Unsplash image URL in HD quality"""
        
        # Get best quality URL
        urls = image.get('urls', {})
        base_url = urls.get('raw') or urls.get('full') or urls.get('regular')
        
        if not base_url:
            return ""
        
        # Add HD parameters
        hd_url = f"{base_url}?w=1200&q=85&fm=jpg&fit=crop&crop=entropy&auto=format"
        
        return hd_url
