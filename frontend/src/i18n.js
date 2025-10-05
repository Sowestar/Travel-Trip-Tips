import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Clean, properly structured translations for multilingual Premium system
const translations = {
  fr: {
    // === NAVIGATION ET INTERFACE DE BASE ===
    "login": "Se connecter",
    "logout": "Se déconnecter",
    "discover_unique_experiences": "Découvrez des expériences uniques adaptées à vos envies de voyage",
    "use_my_location": "Utiliser ma position",
    "start_my_journey": "Commencer mon voyage",
    "history": "Historique", 
    "premium": "Premium",
    "your_recent_searches": "Vos recherches récentes",
    "search_again": "Relancer la recherche",
    "use_current_location": "Utiliser la position actuelle",
    
    // === HOMEPAGE ET RECHERCHE ===
    "tagline": "Découvrez des expériences uniques adaptées à vos envies de voyage",
    "where_travel": "Où souhaitez-vous voyager ?",
    "enter_destination": "Entrez votre destination de rêve ou utilisez votre position",
    "destination_placeholder": "Ex: Paris, France ou Tokyo, Japon",
    "search_button": "Rechercher des activités",
    "preferred_transport_mode": "Mode de transport préféré",
    "interests_multiple_selection": "Centres d'intérêt (sélection multiple)",
    "searching_in_progress": "Recherche en cours...",
    "no_suggestions_found": "Aucune suggestion trouvée",
    "can_type_any_destination": "Vous pouvez taper n'importe quelle destination",
    "world_atlas": "Atlas mondial",
    
    // === NOUVELLES CLÉS MODULAIRES ===
    "app.name": "Travel Trip and Tips",
    "app.slogan": "TTT",
    "home.title": "Découvrez des expériences uniques adaptées à vos envies de voyage",
    "home.subtitle": "Où souhaitez-vous voyager ?",
    "home.search_placeholder": "Entrez votre destination de rêve ou utilisez votre position",
    "home.destination_example": "Ex: Paris, France ou Tokyo, Japon",
    "home.use_location": "Utiliser ma position",
    "home.start_journey": "Commencer mon voyage",
    "home.discover_partners": "Découvrez nos partenaires voyage",
    "home.special_offers": "Offres spéciales disponibles",
    
    "search.searching": "Recherche en cours...",
    "search.no_results": "Aucun résultat trouvé",
    
    "common.popular": "Populaire",
    "common.recommended": "Recommandé",
    
    // === TTT SYSTEM ===
    "ttt.boutique": "Boutique TTT",
    "ttt.remaining": "TTT restants", 
    "ttt.buy_credits_simple": "Acheter des crédits TTT",
    "upgrade_to_premium": "Passer à Premium",
    "inspiring_destinations": "Destinations inspirantes",
    "exclusive_tips": "Nos conseils exclusifs",
    "exclusive_tips_button": "Nos conseils exclusifs",
    "loading_exclusive_tips": "Chargement des conseils exclusifs...",
    "detailed_data_visualizations": "Visualisations de données détaillées",
    "ttt_boutique": "Boutique TTT",
    "ttt_remaining": "TTT restants",
    "buy_credits_simple": "Acheter des crédits TTT",
    "buy_credits": "Acheter des crédits",
    "tell_about_you": "Parlez-nous de vous",
    "personalize_experience": "Personnalisez votre expérience", 
    "discover_activities": "Découvrir les activités",
    "back": "Retour",
    "home": "Accueil",
    "credits": "Crédits",
    
    // === WEATHER & CLIMATE ===
    "weather": "Météo",
    "annual_climate": "Climat annuel",
    "current_conditions": "Conditions actuelles",
    "temperature": "Température",
    "temperature_celsius": "Température (°C)",
    "condition": "Condition",
    "humidity": "Humidité",
    "wind": "Vent",
    "forecast": "Prévisions",
    "best_months": "Meilleurs mois",
    "rainy_season": "Saison des pluies",
    "weather_recommendations": "Recommandations météo",
    "weather_data_unavailable": "Données météo non disponibles",
    "precipitation_mm": "Précipitations (mm)",
    "windproof_clothing": "Vêtements coupe-vent",
    "ideal_conditions_to_visit": "Conditions idéales pour visiter",
    "heavy_rainfall_period": "Période de fortes précipitations",
    "temperature_precipitation_monthly": "Températures et précipitations mois par mois",
    "annual_climate_overview": "Aperçu climatique annuel",
    
    // === WEATHER CONDITIONS ===
    "sunny": "Ensoleillé",
    "rainy": "Pluvieux", 
    "cloudy": "Nuageux",
    "partly_cloudy": "Partiellement nuageux",
    "today": "Aujourd'hui",
    "tomorrow": "Demain",
    "day_after_tomorrow": "Après-demain",
    "local_time": "Heure locale",
    
    // === COST OF LIVING ===
    "cost_of_living": "Coût de la vie",
    "cost_data_unavailable": "Données de coût de la vie non disponibles",
    "global_cost_comparison": "Comparaison globale des coûts",
    "more_expensive_than_france": "plus cher que la France",
    "less_expensive_than_france": "moins cher que la France", 
    "similar_price_france": "prix similaire à la France",
    "comparison_by_category": "Comparaison par catégorie",
    "vs_france": "vs France",
    "global": "Global",
    "restaurants": "Restaurants", 
    "housing": "Logement",
    "groceries": "Courses",
    "index": "Indice",
    
    // === CULTURAL TIPS ===
    "cultural_tips": "Conseils culturels",
    "currency": "Monnaie",
    "language": "Langue",
    "tipping": "Pourboires",
    "safety": "Sécurité",
    "good_to_know": "Bon à savoir",
    "safety_tips": "Conseils de sécurité",
    
    // === GENERIC CULTURAL TIPS ===
    "local_currency": "Monnaie locale",
    "local_language": "Langue locale",
    "learn_local_customs": "Se renseigner sur les coutumes locales",
    "observe_respect_customs": "Observer et respecter les coutumes locales",
    "be_open_respectful": "Être ouvert et respectueux des différences",
    "learn_history_culture": "Se renseigner sur l'histoire et la culture",
    "check_security_recommendations": "Vérifier les recommandations de sécurité actuelles",
    "keep_emergency_contacts": "Garder les contacts d'urgence à portée",
    "stay_vigilant_tourist_areas": "Rester vigilant dans les zones touristiques",
    "fast_paced_life": "Mode de vie rapide, les gens marchent vite",
    "direct_communication": "Style de communication direct",
    "diverse_multicultural": "Environnement diversifié et multiculturel",
    "city_never_sleeps": "Ville qui ne dort jamais, active 24h/24",
    "stay_aware_environment": "Rester conscient de son environnement, surtout la nuit",
    "use_official_transport": "Utiliser les taxis officiels ou les apps de transport",
    "emergency_911": "Numéro d'urgence : 911",
    "american_dollar_usd": "Dollar américain (USD)",
    "japanese_yen_jpy": "Yen japonais (JPY)",
    "euro_eur": "Euro (EUR)",
    "british_pound_gbp": "Livre sterling (GBP)",
    "british_pound_gbp": "Livre sterling (GBP)",
    "english_language": "Anglais", 
    "french_language": "Français",
    "spanish_language": "Espagnol",
    "german_language": "Allemand",
    "japanese_language": "Japonais",
    "nyc_tipping_advice": "18-20% dans les restaurants, 1-2$ par verre dans les bars",
    "japan_no_tipping": "Le pourboire n'est pas coutumier et peut être considéré comme impoli",
    "japan_bowing_greeting": "S'incliner en saluant les gens",
    "japan_remove_shoes": "Enlever ses chaussures en entrant dans les maisons et certains restaurants",
    "japan_no_eating_walking": "Ne pas manger ou boire en marchant",
    "japan_quiet_transport": "Garder la voix basse dans les transports publics",
    "japan_very_safe": "Le Japon est très sûr, taux de criminalité faible",
    "japan_cash_needed": "Avoir de l'argent liquide car beaucoup d'endroits n'acceptent pas les cartes",
    "japan_emergency_numbers": "Numéros d'urgence : 110 (police), 119 (pompiers/ambulance)",
    "uk_tipping_advice": "10-15% dans les restaurants si frais de service non inclus",
    "uk_queue_politely": "Faire la queue poliment et attendre son tour",
    "uk_please_thank_you": "Dire 'please' et 'thank you' fréquemment",
    "uk_pub_culture": "La culture pub est centrale dans la vie sociale",
    "uk_weather_talk": "La météo est un sujet de conversation courant",
    "uk_safe_watch_pickpockets": "Généralement sûr, attention aux pickpockets dans les zones touristiques",
    "uk_mind_the_gap": "Attention à l'écart dans le métro (Mind the gap)",
    "uk_emergency_999": "Numéro d'urgence : 999",
    
    // === TRANSPORT MODES ===
    "on_foot": "À pied",
    "bike": "Vélo",
    "car": "Voiture",
    "transport": "Transport en commun",
    "public_transport": "Transport en commun",
    
    // === PREMIUM SYSTEM ===
    "unlimited_access": "Accès illimité",
    "exclusive_features": "fonctionnalités exclusives",
    "exclusive_premium": "Exclusif Premium",
    "premium_categories": "Catégories Premium",
    "premium_categories_selected": "Catégories Premium ({count} sélectionnées)",
    "premium_advanced_search": "Recherche Avancée Premium",
    "advanced_filters_off_beaten_path": "Filtres avancés et expériences hors des sentiers battus",
    "show_only_authentic_local_experiences": "Afficher uniquement les expériences authentiques et locales",
    "algorithm_identifies_unique_activities": "Notre algorithme identifie les activités uniques, moins touristiques et plus authentiques",
    "off_beaten_path_title": "Hors des sentiers battus",
    "discover_my_activities": "Découvrir mes activités",
    "selected": "sélectionnées",
    "subcategories": "sous-catégories",
    
    // === PREMIUM FILTERS - CATÉGORIES PRINCIPALES (10 CATÉGORIES) ===
    "premium.culture_heritage": "Culture et patrimoine",
    "premium.gastronomy_drinks": "Gastronomie et boissons", 
    "premium.nature_outdoors": "Nature et plein air",
    "premium.sports_adventure": "Sport et aventure",
    "premium.relaxation_wellness": "Détente et bien-être",
    "premium.nightlife_entertainment": "Vie nocturne et divertissement", 
    "premium.family_children": "Famille et enfants",
    "premium.shopping_lifestyle": "Shopping et lifestyle",
    "premium.local_immersive": "Expériences locales et immersives",
    "premium.new_traveler_profiles": "Nouveaux profils de voyageurs",
    
    // === SOUS-CATÉGORIES PREMIUM COMPLÈTES (54 SOUS-CATÉGORIES) ===
    // Culture et patrimoine (7 sous-catégories)
    "premium.museums_exhibitions": "Musées et expositions",
    "premium.historical_monuments": "Monuments historiques",
    "premium.architecture": "Architecture", 
    "premium.art_design": "Art et design",
    "premium.local_history": "Histoire locale",
    "premium.religion_spirituality": "Religion et spiritualité",
    "premium.geek_pop_culture": "Culture geek / pop culture",
    
    // Gastronomie et boissons (6 sous-catégories)
    "premium.local_restaurants": "Restaurants locaux",
    "premium.street_food": "Street food",
    "premium.wines_vineyards": "Vins et vignobles",
    "premium.craft_beers_breweries": "Bières artisanales / brasseries",
    "premium.cooking_classes": "Cours de cuisine locale",
    "premium.traditional_markets": "Marchés traditionnels",
    
    // Nature et plein air (7 sous-catégories)
    "premium.hiking_trekking": "Randonnée / trekking",
    "premium.natural_parks": "Parcs naturels",
    "premium.beaches": "Plages",
    "premium.mountains_skiing": "Montagnes et ski",
    "premium.wildlife_safaris": "Observation de la faune / safaris",
    "premium.gardens_botanic": "Jardins et botanique",
    "premium.ecotourism": "Écotourisme",
    
    // Sport et aventure (8 sous-catégories)
    "premium.cycling_mountain_biking": "Vélo / VTT",
    "premium.surfing_water_sports": "Surf / sports nautiques",
    "premium.diving_snorkeling": "Plongée / snorkeling",
    "premium.climbing": "Escalade",
    "premium.skiing_snowboarding": "Ski / snowboard",
    "premium.kayaking_rafting": "Kayak / rafting",
    "premium.paragliding_aerial": "Parapente / activités aériennes",
    "premium.running_urban_jogging": "Course à pied / jogging urbain",
    
    // Détente et bien-être (5 sous-catégories)
    "premium.spas_thermal": "Spa et thermes",
    "premium.yoga_meditation": "Yoga et méditation",
    "premium.wellness_retreats": "Retraites bien-être",
    "premium.river_cruises": "Croisières fluviales",
    "premium.private_beaches": "Plages privées / détente bord de mer",
    
    // Vie nocturne et divertissement (5 sous-catégories)
    "premium.bars_pubs": "Bars et pubs",
    "premium.clubs_discotheques": "Clubs et discothèques",
    "premium.concerts_festivals": "Concerts et festivals",
    "premium.theater_shows": "Théâtre et spectacles",
    "premium.casinos": "Casinos",
    
    // Famille et enfants (4 sous-catégories)
    "premium.zoos_aquariums": "Zoos et aquariums",
    "premium.amusement_parks": "Parcs d'attractions",
    "premium.creative_workshops": "Ateliers créatifs pour enfants",
    "premium.playgrounds_educational": "Espaces de jeux et activités éducatives",
    
    // Shopping et lifestyle (4 sous-catégories) 
    "premium.local_boutiques": "Boutiques locales",
    "premium.shopping_centers": "Centres commerciaux",
    "premium.crafts_souvenirs": "Artisanat et souvenirs",
    "premium.luxury_fashion": "Luxe et mode",
    
    // Expériences locales et immersives (4 sous-catégories)
    "premium.traditional_villages": "Villages traditionnels",
    "premium.local_guided_tours": "Visites guidées par habitants",
    "premium.classes_workshops": "Cours (langue, artisanat, danse)",
    "premium.volunteering_solidarity": "Volontariat et tourisme solidaire",
    
    // Nouveaux profils de voyageurs (4 sous-catégories)
    "premium.digital_nomads": "Digital nomads (espaces de coworking, cafés connectés)",
    "premium.sustainable_experiences": "Expériences durables / responsables",
    "premium.photography_tours": "Voyages photographiques", 
    "premium.road_trips": "Road trips (voiture, van, moto)"
  },
  
  en: {
    // === NAVIGATION AND BASIC INTERFACE ===
    "login": "Login",
    "logout": "Logout",
    "discover_unique_experiences": "Discover unique experiences tailored to your travel desires",
    "use_my_location": "Use my location",
    "start_my_journey": "Start my journey",
    "history": "History",
    "premium": "Premium",
    "your_recent_searches": "Your recent searches",
    "search_again": "Search again",
    "use_current_location": "Use current location",
    
    // === HOMEPAGE AND SEARCH ===
    "tagline": "Discover unique experiences tailored to your travel desires",
    "where_travel": "Where would you like to travel?",
    "enter_destination": "Enter your dream destination or use your location",
    "destination_placeholder": "Ex: Paris, France or Tokyo, Japan",
    "search_button": "Search for activities",
    "preferred_transport_mode": "Preferred transport mode",
    "interests_multiple_selection": "Interests (multiple selection)",
    "searching_in_progress": "Searching...",
    "no_suggestions_found": "No suggestions found",
    "can_type_any_destination": "You can type any destination",
    "world_atlas": "World atlas",
    
    // === NEW MODULAR KEYS ===
    "app.name": "Travel Trip and Tips",
    "app.slogan": "TTT",
    "home.title": "Discover unique experiences tailored to your travel desires",
    "home.subtitle": "Where would you like to travel?",
    "home.search_placeholder": "Enter your dream destination or use your location",
    "home.destination_example": "Ex: Paris, France or Tokyo, Japan",
    "home.use_location": "Use my location",
    "home.start_journey": "Start my journey",
    "home.discover_partners": "Discover our travel partners",
    "home.special_offers": "Special offers available",
    
    "search.searching": "Searching...",
    "search.no_results": "No results found",
    
    "common.popular": "Popular",
    "common.recommended": "Recommended",
    
    // === TTT SYSTEM ===
    "ttt.boutique": "TTT Shop",
    "ttt.remaining": "TTT remaining", 
    "ttt.buy_credits_simple": "Buy TTT credits",
    "upgrade_to_premium": "Upgrade to Premium",
    "inspiring_destinations": "Inspiring destinations",
    "exclusive_tips": "Our exclusive tips",
    "exclusive_tips_button": "Our exclusive tips",
    "loading_exclusive_tips": "Loading exclusive tips...",
    "detailed_data_visualizations": "Detailed data visualizations",
    "ttt_boutique": "TTT Shop",
    "ttt_remaining": "TTT remaining",
    "buy_credits_simple": "Buy TTT credits",
    "buy_credits": "Buy credits", 
    "tell_about_you": "Tell us about you",
    "personalize_experience": "Personalize your experience",
    "discover_activities": "Discover activities",
    "back": "Back",
    "home": "Home", 
    "credits": "Credits",
    
    // === WEATHER & CLIMATE ===
    "weather": "Weather",
    "annual_climate": "Annual Climate",
    "current_conditions": "Current Conditions",
    "temperature": "Temperature",
    "temperature_celsius": "Temperature (°C)",
    "condition": "Condition",
    "humidity": "Humidity",
    "wind": "Wind",
    "forecast": "Forecast",
    "best_months": "Best Months",
    "rainy_season": "Rainy Season",
    "weather_recommendations": "Weather Recommendations",
    "weather_data_unavailable": "Weather data unavailable",
    "precipitation_mm": "Precipitation (mm)",
    "windproof_clothing": "Windproof clothing",
    "ideal_conditions_to_visit": "Ideal conditions to visit",
    "heavy_rainfall_period": "Heavy rainfall period",
    "temperature_precipitation_monthly": "Monthly temperature and precipitation",
    "annual_climate_overview": "Annual climate overview",
    
    // === WEATHER CONDITIONS ===
    "sunny": "Sunny",
    "rainy": "Rainy", 
    "cloudy": "Cloudy",
    "partly_cloudy": "Partly Cloudy",
    "today": "Today",
    "tomorrow": "Tomorrow",
    "day_after_tomorrow": "Day after tomorrow",
    "local_time": "Local time",
    
    // === COST OF LIVING ===
    "cost_of_living": "Cost of Living",
    "cost_data_unavailable": "Cost of living data unavailable",
    "global_cost_comparison": "Global cost comparison",
    "more_expensive_than_france": "more expensive than France",
    "less_expensive_than_france": "less expensive than France", 
    "similar_price_france": "similar price to France",
    "comparison_by_category": "Comparison by category",
    "vs_france": "vs France",
    "global": "Global",
    "restaurants": "Restaurants", 
    "housing": "Housing",
    "groceries": "Groceries",
    "index": "Index",
    
    // === CULTURAL TIPS ===
    "cultural_tips": "Cultural Tips",
    "currency": "Currency",
    "language": "Language",
    "tipping": "Tipping",
    "safety": "Safety",
    "good_to_know": "Good to Know",
    "safety_tips": "Safety Tips",
    
    // === GENERIC CULTURAL TIPS ===
    "local_currency": "Local currency",
    "local_language": "Local language",
    "learn_local_customs": "Learn about local customs",
    "observe_respect_customs": "Observe and respect local customs",
    "be_open_respectful": "Be open and respectful of differences",
    "learn_history_culture": "Learn about history and culture",
    "check_security_recommendations": "Check current security recommendations",
    "keep_emergency_contacts": "Keep emergency contacts handy",
    "stay_vigilant_tourist_areas": "Stay vigilant in tourist areas",
    "fast_paced_life": "Fast-paced lifestyle, people walk quickly",
    "direct_communication": "Direct communication style",
    "diverse_multicultural": "Diverse and multicultural environment",
    "city_never_sleeps": "The city never sleeps, active 24/7",
    "stay_aware_environment": "Stay aware of your surroundings, especially at night",
    "use_official_transport": "Use official taxis or rideshare apps",
    "emergency_911": "Emergency number: 911",
    "american_dollar_usd": "American Dollar (USD)",
    "japanese_yen_jpy": "Japanese Yen (JPY)",
    "euro_eur": "Euro (EUR)",
    "british_pound_gbp": "British Pound (GBP)",
    "british_pound_gbp": "British Pound (GBP)",
    "english_language": "English", 
    "french_language": "French",
    "spanish_language": "Spanish",
    "german_language": "German",
    "japanese_language": "Japanese",
    "nyc_tipping_advice": "18-20% in restaurants, 1-2$ per drink in bars",
    "japan_no_tipping": "Tipping is not customary and may be considered rude",
    "japan_bowing_greeting": "Bow when greeting people",
    "japan_remove_shoes": "Remove shoes when entering homes and some restaurants",
    "japan_no_eating_walking": "Don't eat or drink while walking",
    "japan_quiet_transport": "Keep your voice low on public transport",
    "japan_very_safe": "Japan is very safe with low crime rate",
    "japan_cash_needed": "Have cash as many places don't accept cards",
    "japan_emergency_numbers": "Emergency numbers: 110 (police), 119 (fire/ambulance)",
    "uk_tipping_advice": "10-15% in restaurants if service charge not included",
    "uk_queue_politely": "Queue politely and wait your turn",
    "uk_please_thank_you": "Say 'please' and 'thank you' frequently",
    "uk_pub_culture": "Pub culture is central to social life",
    "uk_weather_talk": "Weather is a common conversation topic",
    "uk_safe_watch_pickpockets": "Generally safe, watch for pickpockets in tourist areas",
    "uk_mind_the_gap": "Mind the gap in the underground",
    "uk_emergency_999": "Emergency number: 999",
    
    // === TRANSPORT MODES ===
    "on_foot": "On foot",
    "bike": "Bike",
    "car": "Car",
    "transport": "Public transport",
    "public_transport": "Public transport",
    
    // === PREMIUM SYSTEM ===
    "unlimited_access": "Unlimited access",
    "exclusive_features": "exclusive features",
    "exclusive_premium": "Exclusive Premium",
    "premium_categories": "Premium Categories",
    "premium_categories_selected": "Premium Categories ({count} selected)",
    "premium_advanced_search": "Premium Advanced Search",
    "advanced_filters_off_beaten_path": "Advanced filters and off-the-beaten-path experiences",
    "show_only_authentic_local_experiences": "Show only authentic and local experiences",
    "algorithm_identifies_unique_activities": "Our algorithm identifies unique, less touristy and more authentic activities",
    "off_beaten_path_title": "Off the beaten path",
    "discover_my_activities": "Discover my activities",
    "selected": "selected",
    "subcategories": "subcategories",
    
    // === PREMIUM FILTERS - MAIN CATEGORIES (10 CATEGORIES) ===
    "premium.culture_heritage": "Culture & Heritage",
    "premium.gastronomy_drinks": "Gastronomy & Drinks", 
    "premium.nature_outdoors": "Nature & Outdoors",
    "premium.sports_adventure": "Sports & Adventure",
    "premium.relaxation_wellness": "Relaxation & Wellness",
    "premium.nightlife_entertainment": "Nightlife & Entertainment", 
    "premium.family_children": "Family & Children",
    "premium.shopping_lifestyle": "Shopping & Lifestyle",
    "premium.local_immersive": "Local & Immersive Experiences",
    "premium.new_traveler_profiles": "New Traveler Profiles",
    
    // === COMPLETE PREMIUM SUBCATEGORIES (54 SUBCATEGORIES) ===
    // Culture & Heritage (7 subcategories)
    "premium.museums_exhibitions": "Museums & exhibitions",
    "premium.historical_monuments": "Historical monuments",
    "premium.architecture": "Architecture", 
    "premium.art_design": "Art & design",
    "premium.local_history": "Local history",
    "premium.religion_spirituality": "Religion & spirituality",
    "premium.geek_pop_culture": "Geek / pop culture",
    
    // Gastronomy & Drinks (6 subcategories)
    "premium.local_restaurants": "Local restaurants",
    "premium.street_food": "Street food",
    "premium.wines_vineyards": "Wines & vineyards",
    "premium.craft_beers_breweries": "Craft beers / breweries",
    "premium.cooking_classes": "Local cooking classes",
    "premium.traditional_markets": "Traditional markets",
    
    // Nature & Outdoors (7 subcategories)
    "premium.hiking_trekking": "Hiking / trekking",
    "premium.natural_parks": "Natural parks",
    "premium.beaches": "Beaches",
    "premium.mountains_skiing": "Mountains & skiing",
    "premium.wildlife_safaris": "Wildlife observation / safaris",
    "premium.gardens_botanic": "Gardens & botanical",
    "premium.ecotourism": "Ecotourism",
    
    // Sports & Adventure (8 subcategories)
    "premium.cycling_mountain_biking": "Cycling / mountain biking",
    "premium.surfing_water_sports": "Surfing / water sports",
    "premium.diving_snorkeling": "Diving / snorkeling",
    "premium.climbing": "Climbing",
    "premium.skiing_snowboarding": "Skiing / snowboarding",
    "premium.kayaking_rafting": "Kayaking / rafting",
    "premium.paragliding_aerial": "Paragliding / aerial activities",
    "premium.running_urban_jogging": "Running / urban jogging",
    
    // Relaxation & Wellness (5 subcategories)
    "premium.spas_thermal": "Spas & thermal baths",
    "premium.yoga_meditation": "Yoga & meditation",
    "premium.wellness_retreats": "Wellness retreats",
    "premium.river_cruises": "River cruises",
    "premium.private_beaches": "Private beaches / seaside relaxation",
    
    // Nightlife & Entertainment (5 subcategories)
    "premium.bars_pubs": "Bars & pubs",
    "premium.clubs_discotheques": "Clubs & nightclubs",
    "premium.concerts_festivals": "Concerts & festivals",
    "premium.theater_shows": "Theater & shows",
    "premium.casinos": "Casinos",
    
    // Family & Children (4 subcategories)
    "premium.zoos_aquariums": "Zoos & aquariums",
    "premium.amusement_parks": "Amusement parks",
    "premium.creative_workshops": "Creative workshops for kids",
    "premium.playgrounds_educational": "Playgrounds & educational activities",
    
    // Shopping & Lifestyle (4 subcategories) 
    "premium.local_boutiques": "Local boutiques",
    "premium.shopping_centers": "Shopping centers",
    "premium.crafts_souvenirs": "Crafts & souvenirs",
    "premium.luxury_fashion": "Luxury & fashion",
    
    // Local & Immersive Experiences (4 subcategories)
    "premium.traditional_villages": "Traditional villages",
    "premium.local_guided_tours": "Local guided tours",
    "premium.classes_workshops": "Classes (language, crafts, dance)",
    "premium.volunteering_solidarity": "Volunteering & solidarity tourism",
    
    // New Traveler Profiles (4 subcategories)
    "premium.digital_nomads": "Digital nomads (coworking spaces, connected cafes)",
    "premium.sustainable_experiences": "Sustainable / responsible experiences",
    "premium.photography_tours": "Photography tours", 
    "premium.road_trips": "Road trips (car, van, motorcycle)"
  },
  
  es: {
    // === NAVEGACIÓN E INTERFAZ BÁSICA ===
    "login": "Iniciar sesión",
    "logout": "Cerrar sesión",
    "discover_unique_experiences": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
    "use_my_location": "Usar mi ubicación",
    "start_my_journey": "Comenzar mi viaje",
    "history": "Historial",
    "premium": "Premium",
    "your_recent_searches": "Tus búsquedas recientes",
    "search_again": "Buscar de nuevo",
    "use_current_location": "Usar ubicación actual",
    
    // === PÁGINA DE INICIO Y BÚSQUEDA ===
    "tagline": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
    "where_travel": "¿Dónde te gustaría viajar?",
    "enter_destination": "Ingresa tu destino soñado o usa tu ubicación",
    "destination_placeholder": "Ej: París, Francia o Tokio, Japón",
    "search_button": "Buscar actividades",
    "preferred_transport_mode": "Modo de transporte preferido",
    "interests_multiple_selection": "Intereses (selección múltiple)",
    "searching_in_progress": "Buscando...",
    "no_suggestions_found": "No se encontraron sugerencias",
    "can_type_any_destination": "Puedes escribir cualquier destino",
    "world_atlas": "Atlas mundial",
    
    // === NUEVAS CLAVES MODULARES ===
    "app.name": "Travel Trip and Tips",
    "app.slogan": "TTT",
    "home.title": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
    "home.subtitle": "¿Dónde te gustaría viajar?",
    "home.search_placeholder": "Ingresa tu destino soñado o usa tu ubicación",
    "home.destination_example": "Ej: París, Francia o Tokio, Japón",
    "home.use_location": "Usar mi ubicación",
    "home.start_journey": "Comenzar mi viaje",
    "home.discover_partners": "Descubre nuestros socios de viaje",
    "home.special_offers": "Ofertas especiales disponibles",
    
    "search.searching": "Buscando...",
    "search.no_results": "No se encontraron resultados",
    
    "common.popular": "Popular",
    "common.recommended": "Recomendado",
    
    // === SISTEMA TTT ===
    "ttt.boutique": "Tienda TTT",
    "ttt.remaining": "TTT restantes", 
    "ttt.buy_credits_simple": "Comprar créditos TTT",
    "upgrade_to_premium": "Actualizar a Premium",
    "inspiring_destinations": "Destinos inspiradores",
    "exclusive_tips": "Nuestros consejos exclusivos",
    "exclusive_tips_button": "Nuestros consejos exclusivos",
    "loading_exclusive_tips": "Cargando consejos exclusivos...",
    "detailed_data_visualizations": "Visualizaciones de datos detalladas",
    "ttt_boutique": "Tienda TTT",
    "ttt_remaining": "TTT restantes",
    "buy_credits_simple": "Comprar créditos TTT",
    "buy_credits": "Comprar créditos",
    "tell_about_you": "Cuéntanos sobre ti", 
    "personalize_experience": "Personaliza tu experiencia",
    "discover_activities": "Descubrir actividades",
    "back": "Atrás",
    "home": "Inicio",
    "credits": "Créditos",
    
    // === WEATHER & CLIMATE ===
    "weather": "Tiempo",
    "annual_climate": "Clima Anual",
    "current_conditions": "Condiciones Actuales",
    "temperature": "Temperatura",
    "temperature_celsius": "Temperatura (°C)",
    "condition": "Condición",
    "humidity": "Humedad",
    "wind": "Viento",
    "forecast": "Pronóstico",
    "best_months": "Mejores Meses",
    "rainy_season": "Temporada de Lluvias",
    "weather_recommendations": "Recomendaciones Meteorológicas",
    "weather_data_unavailable": "Datos meteorológicos no disponibles",
    "precipitation_mm": "Precipitación (mm)",
    "windproof_clothing": "Ropa cortavientos",
    "ideal_conditions_to_visit": "Condiciones ideales para visitar",
    "heavy_rainfall_period": "Período de fuertes precipitaciones",
    "temperature_precipitation_monthly": "Temperatura y precipitación mensual",
    "annual_climate_overview": "Resumen climático anual",
    
    // === WEATHER CONDITIONS ===
    "sunny": "Soleado",
    "rainy": "Lluvioso", 
    "cloudy": "Nublado",
    "partly_cloudy": "Parcialmente Nublado",
    "today": "Hoy",
    "tomorrow": "Mañana",
    "day_after_tomorrow": "Pasado mañana",
    "local_time": "Hora local",
    
    // === COST OF LIVING ===
    "cost_of_living": "Costo de Vida",
    "cost_data_unavailable": "Datos del costo de vida no disponibles",
    "global_cost_comparison": "Comparación global de costos",
    "more_expensive_than_france": "más caro que Francia",
    "less_expensive_than_france": "menos caro que Francia", 
    "similar_price_france": "precio similar a Francia",
    "comparison_by_category": "Comparación por categoría",
    "vs_france": "vs Francia",
    "global": "Global",
    "restaurants": "Restaurantes", 
    "housing": "Vivienda",
    "groceries": "Comestibles",
    "index": "Índice",
    
    // === CULTURAL TIPS ===
    "cultural_tips": "Consejos Culturales",
    "currency": "Moneda",
    "language": "Idioma",
    "tipping": "Propinas",
    "safety": "Seguridad",
    "good_to_know": "Bueno Saber",
    "safety_tips": "Consejos de Seguridad",
    
    // === GENERIC CULTURAL TIPS ===
    "local_currency": "Moneda local",
    "local_language": "Idioma local",
    "learn_local_customs": "Informarse sobre las costumbres locales",
    "observe_respect_customs": "Observar y respetar las costumbres locales",
    "be_open_respectful": "Ser abierto y respetuoso con las diferencias",
    "learn_history_culture": "Informarse sobre la historia y la cultura",
    "check_security_recommendations": "Verificar las recomendaciones de seguridad actuales",
    "keep_emergency_contacts": "Mantener contactos de emergencia a mano",
    "stay_vigilant_tourist_areas": "Mantenerse vigilante en áreas turísticas",
    "fast_paced_life": "Estilo de vida acelerado, la gente camina rápido",
    "direct_communication": "Estilo de comunicación directo",
    "diverse_multicultural": "Ambiente diverso y multicultural",
    "city_never_sleeps": "Ciudad que nunca duerme, activa las 24 horas",
    "stay_aware_environment": "Mantenerse consciente del entorno, especialmente por la noche",
    "use_official_transport": "Usar taxis oficiales o aplicaciones de transporte",
    "emergency_911": "Número de emergencia: 911",
    "american_dollar_usd": "Dólar americano (USD)",
    "japanese_yen_jpy": "Yen japonés (JPY)",
    "euro_eur": "Euro (EUR)",
    "british_pound_gbp": "Libra esterlina (GBP)",
    "british_pound_gbp": "Libra esterlina (GBP)",
    "english_language": "Inglés", 
    "french_language": "Francés",
    "spanish_language": "Español",
    "german_language": "Alemán",
    "japanese_language": "Japonés",
    "nyc_tipping_advice": "18-20% en restaurantes, 1-2$ por bebida en bares",
    "japan_no_tipping": "Las propinas no son habituales y pueden considerarse groseras",
    "japan_bowing_greeting": "Inclinarse al saludar a las personas",
    "japan_remove_shoes": "Quitarse los zapatos al entrar en casas y algunos restaurantes",
    "japan_no_eating_walking": "No comer ni beber mientras camina",
    "japan_quiet_transport": "Mantener la voz baja en el transporte público",
    "japan_very_safe": "Japón es muy seguro con baja tasa de criminalidad",
    "japan_cash_needed": "Tener efectivo ya que muchos lugares no aceptan tarjetas",
    "japan_emergency_numbers": "Números de emergencia: 110 (policía), 119 (bomberos/ambulancia)",
    "uk_tipping_advice": "10-15% en restaurantes si no se incluye cargo por servicio",
    "uk_queue_politely": "Hacer cola educadamente y esperar su turno",
    "uk_please_thank_you": "Decir 'please' y 'thank you' frecuentemente",
    "uk_pub_culture": "La cultura de pub es central en la vida social",
    "uk_weather_talk": "El clima es un tema de conversación común",
    "uk_safe_watch_pickpockets": "Generalmente seguro, cuidado con carteristas en zonas turísticas",
    "uk_mind_the_gap": "Cuidado con el hueco en el metro",
    "uk_emergency_999": "Número de emergencia: 999",
    
    // === MODOS DE TRANSPORTE ===
    "on_foot": "A pie",
    "bike": "Bicicleta",
    "car": "Coche",
    "transport": "Transporte público",
    "public_transport": "Transporte público",
    
    // === SISTEMA PREMIUM ===
    "unlimited_access": "Acceso ilimitado",
    "exclusive_features": "características exclusivas",
    "exclusive_premium": "Premium Exclusivo",
    "premium_categories": "Categorías Premium",
    "premium_categories_selected": "Categorías Premium ({count} seleccionadas)",
    "premium_advanced_search": "Búsqueda Avanzada Premium",
    "advanced_filters_off_beaten_path": "Filtros avanzados y experiencias fuera de lo común",
    "show_only_authentic_local_experiences": "Mostrar solo experiencias auténticas y locales",
    "algorithm_identifies_unique_activities": "Nuestro algoritmo identifica actividades únicas, menos turísticas y más auténticas",
    "off_beaten_path_title": "Fuera de lo común",
    "discover_my_activities": "Descubrir mis actividades",
    "selected": "seleccionadas",
    "subcategories": "subcategorías",
    
    // === FILTROS PREMIUM - CATEGORÍAS PRINCIPALES (10 CATEGORÍAS) ===
    "premium.culture_heritage": "Cultura y patrimonio",
    "premium.gastronomy_drinks": "Gastronomía y bebidas", 
    "premium.nature_outdoors": "Naturaleza y aire libre",
    "premium.sports_adventure": "Deportes y aventura",
    "premium.relaxation_wellness": "Relajación y bienestar",
    "premium.nightlife_entertainment": "Vida nocturna y entretenimiento", 
    "premium.family_children": "Familia y niños",
    "premium.shopping_lifestyle": "Compras y estilo de vida",
    "premium.local_immersive": "Experiencias locales e inmersivas",
    "premium.new_traveler_profiles": "Nuevos perfiles de viajero",
    
    // === SUBCATEGORÍAS PREMIUM COMPLETAS (54 SUBCATEGORÍAS) ===
    // Cultura y patrimonio (7 subcategorías)
    "premium.museums_exhibitions": "Museos y exposiciones",
    "premium.historical_monuments": "Monumentos históricos",
    "premium.architecture": "Arquitectura", 
    "premium.art_design": "Arte y diseño",
    "premium.local_history": "Historia local",
    "premium.religion_spirituality": "Religión y espiritualidad",
    "premium.geek_pop_culture": "Cultura geek / pop",
    
    // Gastronomía y bebidas (6 subcategorías)
    "premium.local_restaurants": "Restaurantes locales",
    "premium.street_food": "Comida callejera",
    "premium.wines_vineyards": "Vinos y viñedos",
    "premium.craft_beers_breweries": "Cervezas artesanales / cervecerías",
    "premium.cooking_classes": "Clases de cocina local",
    "premium.traditional_markets": "Mercados tradicionales",
    
    // Naturaleza y aire libre (7 subcategorías)
    "premium.hiking_trekking": "Senderismo / trekking",
    "premium.natural_parks": "Parques naturales",
    "premium.beaches": "Playas",
    "premium.mountains_skiing": "Montañas y esquí",
    "premium.wildlife_safaris": "Observación de fauna / safaris",
    "premium.gardens_botanic": "Jardines y botánica",
    "premium.ecotourism": "Ecoturismo",
    
    // Deportes y aventura (8 subcategorías)
    "premium.cycling_mountain_biking": "Ciclismo / mountain bike",
    "premium.surfing_water_sports": "Surf / deportes acuáticos",
    "premium.diving_snorkeling": "Buceo / snorkel",
    "premium.climbing": "Escalada",
    "premium.skiing_snowboarding": "Esquí / snowboard",
    "premium.kayaking_rafting": "Kayak / rafting",
    "premium.paragliding_aerial": "Parapente / actividades aéreas",
    "premium.running_urban_jogging": "Correr / jogging urbano",
    
    // Relajación y bienestar (5 subcategorías)
    "premium.spas_thermal": "Spas y termas",
    "premium.yoga_meditation": "Yoga y meditación",
    "premium.wellness_retreats": "Retiros de bienestar",
    "premium.river_cruises": "Cruceros fluviales",
    "premium.private_beaches": "Playas privadas / relajación costera",
    
    // Vida nocturna y entretenimiento (5 subcategorías)
    "premium.bars_pubs": "Bares y pubs",
    "premium.clubs_discotheques": "Clubes y discotecas",
    "premium.concerts_festivals": "Conciertos y festivales",
    "premium.theater_shows": "Teatro y espectáculos",
    "premium.casinos": "Casinos",
    
    // Familia y niños (4 subcategorías)
    "premium.zoos_aquariums": "Zoológicos y acuarios",
    "premium.amusement_parks": "Parques de atracciones",
    "premium.creative_workshops": "Talleres creativos para niños",
    "premium.playgrounds_educational": "Parques infantiles y actividades educativas",
    
    // Compras y estilo de vida (4 subcategorías) 
    "premium.local_boutiques": "Boutiques locales",
    "premium.shopping_centers": "Centros comerciales",
    "premium.crafts_souvenirs": "Artesanías y recuerdos",
    "premium.luxury_fashion": "Lujo y moda",
    
    // Experiencias locales e inmersivas (4 subcategorías)
    "premium.traditional_villages": "Pueblos tradicionales",
    "premium.local_guided_tours": "Tours guiados locales",
    "premium.classes_workshops": "Clases (idioma, artesanía, danza)",
    "premium.volunteering_solidarity": "Voluntariado y turismo solidario",
    
    // Nuevos perfiles de viajero (4 subcategorías)
    "premium.digital_nomads": "Nómadas digitales (espacios de coworking, cafés conectados)",
    "premium.sustainable_experiences": "Experiencias sostenibles / responsables",
    "premium.photography_tours": "Tours fotográficos", 
    "premium.road_trips": "Viajes por carretera (coche, furgoneta, moto)"
  },
  
  de: {
    // === NAVIGATION UND GRUNDLEGENDE BENUTZEROBERFLÄCHE ===
    "login": "Anmelden",
    "logout": "Abmelden",
    "discover_unique_experiences": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
    "use_my_location": "Meinen Standort verwenden",
    "start_my_journey": "Meine Reise beginnen",
    "history": "Verlauf",
    "premium": "Premium",
    "your_recent_searches": "Ihre letzten Suchen",
    "search_again": "Erneut suchen",
    "use_current_location": "Aktuellen Standort verwenden",
    
    // === STARTSEITE UND SUCHE ===
    "tagline": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
    "where_travel": "Wohin möchten Sie reisen?",
    "enter_destination": "Geben Sie Ihr Traumziel ein oder verwenden Sie Ihren Standort",
    "destination_placeholder": "Z.B.: Paris, Frankreich oder Tokio, Japan",
    "search_button": "Aktivitäten suchen",
    "preferred_transport_mode": "Bevorzugtes Transportmittel",
    "interests_multiple_selection": "Interessen (Mehrfachauswahl)",
    "searching_in_progress": "Suche läuft...",
    "no_suggestions_found": "Keine Vorschläge gefunden",
    "can_type_any_destination": "Sie können jedes Ziel eingeben",
    "world_atlas": "Weltatlas",
    
    // === NEUE MODULARE SCHLÜSSEL ===
    "app.name": "Travel Trip and Tips",
    "app.slogan": "TTT",
    "home.title": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
    "home.subtitle": "Wohin möchten Sie reisen?",
    "home.search_placeholder": "Geben Sie Ihr Traumziel ein oder verwenden Sie Ihren Standort",
    "home.destination_example": "Z.B.: Paris, Frankreich oder Tokio, Japan",
    "home.use_location": "Meinen Standort verwenden",
    "home.start_journey": "Meine Reise beginnen",
    "home.discover_partners": "Entdecken Sie unsere Reisepartner",
    "home.special_offers": "Sonderangebote verfügbar",
    
    "search.searching": "Suche läuft...",
    "search.no_results": "Keine Ergebnisse gefunden",
    
    "common.popular": "Beliebt",
    "common.recommended": "Empfohlen",
    
    // === TTT SYSTEM ===
    "ttt.boutique": "TTT-Shop",
    "ttt.remaining": "Verbleibende TTT", 
    "ttt.buy_credits_simple": "TTT-Credits kaufen",
    "upgrade_to_premium": "Auf Premium upgraden",
    "inspiring_destinations": "Inspirierende Reiseziele",
    "exclusive_tips": "Unsere exklusiven Tipps",
    "exclusive_tips_button": "Unsere exklusiven Tipps",
    "loading_exclusive_tips": "Exklusive Tipps werden geladen...",
    "detailed_data_visualizations": "Detaillierte Datenvisualisierungen",
    "ttt_boutique": "TTT-Shop",
    "ttt_remaining": "Verbleibende TTT",
    "buy_credits_simple": "TTT-Credits kaufen",
    
    // === WEATHER & CLIMATE ===
    "weather": "Wetter",
    "annual_climate": "Jährliches Klima",
    "current_conditions": "Aktuelle Bedingungen",
    "temperature": "Temperatur",
    "temperature_celsius": "Temperatur (°C)",
    "condition": "Zustand",
    "humidity": "Feuchtigkeit",
    "wind": "Wind",
    "forecast": "Vorhersage",
    "best_months": "Beste Monate",
    "rainy_season": "Regenzeit",
    "weather_recommendations": "Wetterempfehlungen",
    "weather_data_unavailable": "Wetterdaten nicht verfügbar",
    "precipitation_mm": "Niederschlag (mm)",
    "windproof_clothing": "Winddichte Kleidung",
    "ideal_conditions_to_visit": "Ideale Bedingungen zum Besuchen",
    "heavy_rainfall_period": "Starkregenzeit",
    "temperature_precipitation_monthly": "Monatliche Temperatur und Niederschlag",
    "annual_climate_overview": "Jährlicher Klimaüberblick",
    
    // === WEATHER CONDITIONS ===
    "sunny": "Sonnig",
    "rainy": "Regnerisch", 
    "cloudy": "Bewölkt",
    "partly_cloudy": "Teilweise Bewölkt",
    "today": "Heute",
    "tomorrow": "Morgen",
    "day_after_tomorrow": "Übermorgen",
    "local_time": "Ortszeit",
    
    // === COST OF LIVING ===
    "cost_of_living": "Lebenshaltungskosten",
    "cost_data_unavailable": "Lebenshaltungskosten-Daten nicht verfügbar",
    "global_cost_comparison": "Globaler Kostenvergleich",
    "more_expensive_than_france": "teurer als Frankreich",
    "less_expensive_than_france": "billiger als Frankreich", 
    "similar_price_france": "ähnlicher Preis wie Frankreich",
    "comparison_by_category": "Vergleich nach Kategorie",
    "vs_france": "vs Frankreich",
    "global": "Global",
    "restaurants": "Restaurants", 
    "housing": "Wohnen",
    "groceries": "Lebensmittel",
    "index": "Index",
    
    // === CULTURAL TIPS ===
    "cultural_tips": "Kulturelle Tipps",
    "currency": "Währung",
    "language": "Sprache",
    "tipping": "Trinkgeld",
    "safety": "Sicherheit",
    "good_to_know": "Gut zu Wissen",
    "safety_tips": "Sicherheitstipps",
    
    // === GENERIC CULTURAL TIPS ===
    "local_currency": "Lokale Währung",
    "local_language": "Lokale Sprache",
    "learn_local_customs": "Über lokale Bräuche informieren",
    "observe_respect_customs": "Lokale Bräuche beobachten und respektieren",
    "be_open_respectful": "Offen und respektvoll gegenüber Unterschieden sein",
    "learn_history_culture": "Über Geschichte und Kultur informieren",
    "check_security_recommendations": "Aktuelle Sicherheitsempfehlungen prüfen",
    "keep_emergency_contacts": "Notfallkontakte griffbereit halten",
    "stay_vigilant_tourist_areas": "In Touristengebieten wachsam bleiben",
    "fast_paced_life": "Schnelles Leben, Menschen gehen schnell",
    "direct_communication": "Direkter Kommunikationsstil",
    "diverse_multicultural": "Vielfältige und multikulturelle Umgebung",
    "city_never_sleeps": "Stadt, die niemals schläft, 24/7 aktiv",
    "stay_aware_environment": "Aufmerksam bleiben, besonders nachts",
    "use_official_transport": "Offizielle Taxis oder Transport-Apps nutzen",
    "emergency_911": "Notrufnummer: 911",
    "american_dollar_usd": "Amerikanischer Dollar (USD)",
    "japanese_yen_jpy": "Japanischer Yen (JPY)",
    "euro_eur": "Euro (EUR)",
    "british_pound_gbp": "Britisches Pfund (GBP)",
    "british_pound_gbp": "Britisches Pfund (GBP)",
    "english_language": "Englisch", 
    "french_language": "Französisch",
    "spanish_language": "Spanisch",
    "german_language": "Deutsch",
    "japanese_language": "Japanisch",
    "nyc_tipping_advice": "18-20% in Restaurants, 1-2$ pro Getränk in Bars",
    "japan_no_tipping": "Trinkgeld ist nicht üblich und kann als unhöflich empfunden werden",
    "japan_bowing_greeting": "Sich beim Begrüßen verneigen",
    "japan_remove_shoes": "Schuhe ausziehen beim Betreten von Häusern und einigen Restaurants",
    "japan_no_eating_walking": "Nicht beim Gehen essen oder trinken",
    "japan_quiet_transport": "Stimme niedrig halten in öffentlichen Verkehrsmitteln",
    "japan_very_safe": "Japan ist sehr sicher mit niedriger Kriminalitätsrate",
    "japan_cash_needed": "Bargeld dabei haben, da viele Orte keine Karten akzeptieren",
    "japan_emergency_numbers": "Notrufnummern: 110 (Polizei), 119 (Feuerwehr/Rettung)",
    "uk_tipping_advice": "10-15% in Restaurants wenn keine Servicegebühr enthalten",
    "uk_queue_politely": "Höflich anstehen und auf die Reihe warten",
    "uk_please_thank_you": "Häufig 'please' und 'thank you' sagen",
    "uk_pub_culture": "Pub-Kultur ist zentral im sozialen Leben",
    "uk_weather_talk": "Das Wetter ist ein häufiges Gesprächsthema",
    "uk_safe_watch_pickpockets": "Allgemein sicher, auf Taschendiebe in Touristengebieten achten",
    "uk_mind_the_gap": "Auf die Lücke in der U-Bahn achten",
    "uk_emergency_999": "Notrufnummer: 999",
    
    // === TRANSPORTMODI ===
    "on_foot": "Zu Fuß",
    "bike": "Fahrrad",
    "car": "Auto",
    "transport": "Öffentliche Verkehrsmittel",
    "public_transport": "Öffentliche Verkehrsmittel",
    
    // === PREMIUM SYSTEM ===
    "unlimited_access": "Unbegrenzter Zugang",
    "exclusive_features": "exklusive Funktionen",
    "exclusive_premium": "Exklusives Premium",
    "premium_categories": "Premium-Kategorien",
    "premium_categories_selected": "Premium-Kategorien ({count} ausgewählt)",
    "premium_advanced_search": "Premium Erweiterte Suche",
    "advanced_filters_off_beaten_path": "Erweiterte Filter und abseits der Touristenpfade",
    "show_only_authentic_local_experiences": "Nur authentische und lokale Erlebnisse anzeigen",
    "algorithm_identifies_unique_activities": "Unser Algorithmus identifiziert einzigartige, weniger touristische und authentischere Aktivitäten",
    "off_beaten_path_title": "Abseits der Touristenpfade",
    "discover_my_activities": "Meine Aktivitäten entdecken",
    "selected": "ausgewählt",
    "subcategories": "Unterkategorien",
    
    // === PREMIUM FILTER - HAUPTKATEGORIEN (10 KATEGORIEN) ===
    "premium.culture_heritage": "Kultur & Erbe",
    "premium.gastronomy_drinks": "Gastronomie & Getränke", 
    "premium.nature_outdoors": "Natur & Outdoor",
    "premium.sports_adventure": "Sport & Abenteuer",
    "premium.relaxation_wellness": "Entspannung & Wellness",
    "premium.nightlife_entertainment": "Nachtleben & Unterhaltung", 
    "premium.family_children": "Familie & Kinder",
    "premium.shopping_lifestyle": "Shopping & Lifestyle",
    "premium.local_immersive": "Lokale & immersive Erfahrungen",
    "premium.new_traveler_profiles": "Neue Reiseprofile",
    
    // === VOLLSTÄNDIGE PREMIUM UNTERKATEGORIEN (54 UNTERKATEGORIEN) ===
    // Kultur & Erbe (7 Unterkategorien)
    "premium.museums_exhibitions": "Museen & Ausstellungen",
    "premium.historical_monuments": "Historische Denkmäler",
    "premium.architecture": "Architektur", 
    "premium.art_design": "Kunst & Design",
    "premium.local_history": "Lokale Geschichte",
    "premium.religion_spirituality": "Religion & Spiritualität",
    "premium.geek_pop_culture": "Geek / Pop-Kultur",
    
    // Gastronomie & Getränke (6 Unterkategorien)
    "premium.local_restaurants": "Lokale Restaurants",
    "premium.street_food": "Street Food",
    "premium.wines_vineyards": "Weine & Weinberge",
    "premium.craft_beers_breweries": "Craft-Biere / Brauereien",
    "premium.cooking_classes": "Lokale Kochkurse",
    "premium.traditional_markets": "Traditionelle Märkte",
    
    // Natur & Outdoor (7 Unterkategorien)
    "premium.hiking_trekking": "Wandern / Trekking",
    "premium.natural_parks": "Naturparks",
    "premium.beaches": "Strände",
    "premium.mountains_skiing": "Berge & Skifahren",
    "premium.wildlife_safaris": "Tierbeobachtung / Safaris",
    "premium.gardens_botanic": "Gärten & Botanik",
    "premium.ecotourism": "Ökotourismus",
    
    // Sport & Abenteuer (8 Unterkategorien)
    "premium.cycling_mountain_biking": "Radfahren / Mountainbiking",
    "premium.surfing_water_sports": "Surfen / Wassersport",
    "premium.diving_snorkeling": "Tauchen / Schnorcheln",
    "premium.climbing": "Klettern",
    "premium.skiing_snowboarding": "Skifahren / Snowboarden",
    "premium.kayaking_rafting": "Kajakfahren / Rafting",
    "premium.paragliding_aerial": "Paragliding / Luftaktivitäten",
    "premium.running_urban_jogging": "Laufen / Urban Jogging",
    
    // Entspannung & Wellness (5 Unterkategorien)
    "premium.spas_thermal": "Spas & Thermalbäder",
    "premium.yoga_meditation": "Yoga & Meditation",
    "premium.wellness_retreats": "Wellness-Retreats",
    "premium.river_cruises": "Flusskreuzfahrten",
    "premium.private_beaches": "Private Strände / Küstenentspannung",
    
    // Nachtleben & Unterhaltung (5 Unterkategorien)
    "premium.bars_pubs": "Bars & Pubs",
    "premium.clubs_discotheques": "Clubs & Diskotheken",
    "premium.concerts_festivals": "Konzerte & Festivals",
    "premium.theater_shows": "Theater & Shows",
    "premium.casinos": "Casinos",
    
    // Familie & Kinder (4 Unterkategorien)
    "premium.zoos_aquariums": "Zoos & Aquarien",
    "premium.amusement_parks": "Vergnügungsparks",
    "premium.creative_workshops": "Kreative Workshops für Kinder",
    "premium.playgrounds_educational": "Spielplätze & Bildungsaktivitäten",
    
    // Shopping & Lifestyle (4 Unterkategorien) 
    "premium.local_boutiques": "Lokale Boutiquen",
    "premium.shopping_centers": "Einkaufszentren",
    "premium.crafts_souvenirs": "Kunsthandwerk & Souvenirs",
    "premium.luxury_fashion": "Luxus & Mode",
    
    // Lokale & immersive Erfahrungen (4 Unterkategorien)
    "premium.traditional_villages": "Traditionelle Dörfer",
    "premium.local_guided_tours": "Lokale geführte Touren",
    "premium.classes_workshops": "Kurse (Sprache, Handwerk, Tanz)",
    "premium.volunteering_solidarity": "Freiwilligenarbeit & Solidaritätstourismus",
    
    // Neue Reiseprofile (4 Unterkategorien)
    "premium.digital_nomads": "Digitale Nomaden (Coworking-Spaces, vernetzte Cafés)",
    "premium.sustainable_experiences": "Nachhaltige / verantwortungsvolle Erfahrungen",
    "premium.photography_tours": "Fotografie-Touren", 
    "premium.road_trips": "Roadtrips (Auto, Van, Motorrad)"
  }
};

// Convert translations to i18next format
const resources = {
  fr: {
    translation: translations.fr
  },
  en: {
    translation: translations.en
  },
  es: {
    translation: translations.es
  },
  de: {
    translation: translations.de
  }
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'fr', // Default to French for TTT
    fallbackLng: 'en', // Fallback to English
    debug: false,

    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;