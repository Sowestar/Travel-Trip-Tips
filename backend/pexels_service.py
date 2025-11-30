"""
Service Pexels pour recherche d'images
Alternative à Unsplash avec limite plus généreuse (200 req/h, 20k/mois gratuit)
"""
import httpx
import logging
import asyncio

logger = logging.getLogger(__name__)

class PexelsService:
    """Service de recherche d'images via Pexels API"""
    
    BASE_URL = "https://api.pexels.com/v1"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {"Authorization": api_key}  # Pexels utilise directement la clé
        
    async def search_photo(self, query: str, orientation: str = "landscape", per_page: int = 1) -> str:
        """
        Recherche une photo sur Pexels
        
        Args:
            query: Terme de recherche
            orientation: landscape, portrait ou square
            per_page: Nombre de résultats (1 par défaut, peut aller jusqu'à 80)
            
        Returns:
            URL de l'image ou None
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    headers=self.headers,
                    params={
                        "query": query,
                        "per_page": per_page,
                        "page": 1,
                        "orientation": orientation
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    photos = data.get('photos', [])
                    
                    if photos:
                        # Retourner l'URL medium quality
                        photo_url = photos[0]['src']['large']
                        logger.info(f"✅ Pexels: Found image for '{query[:40]}'")
                        return photo_url
                    else:
                        logger.warning(f"⚠️ Pexels: No results for '{query}'")
                        return None
                else:
                    logger.error(f"❌ Pexels API error: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"❌ Pexels search failed: {e}")
            return None
    
    async def search_multiple_photos(self, query: str, count: int = 12, orientation: str = "landscape") -> list:
        """
        Recherche plusieurs photos sur Pexels pour un carrousel
        
        Args:
            query: Terme de recherche
            count: Nombre d'images à récupérer (max 80)
            orientation: landscape, portrait ou square
            
        Returns:
            Liste d'URLs d'images
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    headers=self.headers,
                    params={
                        "query": query,
                        "per_page": min(count, 80),
                        "page": 1,
                        "orientation": orientation
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    photos = data.get('photos', [])
                    
                    if photos:
                        photo_urls = [
                            {
                                "url": photo['src']['large'],
                                "photographer": photo.get('photographer', 'Unknown'),
                                "id": photo.get('id', 'unknown')
                            }
                            for photo in photos
                        ]
                        logger.info(f"✅ Pexels: Found {len(photo_urls)} images for '{query[:40]}'")
                        return photo_urls
                    else:
                        logger.warning(f"⚠️ Pexels: No results for '{query}'")
                        return []
                else:
                    logger.error(f"❌ Pexels API error: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Pexels search failed: {e}")
            return []
    
    async def search_activity_image(self, activity_title: str, city: str) -> str:
        """
        Recherche une image pour une activité spécifique
        
        STRATÉGIE AMÉLIORÉE pour la pertinence :
        1. Toujours inclure la ville dans les 2 premières requêtes
        2. Extraire les mots-clés principaux de l'activité
        3. Fallback sur des images génériques de la ville seulement
        
        Args:
            activity_title: Titre de l'activité
            city: Ville
            
        Returns:
            URL de l'image ou None
        """
        # Nettoyer le titre
        clean_title = activity_title.replace("Visite de ", "").replace("Visite du ", "")
        clean_title = clean_title.replace("Visite de l'", "").replace("Visite de la ", "")
        clean_title = clean_title.replace("Balade au ", "").replace("Promenade au ", "")
        clean_title = clean_title.replace("Balade à ", "").replace("Promenade à ", "")
        clean_title = clean_title.replace("Découverte de ", "").replace("Découverte du ", "")
        clean_title = clean_title.replace("Exploration de ", "").replace("Exploration du ", "")
        clean_title = clean_title.replace("Dégustation ", "").replace("Initiation ", "")
        
        # Extraire le premier segment (avant le tiret)
        clean_title = clean_title.split("-")[0].strip()
        
        # Extraire ville ET pays pour contexte géographique
        location_parts = city.split(",")
        city_name = location_parts[0].strip()
        country_name = location_parts[1].strip() if len(location_parts) > 1 else ""
        
        # Construire le contexte géographique complet
        # Format: "Cairo Egypt" au lieu de juste "Cairo"
        location_context = f"{city_name} {country_name}".strip() if country_name else city_name
        
        # Détecter le type d'activité pour des mots-clés ULTRA-SPÉCIFIQUES
        activity_type = "landmark tourism"
        title_lower = activity_title.lower()
        
        # NATURE & PARCS
        if any(word in title_lower for word in ["parc", "jardin", "nature", "forêt", "bois", "étang"]):
            if "enfant" in title_lower or "jeux" in title_lower or "aire de jeux" in title_lower:
                activity_type = "playground park children"
            else:
                activity_type = "park garden nature trees"
        
        # ÉGLISES & LIEUX DE CULTE (TRÈS SPÉCIFIQUE)
        elif any(word in title_lower for word in ["église", "cathédrale", "basilique", "chapelle", "temple"]):
            if "moderne" in title_lower:
                activity_type = "modern church interior architecture"
            else:
                activity_type = "church cathedral interior stained glass"
        
        # MUSÉES (ULTRA-SPÉCIFIQUE PAR TYPE)
        elif "musée" in title_lower or "museum" in title_lower:
            if any(word in title_lower for word in ["musique", "music", "instrument"]):
                activity_type = "musical instruments museum exhibition"
            elif any(word in title_lower for word in ["art", "peinture", "tableau"]):
                activity_type = "art museum painting gallery"
            elif any(word in title_lower for word in ["histoire", "history"]):
                activity_type = "history museum exhibition artifacts"
            elif any(word in title_lower for word in ["science", "dinosaure", "fossile"]):
                activity_type = "dinosaur fossil museum exhibition"
            else:
                activity_type = "museum exhibition interior"
        
        # GASTRONOMIE (TRÈS SPÉCIFIQUE)
        elif any(word in title_lower for word in ["restaurant", "café", "bistro"]):
            activity_type = "restaurant food french cuisine"
        elif any(word in title_lower for word in ["pâtisserie", "pâtissier", "gâteau", "dessert"]):
            activity_type = "french pastry cake dessert bakery"
        elif any(word in title_lower for word in ["chocolat", "chocolaterie"]):
            activity_type = "chocolate factory workshop confectionery"
        elif any(word in title_lower for word in ["vin", "cave", "vigne", "dégustation"]):
            activity_type = "wine tasting cellar bottles"
        elif "dégustation" in title_lower:
            activity_type = "food tasting gastronomy"
        
        # MONUMENTS & ARCHITECTURE
        elif any(word in title_lower for word in ["château", "palais"]):
            activity_type = "castle palace architecture garden"
        elif any(word in title_lower for word in ["monument", "mémorial"]):
            activity_type = "monument memorial architecture"
        elif any(word in title_lower for word in ["vieille ville", "old town", "centre historique"]):
            activity_type = "old town historic street half-timbered"
        
        # SHOPPING & MARCHÉS (avec contexte culturel ULTRA-STRICT)
        elif any(word in title_lower for word in ["marché", "market"]):
            # Utiliser des termes culturels spécifiques selon le pays
            if "egypt" in location_context.lower() or "cairo" in city_name.lower():
                activity_type = "traditional souk bazaar Egypt spices carpet stalls"
            else:
                activity_type = "outdoor market food stalls vendors farmers"
        elif any(word in title_lower for word in ["boutique", "shopping", "centre commercial", "mall"]):
            # Identifier si c'est un mall moderne ou shopping traditionnel avec PRÉCISION MAXIMALE
            if any(word in title_lower for word in ["souk", "souq", "khan", "bazar", "bazaar"]):
                # MARCHÉS TRADITIONNELS ORIENTAUX - Mots-clés ultra-spécifiques
                # NE PAS CONFONDRE avec mall moderne !
                if "egypt" in location_context.lower() or "cairo" in city_name.lower():
                    activity_type = "traditional Egyptian souk bazaar spices textiles handmade crafts"
                elif "morocco" in location_context.lower() or "marrakech" in city_name.lower():
                    activity_type = "traditional Moroccan souk medina handicrafts leather"
                else:
                    activity_type = "traditional oriental bazaar souq market handmade"
            elif any(word in title_lower for word in ["mall", "centre commercial", "city mall", "citystars", "festival city"]):
                # CENTRES COMMERCIAUX MODERNES - Exclusion claire des souks
                activity_type = "modern shopping mall interior stores escalators"
            elif any(word in title_lower for word in ["artisan", "craft", "handmade", "traditionnel"]):
                # BOUTIQUES ARTISANALES - Produits faits main
                activity_type = "artisan craft workshop handmade traditional products"
            else:
                # Shopping général - Rue commerçante avec boutiques
                activity_type = "shopping street storefront boutiques pedestrian"
        
        # ACTIVITÉS FLUVIALES
        elif any(word in title_lower for word in ["croisière", "bateau", "cruise", "rivière"]):
            activity_type = "river cruise boat panoramic view"
        
        # STRATÉGIE DE REQUÊTES ULTRA-SPÉCIFIQUES avec contexte géographique
        # RÈGLE D'OR : Toujours essayer le titre EXACT + lieu en premier !
        # Priorité 1 : TITRE EXACT complet + Ville + Pays (le plus spécifique)
        # Priorité 2 : Titre nettoyé + Contexte géographique complet
        # Priorité 3 : Type d'activité + Contexte géographique
        # Priorité 4 : Ville + Pays + landmark (dernier recours)
        
        # Extraire le nom exact du lieu de l'activité (avant le tiret)
        exact_place_name = activity_title.split("-")[0].strip()
        
        queries = [
            f"{exact_place_name} {location_context}",     # Ex: "Khan el-Khalili Cairo Egypt" (EXACT!)
            f"{clean_title} {location_context}",          # Ex: "Khan el-Khalili Cairo Egypt" (nettoyé)
            f"{activity_type} {location_context}",        # Ex: "souq bazaar traditional Cairo Egypt"
            f"{city_name} {country_name} landmark"        # Ex: "Cairo Egypt landmark" (fallback)
        ]
        
        logger.info(f"🎨 Pexels search strategies for '{activity_title[:50]}' in {location_context}")
        
        for i, query in enumerate(queries, 1):
            logger.info(f"   Try {i}/4: '{query}'")
            result = await self.search_photo(query)
            if result:
                logger.info(f"   ✅ Found with query: '{query}'")
                return result
            await asyncio.sleep(0.3)  # Petite pause entre les requêtes
        
        logger.warning(f"❌ Pexels: No image found for '{activity_title}' after 4 attempts")
        return None
