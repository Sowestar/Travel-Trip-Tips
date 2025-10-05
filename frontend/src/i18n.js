import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Traductions organisées pour compatibilité et performance optimale
export const translations = {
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
    "ttt_boutique": "Boutique TTT",
    "ttt_remaining": "TTT restants",
    "buy_credits_simple": "Acheter des crédits TTT",
    
    // === TRADUCTIONS MANQUANTES EXISTANTES ===
    "exclusive_tips": "Nos conseils exclusifs",
    "exclusive_tips_button": "Nos conseils exclusifs",
    "loading_exclusive_tips": "Chargement des conseils exclusifs...",
    "detailed_data_visualizations": "Visualisations de données détaillées",
    
    // === FORMULAIRES DE QUALIFICATION ===
    "tell_about_you": "Parlez-nous de vous",
    "personalize_experience": "Personnalisez votre expérience de voyage",
    "travel_type": "Type de voyage",
    "preferred_transport": "Transport préféré",
    "travel_with_children": "Voyagez-vous avec des enfants ?",
    "solo": "Solo",
    "couple": "En couple", 
    "family": "En famille",
    "group": "En groupe",
    
    // === GÉNÉRATION D'ACTIVITÉS ===
    "generation.in_progress": "Génération en cours...",
    "generation.activities": "Génération des activités personnalisées...",
    "generation.ai_analysis": "Analyse IA",
    "generation.hd_images": "Images HD",
    "generation.finalization": "Finalisation",
    "generation.progress": "{percent}% terminé",
    
    // === FILTRES PREMIUM - CATÉGORIES PRINCIPALES (10 CATÉGORIES) ===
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
    
    // === TTT SYSTEM ===
    "ttt.boutique": "Boutique TTT",
    "ttt.remaining": "TTT restants", 
    "ttt.buy_credits_simple": "Acheter des crédits TTT",
    "upgrade_to_premium": "Passer à Premium",
    "inspiring_destinations": "Destinations inspirantes",
    // === TRADUCTIONS MANQUANTES EXISTANTES ===
    "exclusive_tips": "Nos conseils exclusifs",
    "exclusive_tips_button": "Nos conseils exclusifs",
    "loading_exclusive_tips": "Chargement des conseils exclusifs...",
    "detailed_data_visualizations": "Visualisations de données détaillées",
    "ttt_boutique": "Boutique TTT",
    "ttt_remaining": "TTT restants",
    "buy_credits_simple": "Acheter des crédits TTT",
    
    // === TRANSPORT MODES ===
    "on_foot": "À pied",
    "bike": "Vélo",
    "car": "Voiture",
    "transport": "Transport en commun",
    "public_transport": "Transport en commun",
    
    // === TTT SYSTEM ===
    "ttt_boutique": "Boutique TTT",
    "ttt_remaining": "TTT restants",
    "ttt_remaining_this_month": "{count} TTT restants ce mois",
    "search_costs_one_ttt": "1 recherche = 1 TTT",
    "days_until_reset": "Renouvellement dans {count} jours",
    "renewal_in_days": "Renouvellement dans {days} jours",
    "free_ttt_bonus": "TTT gratuits",
    "one_search_one_ttt": "1 recherche = 1 TTT consommé",
    "buy_credits": "Acheter des crédits",
    "buy_credits_simple": "Acheter des crédits TTT",
    "buy_ttt_credits": "Acheter {amount} crédits TTT",
    "choose_your_pack": "Choisissez votre pack :",
    "searches": "recherches",
    "popular": "Populaire",
    "upgrade_to_premium_unlimited": "Ou passez à Premium pour un accès illimité !",
    
    // === PREMIUM SYSTEM ===
    "unlimited_access": "Accès illimité",
    "exclusive_features": "fonctionnalités exclusives",
    "exclusive_premium": "Exclusif Premium",
    "ttt.buy_credits_simple": "Acheter des crédits TTT",
    "inspiring_destinations": "Destinations inspirantes",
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
    
    // === PREMIUM CATEGORIES ===
    "culture_heritage": "Culture et patrimoine",
    "gastronomy_drinks": "Gastronomie et boissons",
    "nature_outdoors": "Nature et plein air",
    "sports_adventure": "Sport et aventure",
    "relaxation_wellness": "Détente et bien-être",
    "nightlife_entertainment": "Vie nocturne et divertissement",
    "family_children": "Famille et enfants",
    "shopping_lifestyle": "Shopping et lifestyle",
    "local_immersive_experiences": "Expériences locales et immersives",
    "new_traveler_profiles": "Nouveaux profils de voyageurs",
    
    // === SUBCATEGORIES COMPLÈTES ===
    "museums_exhibitions": "Musées et expositions",
    "historical_monuments": "Monuments historiques",
    "architecture": "Architecture",
    "art_design": "Art et design",
    "local_history": "Histoire locale",
    "religion_spirituality": "Religion et spiritualité",
    "geek_pop_culture": "Culture geek / pop culture",
    "local_restaurants": "Restaurants locaux",
    "street_food": "Street food",
    "wines_vineyards": "Vins et vignobles",
    "craft_beers_breweries": "Bières artisanales / brasseries",
    "local_cooking_classes": "Cours de cuisine locale",
    "traditional_markets": "Marchés traditionnels",
    "hiking_trekking": "Randonnée / trekking",
    "natural_parks": "Parcs naturels",
    "beaches": "Plages",
    "mountains_skiing": "Montagnes et ski",
    "wildlife_observation": "Observation de la faune / safaris",
    "gardens_botanical": "Jardins et botanique",
    "ecotourism": "Écotourisme",
    "biking_mountain_biking": "Vélo / VTT",
    "surf_water_sports": "Surf / sports nautiques",
    "diving_snorkeling": "Plongée / snorkeling",
    "rock_climbing": "Escalade",
    "ski_snowboard": "Ski / snowboard",
    "kayak_rafting": "Kayak / rafting",
    "paragliding_aerial": "Parapente / activités aériennes",
    "running_urban_jogging": "Course à pied / jogging urbain",
    "spa_thermal_baths": "Spa et thermes",
    "yoga_meditation": "Yoga et méditation",
    "wellness_retreats": "Retraites bien-être",
    "river_cruises": "Croisières fluviales",
    "private_beaches": "Plages privées / détente bord de mer",
    "bars_pubs": "Bars et pubs",
    "clubs_nightlife": "Clubs et discothèques",
    "concerts_festivals": "Concerts et festivals",
    "theater_shows": "Théâtre et spectacles",
    "casinos": "Casinos",
    "zoos_aquariums": "Zoos et aquariums",
    "amusement_parks": "Parcs d'attractions",
    "creative_workshops_kids": "Ateliers créatifs pour enfants",
    "play_areas_educational": "Espaces de jeux et activités éducatives",
    "local_boutiques": "Boutiques locales",
    "shopping_centers": "Centres commerciaux",
    "crafts_souvenirs": "Artisanat et souvenirs",
    "luxury_fashion": "Luxe et mode",
    "traditional_villages": "Villages traditionnels",
    "local_guided_tours": "Visites guidées par habitants",
    "classes_language_crafts": "Cours (langue, artisanat, danse)",
    "volunteering_solidarity": "Volontariat et tourisme solidaire",
    "digital_nomads": "Digital nomads (espaces de coworking, cafés connectés)",
    "sustainable_experiences": "Expériences durables / responsables",
    "photography_trips": "Voyages photographiques",
    "road_trips": "Road trips (voiture, van, moto)",
    
    // === MÉTÉO ET CLIMAT ===
    "weather_title": "Météo et climat annuel",
    "current_conditions": "Conditions actuelles",
    "temperature": "Température",
    "condition": "Condition",
    "humidity": "Humidité",
    "wind": "Vent",
    "forecast": "Prévisions",
    "today": "Aujourd'hui",
    "tomorrow": "Demain",
    "day_after_tomorrow": "Après-demain",
    "sunny": "Ensoleillé",
    "cloudy": "Nuageux",
    "partly_cloudy": "Partiellement nuageux",
    "rainy": "Pluvieux",
    "stormy": "Orageux",
    "annual_climate_overview": "Aperçu climatique annuel",
    "monthly_temperatures_precipitation": "Températures et précipitations mois par mois",
    "precipitation": "Précipitations",
    "best_months": "Meilleurs mois",
    "rainy_season": "Saison des pluies",
    "heavy_precipitation_period": "Période de fortes précipitations",
    "ideal_visiting_conditions": "Conditions idéales pour visiter",
    "variable_by_region": "Variable selon région",
    "spring": "Printemps",
    "summer": "Été",
    "autumn": "Automne", 
    "winter": "Hiver",
    
    // Mois et abréviations
    "january": "Janvier", "february": "Février", "march": "Mars", "april": "Avril",
    "may": "Mai", "june": "Juin", "july": "Juillet", "august": "Août",
    "september": "Septembre", "october": "Octobre", "november": "Novembre", "december": "Décembre",
    "jan": "Jan", "feb": "Fév", "mar": "Mar", "apr": "Avr", "may_short": "Mai",
    "jun": "Juin", "jul": "Juil", "aug": "Août", "sep": "Sep", "oct": "Oct", "nov": "Nov", "dec": "Déc",
    
    // === COÛT DE LA VIE ===
    "cost_of_living": "Coût de la vie",
    "cost_of_living_comparison": "Coût de la vie : {city} vs France",
    "city_is_cheaper": "{city} est moins cher",
    "city_is_more_expensive": "{city} est plus cher",
    "vs_france": "vs France",
    "global_comparison": "Comparaison globale du coût de la vie",
    "category_comparison": "Comparaison par catégorie",
    "global": "Global",
    "restaurants": "Restaurants",
    "accommodation": "Logement",
    "groceries": "Courses",
    
    // === CONSEILS CULTURELS ET SÉCURITÉ ===
    "cultural_tips": "Conseils culturels",
    "safety_tips": "Conseils sécurité",
    "language": "Langue",
    "currency": "Monnaie",
    "tipping": "Pourboire",
    "customs": "Coutumes",
    "italian_language": "Italien",
    "round_up_tip_restaurants": "Arrondir l'addition, 10% dans les restaurants",
    "respect_historical_sites": "Respecter les sites historiques et monuments",
    "lunch_break_riposo": "Pause déjeuner (riposo) 13h-16h beaucoup d'endroits ferment",
    "dinner_late_after_8pm": "Le dîner est généralement tardif, après 20h",
    "food_football_enthusiasts": "Passionnés de nourriture et de football",
    "general_safety": "Sécurité générale",
    "emergency_contacts": "Contacts d'urgence",
    "tourist_safety": "Sécurité touristique",
    "beware_pickpockets_attractions": "Attention aux pickpockets près des attractions principales",
    "beware_tourist_scams": "Méfiez-vous des arnaqueurs autour des sites touristiques",
    "emergency_number": "Numéro d'urgence : 112",
    "keep_emergency_contacts": "Gardez toujours vos contacts d'urgence à portée de main",
    "verify_security_recommendations": "Vérifiez toujours les recommandations de sécurité locales",
    
    // === GÉNÉRATION D'ACTIVITÉS ===
    "generation_in_progress": "Génération en cours...",
    "generating_activities": "Génération des activités personnalisées...",
    "ai_analysis": "Analyse IA",
    "hd_images": "Images HD",
    "finalization": "Finalisation",
    "percentage_complete": "{percent}% terminé",
    
    // === MONÉTISATION ===
    "monetization": "Monétisation",
    "pricing": "Tarifs",
    "free_plan": "Plan Gratuit",
    "premium_plan": "Plan Premium",
    "ttt_per_search": "TTT par recherche",
    "unlimited_searches": "Recherches illimitées",
    "priority_support": "Support prioritaire",
    "advanced_features": "Fonctionnalités avancées",
    "choose_plan": "Choisir ce plan",
    "current_plan": "Plan actuel",
    "upgrade_now": "Passer à Premium maintenant",
    "initially": "au départ",
    "basic_features": "Fonctionnalités de base",
    
    // === COMMUNS ===
    "loading": "Chargement...",
    "error": "Erreur",
    "retry": "Réessayer",
    "close": "Fermer",
    "save": "Enregistrer",
    "cancel": "Annuler",
    "ok": "OK",
    "yes": "Oui",
    "no": "Non",
    "and": "et",
    "or": "ou"
  },
  
  en: {
    // === SYSTÈME DE BASE ===
    common: {
      loading: "Loading...",
      error: "Error",
      retry: "Retry",
      close: "Close",
      save: "Save",
      cancel: "Cancel",
      ok: "OK",
      yes: "Yes",
      no: "No",
      and: "and",
      or: "or"
    },
    
    // === NAVIGATION ET HEADER ===
    navigation: {
      login: "Login",
      logout: "Logout",
      discover_unique_experiences: "Discover unique experiences tailored to your travel desires",
      use_my_location: "Use my location",
      start_my_journey: "Start my journey",
      history: "History",
      premium: "Premium",
      your_recent_searches: "Your recent searches",
      search_again: "Search again",
      use_current_location: "Use current location"
    },

    // === HOMEPAGE ET RECHERCHE ===
    homepage: {
      tagline: "Discover unique experiences tailored to your travel desires",
      where_travel: "Where would you like to travel?",
      enter_destination: "Enter your dream destination or use your location",
      destination_placeholder: "Ex: Paris, France or Tokyo, Japan",
      search_button: "Search for activities",
      preferred_transport_mode: "Preferred transport mode",
      interests_multiple_selection: "Interests (multiple selection)"
    },

    // === TRANSPORT MODES ===
    transport: {
      on_foot: "On foot",
      bike: "Bike",
      car: "Car",
      public_transport: "Public transport"
    },

    // === TTT SYSTEM ===
    ttt: {
      boutique: "TTT Shop",
      remaining: "TTT remaining",
      remaining_this_month: "{count} TTT remaining this month",
      search_costs_one_ttt: "1 search = 1 TTT",
      days_until_reset: "Renewal in {count} days",
      renewal_in_days: "Renewal in {days} days",
      free_ttt_bonus: "free TTT",
      one_search_one_ttt: "1 search = 1 TTT consumed",
      buy_credits: "Buy credits",
      buy_credits_simple: "Buy TTT credits",
      buy_ttt_credits: "Buy {amount} TTT credits",
      choose_your_pack: "Choose your pack:",
      searches: "searches",
      popular: "Popular",
      upgrade_to_premium_unlimited: "Or upgrade to Premium for unlimited access!"
    },

    // === PREMIUM SYSTEM ===
    premium: {
      unlimited_access: "Unlimited access",
      exclusive_features: "exclusive features",
      exclusive_premium: "Exclusive Premium",
      // === MISSING EXISTING TRANSLATIONS ===
      "exclusive_tips": "Our exclusive tips",
      "exclusive_tips_button": "Our exclusive tips", 
      "loading_exclusive_tips": "Loading exclusive tips...",
      "detailed_data_visualizations": "Detailed data visualizations", 
      "ttt.buy_credits_simple": "Buy TTT credits",
      "upgrade_to_premium": "Upgrade to Premium",
      "inspiring_destinations": "Inspiring destinations",
      premium_categories: "Premium Categories",
      premium_categories_selected: "Premium Categories ({count} selected)",
      premium_advanced_search: "Premium Advanced Search",
      advanced_filters_off_beaten_path: "Advanced filters and off-the-beaten-path experiences",
      show_only_authentic_local_experiences: "Show only authentic and local experiences",
      algorithm_identifies_unique_activities: "Our algorithm identifies unique, less touristy and more authentic activities",
      off_beaten_path_title: "Off the beaten path",
      discover_my_activities: "Discover my activities",
      selected: "selected",
      subcategories: "subcategories"
    },

    // === PREMIUM CATEGORIES ===
    categories: {
      culture_heritage: "Culture & Heritage",
      gastronomy_drinks: "Gastronomy & Drinks",
      nature_outdoors: "Nature & Outdoors",
      sports_adventure: "Sports & Adventure",
      relaxation_wellness: "Relaxation & Wellness",
      nightlife_entertainment: "Nightlife & Entertainment",
      family_children: "Family & Children",
      shopping_lifestyle: "Shopping & Lifestyle",
      local_immersive_experiences: "Local & Immersive Experiences",
      new_traveler_profiles: "New Traveler Profiles"
    },

    // === SUBCATEGORIES COMPLÈTES ===
    subcategories: {
      // Culture & Heritage
      museums_exhibitions: "Museums & exhibitions",
      historical_monuments: "Historical monuments",
      architecture: "Architecture",
      art_design: "Art & design",
      local_history: "Local history",
      religion_spirituality: "Religion & spirituality",
      geek_pop_culture: "Geek / pop culture",
      
      // Gastronomy & Drinks
      local_restaurants: "Local restaurants",
      street_food: "Street food",
      wines_vineyards: "Wines & vineyards",
      craft_beers_breweries: "Craft beers / breweries",
      local_cooking_classes: "Local cooking classes",
      traditional_markets: "Traditional markets",
      
      // Nature & Outdoors
      hiking_trekking: "Hiking / trekking",
      natural_parks: "Natural parks",
      beaches: "Beaches",
      mountains_skiing: "Mountains & skiing",
      wildlife_observation: "Wildlife observation / safaris",
      gardens_botanical: "Gardens & botanical",
      ecotourism: "Ecotourism",
      
      // Sports & Adventure
      biking_mountain_biking: "Biking / mountain biking",
      surf_water_sports: "Surf / water sports",
      diving_snorkeling: "Diving / snorkeling",
      rock_climbing: "Rock climbing",
      ski_snowboard: "Ski / snowboard",
      kayak_rafting: "Kayak / rafting",
      paragliding_aerial: "Paragliding / aerial activities",
      running_urban_jogging: "Running / urban jogging",
      
      // Relaxation & Wellness
      spa_thermal_baths: "Spa & thermal baths",
      yoga_meditation: "Yoga & meditation",
      wellness_retreats: "Wellness retreats",
      river_cruises: "River cruises",
      private_beaches: "Private beaches / seaside relaxation",
      
      // Nightlife & Entertainment
      bars_pubs: "Bars & pubs",
      clubs_nightlife: "Clubs & nightlife",
      concerts_festivals: "Concerts & festivals",
      theater_shows: "Theater & shows",
      casinos: "Casinos",
      
      // Family & Children
      zoos_aquariums: "Zoos & aquariums",
      amusement_parks: "Amusement parks",
      creative_workshops_kids: "Creative workshops for kids",
      play_areas_educational: "Play areas & educational activities",
      
      // Shopping & Lifestyle
      local_boutiques: "Local boutiques",
      shopping_centers: "Shopping centers",
      crafts_souvenirs: "Crafts & souvenirs",
      luxury_fashion: "Luxury & fashion",
      
      // Local & Immersive Experiences
      traditional_villages: "Traditional villages",
      local_guided_tours: "Local guided tours",
      classes_language_crafts: "Classes (language, crafts, dance)",
      volunteering_solidarity: "Volunteering & solidarity tourism",
      
      // New Traveler Profiles
      digital_nomads: "Digital nomads (coworking spaces, connected cafes)",
      sustainable_experiences: "Sustainable / responsible experiences",
      photography_trips: "Photography trips",
      road_trips: "Road trips (car, van, motorcycle)"
    },

    // === MÉTÉO ET CLIMAT ===
    weather: {
      title: "Weather & Annual Climate",
      current_conditions: "Current conditions",
      temperature: "Temperature",
      condition: "Condition",
      humidity: "Humidity",
      wind: "Wind",
      forecast: "Forecast",
      today: "Today",
      tomorrow: "Tomorrow",
      day_after_tomorrow: "Day after tomorrow",
      
      // Weather conditions
      sunny: "Sunny",
      cloudy: "Cloudy",
      partly_cloudy: "Partly cloudy",
      rainy: "Rainy",
      stormy: "Stormy",
      
      // Climate overview
      annual_climate_overview: "Annual climate overview",
      monthly_temperatures_precipitation: "Monthly temperatures and precipitation",
      precipitation: "Precipitation",
      best_months: "Best months",
      rainy_season: "Rainy season",
      heavy_precipitation_period: "Heavy precipitation period",
      ideal_visiting_conditions: "Ideal conditions for visiting",
      variable_by_region: "Variable by region",
      
      // Seasons
      spring: "Spring",
      summer: "Summer",
      autumn: "Autumn",
      winter: "Winter",
      
      // Months
      january: "January",
      february: "February",
      march: "March",
      april: "April",
      may: "May",
      june: "June",
      july: "July",
      august: "August",
      september: "September",
      october: "October",
      november: "November",
      december: "December",
      
      // Month abbreviations
      jan: "Jan",
      feb: "Feb",
      mar: "Mar",
      apr: "Apr",
      may_short: "May",
      jun: "Jun",
      jul: "Jul",
      aug: "Aug",
      sep: "Sep",
      oct: "Oct",
      nov: "Nov",
      dec: "Dec"
    },

    // === COÛT DE LA VIE ===
    cost_of_living: {
      title: "Cost of Living",
      comparison_title: "Cost of living: {city} vs France",
      city_is_cheaper: "{city} is cheaper",
      city_is_more_expensive: "{city} is more expensive",
      vs_france: "vs France",
      global_comparison: "Global cost of living comparison",
      category_comparison: "Category comparison",
      
      // Categories
      global: "Global",
      restaurants: "Restaurants",
      accommodation: "Accommodation",
      groceries: "Groceries",
      
      // Details
      cultural_tips: "Cultural tips",
      safety_tips: "Safety tips"
    },

    // === CONSEILS CULTURELS ET SÉCURITÉ ===
    cultural_tips: {
      language: "Language",
      currency: "Currency",
      tipping: "Tipping",
      customs: "Customs",
      
      // Specific examples
      italian_language: "Italian",
      round_up_tip_restaurants: "Round up the bill, 10% in restaurants",
      respect_historical_sites: "Respect historical sites and monuments",
      lunch_break_riposo: "Lunch break (riposo) 1-4 PM many places close",
      dinner_late_after_8pm: "Dinner is generally late, after 8 PM",
      food_football_enthusiasts: "Food and football enthusiasts"
    },

    safety_tips: {
      general_safety: "General safety",
      emergency_contacts: "Emergency contacts",
      tourist_safety: "Tourist safety",
      
      // Specific examples
      beware_pickpockets_attractions: "Beware of pickpockets near main attractions",
      beware_tourist_scams: "Beware of scammers around tourist sites",
      emergency_number: "Emergency number: 112",
      keep_emergency_contacts: "Always keep your emergency contacts handy",
      verify_security_recommendations: "Always verify local security recommendations"
    },

    // === GÉNÉRATION D'ACTIVITÉS ===
    generation: {
      in_progress: "Generation in progress...",
      generating_activities: "Generating personalized activities...",
      ai_analysis: "AI Analysis",
      hd_images: "HD Images",
      finalization: "Finalization",
      percentage_complete: "{percent}% complete"
    },

    // === MONÉTISATION ===
    monetization: {
      pricing: "Pricing",
      free_plan: "Free Plan",
      premium_plan: "Premium Plan",
      ttt_per_search: "TTT per search",
      unlimited_searches: "Unlimited searches",
      priority_support: "Priority support",
      advanced_features: "Advanced features",
      choose_plan: "Choose this plan",
      current_plan: "Current plan",
      upgrade_now: "Upgrade to Premium now",
      initially: "initially",
      basic_features: "Basic features"
    }
  },
  en: {
    translation: {
      // Navigation & Homepage
      "login": "Login",
      "logout": "Logout",
      "discover_unique_experiences": "Discover unique experiences tailored to your travel desires",
      "use_my_location": "Use my location",
      "start_my_journey": "Start my journey", 
      "history": "History",
      "premium": "Premium",
      "inspiring_destinations": "Inspiring destinations",
      "my_travel_history": "My Travel History",
      
      // Premium Modal
      "unlimited_access_exclusive": "Unlimited access and exclusive features",
      "exclusive_features_no_ads": "Exclusive features + No ads",
      "try_premium": "Try Premium", 
      "no_ads": "No ads",
      "daily_itineraries": "Daily itineraries",
      "offline_access": "Offline access", 
      "advanced_ai_recommendations": "Advanced AI recommendations",
      "per_month": "/month",
      "per_year": "/year", 
      "savings": "-30%",
      "maybe_later": "Maybe later",
      
      // Toast Messages
      "login_successful": "Login successful!",
      "logout_successful": "Successfully logged out",
      "connection_error": "Connection error", 
      "rating_error": "Error submitting rating",
      "premium_activated": "Premium subscription activated", 
      "subscription_error": "Subscription error",
      "update_error": "Update error",
      
      // Months
      "january": "January", "february": "February", "march": "March", "april": "April",
      "may": "May", "june": "June", "july": "July", "august": "August",
      "september": "September", "october": "October", "november": "November", "december": "December",
      
      // AI Recommendations
      "ai_recommendations": "AI Recommendations",
      "tagline": "Discover unique experiences tailored to your travel desires",
      "where_travel": "Where would you like to travel?",
      "enter_destination": "Enter your dream destination or use your location",
      "destination_placeholder": "Ex: Paris, France or Tokyo, Japan",
      "use_location": "Use my location",
      "continue_adventure": "Continue the adventure",
      "new_search": "New search",
      
      // Profile Page Elements
      "tell_about_you": "Tell us about yourself",
      "personalize_experience": "Let's personalize your travel experience",
      "number_travelers": "Number of travelers",
      "travel_with_children": "Are you traveling with children?",
      "yes": "Yes",
      "no": "No",
      "interests": "Interests (multiple selection)",
      "discover_activities": "Discover my activities",
      
      // Traveler Types
      "travel_type": "Travel type",
      "solo": "Solo",
      "couple": "Couple",
      "family": "Family", 
      "group": "Group",
      
      // Transport Mode
      "preferred_transport": "Preferred transport mode",
      
      // Sidebar Information
      "cultural_tips": "Cultural tips",
      "cost_of_living": "Cost of living",
      "currency": "Currency",
      "tipping": "Tipping",
      "good_to_know": "Good to know",
      "overall": "Overall",
      "restaurants": "Restaurants",
      "housing": "Housing", 
      "cost_data_unavailable": "Cost data unavailable",
      "destination_info_loading": "Destination information loading...",
      
      // Transport Modes
      "walking": "Walking",
      "cycling": "Cycling",
      "driving": "Driving", 
      "transit": "Transit",
      
      // Interest Categories
      "culture_heritage": "Culture & Heritage",
      "gastronomy_drinks": "Gastronomy & Drinks",
      "nature_outdoors": "Nature & Outdoors", 
      "sports_adventure": "Sports & Adventure",
      "relaxation_wellness": "Relaxation & Wellness",
      "nightlife_entertainment": "Nightlife & Entertainment",
      "family_children": "Family & Children",
      "shopping_lifestyle": "Shopping & Lifestyle",
      "local_experiences": "Local & Immersive Experiences", 
      "new_traveler_profiles": "New Traveler Profiles",
      
      // Weather Terms
      "weather": "Weather",
      "humidity": "Humidity",
      "wind": "Wind", 
      "forecast": "Forecast",
      "today": "Today",
      "tomorrow": "Tomorrow",
      "day_after_tomorrow": "Day after tomorrow", 
      "annual_climate": "Annual Climate",
      "best_months": "Best months",
      "rainy_season": "Rainy season",
      "temperatures": "Temperatures",
      "summer": "Summer",
      "winter": "Winter", 
      "rainy": "Rainy",
      "sunny": "Sunny",
      "cloudy": "Cloudy",
      "partly_cloudy": "Partly Cloudy",
      
      // Weather Recommendations
      "weather_recommendations": "Weather recommendations",
      "indoor_activities": "Favor museums and indoor activities",
      "light_clothing": "Perfect for outdoor activities!",
      "warm_clothing": "Don't forget your warm clothes",
      "windproof_clothing": "Pack windproof clothing",
      "local_time": "Local time",
      "city_monument_visits": "Ideal for visiting cities and monuments",
      
      // Interests
      "culture": "Culture & History",
      "gastronomy": "Gastronomy",
      "sport": "Sports & Adventure",
      "nature": "Nature & Landscapes", 
      "relaxation": "Relaxation & Spa",
      "nightlife": "Nightlife",
      
      // Results
      "personalized_activities": "Your personalized activities",
      "activities_found": "activities found",
      "generating_activities": "Generating your personalized activities...",
      "activity_locations": "Activity locations",
      "my_favorites": "My favorites",
      "km_from_center": "km from city center",
      "add_to_favorites": "Add to favorites",
      "remove_from_favorites": "Remove from favorites",
      "share": "Share",
      "rate_activity": "Rate this activity",
      "book_now": "Book now",
      "book_with": "Book with",
      
      // Feedback
      "rate_experience": "Rate your experience",
      "rate_stars": "Rate from 1 to 5 stars",
      "add_comment": "Add a comment (optional)",
      "comment_placeholder": "Share your experience...",
      "submit_rating": "Submit rating",
      "average_rating": "Average rating",
      "based_on_reviews": "based on {count} reviews",
      
      // Errors
      "error_destination": "Please enter a destination",
      "error_interests": "Please select at least one interest",
      "error_geolocation": "Geolocation not available",
      "error_loading": "Error loading activities",
      
      // Success messages
      "location_detected": "Location detected!",
      "added_to_favorites": "Added to favorites",
      "removed_from_favorites": "Removed from favorites",
      "rating_submitted": "Rating submitted!",
      "link_copied": "Link copied to clipboard",
      
      // Share
      "share_activity": "Share this activity",
      "share_via_email": "Share via email",
      "share_via_facebook": "Share on Facebook",
      "share_via_twitter": "Share on Twitter",
      "share_via_whatsapp": "Share on WhatsApp", 
      "copy_link": "Copy link",
      
      // Exclusive Tips
      "exclusive_tips": "Our exclusive tips",
      "exclusive_tips_button": "🌟 Exclusive Tips",
      "detailed_data_visualizations": "Detailed data and visualizations",
      "current_conditions": "Current conditions",
      "detailed_indices": "Detailed indices",
      "comparison_to_france": "Comparison to France",
      "more_expensive": "More expensive",
      "less_expensive": "Less expensive",
      "excellent": "Excellent",
      "loading_exclusive_tips": "Loading exclusive tips...",
      "back_to_activities": "Back to activities",
      
      // Weather & Climate
      "weather": "Weather",
      "annual_climate": "Annual Climate", 
      "forecast": "Forecast",
      "humidity": "Humidity",
      "wind": "Wind",
      "temperatures": "Temperatures",
      "summer": "Summer",
      "winter": "Winter",
      "best_months": "Best Months",
      "rainy_season": "Rainy Season",
      "safety_tips": "Safety Tips",
      
      // Cost of Living
      "cost_of_living": "Cost of Living",
      "overall": "Overall",
      "restaurants": "Restaurants",
      "housing": "Housing", 
      "cost_data_unavailable": "Cost data unavailable",
      
      // Cultural Tips
      "cultural_tips": "Cultural Tips",
      "currency": "Currency",
      "tipping": "Tipping",
      "good_to_know": "Good to Know",
      
      "activity_locations": "Activity Locations",
      "view_on_map": "View on map",
      "share": "Share",
      "rate": "Rate",
      "book_now": "Book now",
      "link_copied": "Link copied!",
      "added_to_favorites": "Added to favorites",
      "removed_from_favorites": "Removed from favorites",
      "searching_in_progress": "Searching...",
      "no_suggestions_found": "💡 No suggestions found",
      "can_type_any_destination": "You can type any destination and press Enter",
      "world_atlas": "🌍 WORLD ATLAS: 1.2+ million cities • Smart search",
      "recent_searches": "Recent Searches",
      "hello_user": "Hello, {name}",
      "logout_button": "Logout",
      "my_favorites_count": "My Favorites ({count})",
      "activities_count_found": "{count} activities found",
      "search_date": "on {date}",
      
      // TTT Credits and Premium System
      "ttt": "TTT",
      "remaining_ttt": "Remaining TTT",
      "ttt_system": "TTT system",
      "free_user": "Free user",
      "premium_user": "Premium user",
      "upgrade_to_premium": "Upgrade to Premium",
      "inspiring_destinations": "Inspiring destinations",
      "buy_ttt": "Buy TTT",
      "ttt_needed": "TTT needed: {count}",
      "insufficient_ttt": "Insufficient TTT",
      "ttt_consumed": "{count} TTT consumed",
      "refill_ttt": "Refill TTT",
      "ttt_balance": "Balance: {count} TTT",
      "monthly_free_ttt": "Monthly free TTT",
      "ttt_recharged": "TTT recharged!",
      "premium_unlimited": "Premium: unlimited",
      "ttt_remaining_this_month": "You have {count} TTT left this month",
      "search_costs_one_ttt": "1 search = 1 TTT",
      "monthly_reset": "Monthly reset",
      "days_until_reset": "Days until reset: {count}",
      "ttt_packs": "TTT Packs",
      "pack_5_ttt": "5 TTT Pack - $1.99",
      "pack_20_ttt": "20 TTT Pack - $6.99", 
      "pack_50_ttt": "50 TTT Pack - $14.99",
      "no_ttt_left": "Out of TTT!",
      "recharge_or_upgrade": "Recharge your TTT or upgrade to Premium for unlimited access",
      "monthly_ttt_allowance": "10 TTT per month",
      "ttt_shop": "TTT Shop",
      "current_ttt_balance": "Current TTT balance",
      "searches_remaining": "searches remaining",
      "per_month": "per month",
      "per_year": "per year",
      "no_ads": "No ads",
      "savings": "Savings",
      
      // Missing translations identified in screenshots
      "ttt_boutique": "TTT Shop",
      "choose_your_pack": "Choose your pack:",
      "ttt_remaining": "TTT remaining",
      "renewal_in_days": "Renewal in {days} days",
      "free_ttt_bonus": "free TTT",
      "one_search_one_ttt": "1 search = 1 TTT consumed",
      "buy_credits": "Buy credits",
      "unlimited_access": "Unlimited access",
      "start_my_journey": "Start my journey",
      "searches": "searches",
      "buy_ttt_credits": "Buy {amount} TTT credits",
      "popular": "Popular",
      "off_beaten_path_title": "Off the beaten path",
      "premium_categories_selected": "Premium Categories ({count} selected)",
      "selected": "selected",
      // Premium Advanced Search - Extended translations
      "show_only_authentic_local_experiences": "Show only authentic and local experiences",
      "algorithm_identifies_unique_activities": "Our algorithm identifies unique, less touristy and more authentic activities",
      "subcategories": "subcategories",
      
      // All Premium Categories and Subcategories
      "museums_exhibitions": "Museums & exhibitions",
      "historical_monuments": "Historical monuments",
      "architecture": "Architecture",
      "art_design": "Art & design", 
      "local_history": "Local history",
      "religion_spirituality": "Religion & spirituality",
      "geek_pop_culture": "Geek / pop culture",
      
      "local_restaurants": "Local restaurants",
      "street_food": "Street food",
      "wines_vineyards": "Wines & vineyards",
      "craft_beers_breweries": "Craft beers / breweries",
      "local_cooking_classes": "Local cooking classes",
      "traditional_markets": "Traditional markets",
      
      "hiking_trekking": "Hiking / trekking",
      "natural_parks": "Natural parks",
      "beaches": "Beaches",
      "mountains_skiing": "Mountains & skiing",
      "wildlife_observation": "Wildlife observation / safaris",
      "gardens_botanical": "Gardens & botanical",
      "ecotourism": "Ecotourism",
      
      "biking_mountain_biking": "Biking / mountain biking",
      "surf_water_sports": "Surf / water sports",
      "diving_snorkeling": "Diving / snorkeling",
      "rock_climbing": "Rock climbing",
      "ski_snowboard": "Ski / snowboard", 
      "kayak_rafting": "Kayak / rafting",
      "paragliding_aerial": "Paragliding / aerial activities",
      "running_urban_jogging": "Running / urban jogging",
      
      "spa_thermal_baths": "Spa & thermal baths",
      "yoga_meditation": "Yoga & meditation",
      "wellness_retreats": "Wellness retreats",
      "river_cruises": "River cruises",
      "private_beaches": "Private beaches / seaside relaxation",
      
      "bars_pubs": "Bars & pubs",
      "clubs_nightlife": "Clubs & nightlife",
      "concerts_festivals": "Concerts & festivals",
      "theater_shows": "Theater & shows",
      "casinos": "Casinos",
      
      "zoos_aquariums": "Zoos & aquariums",
      "amusement_parks": "Amusement parks",
      "creative_workshops_kids": "Creative workshops for kids",
      "play_areas_educational": "Play areas & educational activities",
      
      "local_boutiques": "Local boutiques",
      "shopping_centers": "Shopping centers",
      "crafts_souvenirs": "Crafts & souvenirs",
      "luxury_fashion": "Luxury & fashion",
      
      "traditional_villages": "Traditional villages",
      "local_guided_tours": "Local guided tours",
      "classes_language_crafts": "Classes (language, crafts, dance)",
      "volunteering_solidarity": "Volunteering & solidarity tourism",
      
      "digital_nomads": "Digital nomads (coworking spaces, connected cafes)",
      "sustainable_experiences": "Sustainable / responsible experiences",
      "photography_trips": "Photography trips",
      "road_trips": "Road trips (car, van, motorcycle)",
      
      // Weather & Climate translations
      "monthly_temperatures_precipitation": "Monthly temperatures and precipitation",
      "annual_climate_overview_title": "Annual climate overview",
      "temperature_label": "Temperature", 
      "precipitation_label": "Precipitation",
      "heavy_precipitation_period": "Heavy precipitation period",
      "ideal_visiting_conditions": "Ideal conditions for visiting",
      
      // Cost of Living translations
      "cost_of_living_comparison": "Cost of living: {city} vs France",
      "city_is_cheaper": "{city} is cheaper",
      "vs_france": "vs France",
      "category_comparison": "Category comparison",
      "accommodation": "Accommodation",
      "groceries": "Groceries",
      
      // Cultural Tips translations
      "italian_language": "Italian",
      "round_up_tip_restaurants": "Round up the bill, 10% in restaurants",
      "respect_historical_sites": "Respect historical sites and monuments",
      "lunch_break_riposo": "Lunch break (riposo) 1-4 PM many places close",
      "dinner_late_after_8pm": "Dinner is generally late, after 8 PM",
      "food_football_enthusiasts": "Food and football enthusiasts",
      
      // Safety Tips translations  
      "beware_pickpockets_attractions": "Beware of pickpockets near main attractions",
      "beware_tourist_scams": "Beware of scammers around tourist sites",
      "emergency_number": "Emergency number: 112",
      // === PAGE "OUR EXCLUSIVE TIPS" ===
      "exclusive_tips.title": "Our exclusive tips",
      "exclusive_tips.subtitle": "Discover our expert recommendations", 
      "exclusive_tips.weather_climate": "Weather and climate",
      "exclusive_tips.cost_of_living": "Cost of living",
      "exclusive_tips.cultural_tips": "Cultural tips",
      "exclusive_tips.safety_tips": "Safety tips",
      
      // === ACTIVITY GENERATION PAGE ===
      "generation.in_progress": "Generation in progress...",
      "generation.activities": "Generating personalized activities...",
      "generation.ai_analysis": "AI Analysis",
      "generation.hd_images": "HD Images", 
      "generation.finalization": "Finalization",
      "generation.progress": "{percent}% complete",
      "generation.please_wait": "Please wait while we create your unique experience",
      
      // === QUALIFICATION FORMS (STANDARD FILTERS) ===
      "tell_about_you": "Tell us about you",
      "personalize_experience": "Personalize your travel experience", 
      "travel_type": "Travel type",
      "preferred_transport": "Preferred transport",
      "travel_with_children": "Are you traveling with children?",
      "interests_selection": "Select your interests",
      "optional_info": "Optional information",
      
      // === TRAVEL TYPES ===
      "solo": "Solo",
      "couple": "Couple",
      "family": "Family", 
      "group": "Group",
      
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
      "premium.road_trips": "Road trips (car, van, motorcycle)",
      "upgrade_to_premium_unlimited": "Or upgrade to Premium for unlimited access!",
      
      // Transport modes specific
      "on_foot": "On foot",
      "bike": "Bike",
      "car": "Car", 
      "transport": "Transit",
      
      // Interest categories
      "interests_multiple_selection": "Interests (multiple selection)",
      "culture_heritage": "Culture & Heritage",
      "gastronomy_drinks": "Gastronomy & Drinks",
      "nature_outdoors": "Nature & Outdoors", 
      "sports_adventure": "Sports & Adventure",
      "relaxation_wellness": "Relaxation & Wellness",
      "nightlife_entertainment": "Nightlife & Entertainment",
      "family_children": "Family & Children",
      "shopping_lifestyle": "Shopping & Lifestyle",
      "local_immersive_experiences": "Local & Immersive Experiences",
      "new_traveler_profiles": "New Traveler Profiles",
      
      // Premium Advanced Search
      "premium_advanced_search": "Premium Advanced Search",
      "advanced_filters_off_beaten_path": "Advanced filters and off-the-beaten-path experiences",
      "discover_my_activities": "Discover my activities",
      
      // Debug (to hide in production)
      "debug_account_reset": "Debug - Account Reset",
      "premium_test_development": "Premium Test - Development",
      "reset_my_account": "Reset my account", 
      "account_reset_description": "Resets account to: 0 TTT, no Premium, cleared history",
      
      // Monetization
      "monetization": "Monetization",
      "pricing": "Pricing",
      "free_plan": "Free Plan",
      "premium_plan": "Premium Plan",
      "ttt_per_search": "TTT per search",
      "unlimited_searches": "Unlimited searches",
      "priority_support": "Priority support",
      "advanced_features": "Advanced features",
      "choose_plan": "Choose this plan",
      "current_plan": "Current plan",
      "upgrade_now": "Upgrade to Premium now",
      "initially": "initially",
      "basic_features": "Basic features"
    }
  },
  
  en: {
    // === NAVIGATION & INTERFACE ===
    "app.name": "Travel Trip and Tips",
    "app.slogan": "TTT",
    "home.title": "Discover unique experiences tailored to your travel desires",
    "home.subtitle": "Where would you like to travel?",
    "ttt.boutique": "TTT Shop",
    "ttt.remaining": "TTT remaining",
    "ttt.buy_credits_simple": "Buy TTT credits",
    "upgrade_to_premium": "Upgrade to Premium",
    "inspiring_destinations": "Inspiring destinations",
    "exclusive_tips": "Our exclusive tips",
    "tell_about_you": "Tell us about you",
    "solo": "Solo",
    "couple": "Couple",
    "family": "Family",
    "group": "Group",
    "generation.ai_analysis": "AI Analysis",
    "generation.hd_images": "HD Images",
    "generation.finalization": "Finalization",
    "generation.in_progress": "Generation in progress...",
    
    // === PREMIUM FILTERS - MAIN CATEGORIES ===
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
    
    // === PREMIUM SUBCATEGORIES ===
    "premium.museums_exhibitions": "Museums & exhibitions",
    "premium.historical_monuments": "Historical monuments",
    "premium.architecture": "Architecture",
    "premium.art_design": "Art & design",
    "premium.local_history": "Local history",
    "premium.religion_spirituality": "Religion & spirituality",
    "premium.geek_pop_culture": "Geek / pop culture",
    "premium.local_restaurants": "Local restaurants",
    "premium.street_food": "Street food",
    "premium.wines_vineyards": "Wines & vineyards",
    "premium.craft_beers_breweries": "Craft beers / breweries",
    "premium.cooking_classes": "Local cooking classes",
    "premium.traditional_markets": "Traditional markets",
    "premium.hiking_trekking": "Hiking / trekking",
    "premium.natural_parks": "Natural parks",
    "premium.beaches": "Beaches",
    "premium.mountains_skiing": "Mountains & skiing",
    "premium.wildlife_safaris": "Wildlife observation / safaris",
    "premium.gardens_botanic": "Gardens & botanical",
    "premium.ecotourism": "Ecotourism",
    "premium.cycling_mountain_biking": "Cycling / mountain biking",
    "premium.surfing_water_sports": "Surfing / water sports",
    "premium.diving_snorkeling": "Diving / snorkeling",
    "premium.climbing": "Climbing",
    "premium.skiing_snowboarding": "Skiing / snowboarding",
    "premium.kayaking_rafting": "Kayaking / rafting",
    "premium.paragliding_aerial": "Paragliding / aerial activities",
    "premium.running_urban_jogging": "Running / urban jogging",
    "premium.spas_thermal": "Spas & thermal baths",
    "premium.yoga_meditation": "Yoga & meditation",
    "premium.wellness_retreats": "Wellness retreats",
    "premium.river_cruises": "River cruises",
    "premium.private_beaches": "Private beaches / seaside relaxation",
    "premium.bars_pubs": "Bars & pubs",
    "premium.clubs_discotheques": "Clubs & nightclubs",
    "premium.concerts_festivals": "Concerts & festivals",
    "premium.theater_shows": "Theater & shows",
    "premium.casinos": "Casinos",
    "premium.zoos_aquariums": "Zoos & aquariums",
    "premium.amusement_parks": "Amusement parks",
    "premium.creative_workshops": "Creative workshops for kids",
    "premium.playgrounds_educational": "Playgrounds & educational activities",
    "premium.local_boutiques": "Local boutiques",
    "premium.shopping_centers": "Shopping centers",
    "premium.crafts_souvenirs": "Crafts & souvenirs",
    "premium.luxury_fashion": "Luxury & fashion",
    "premium.traditional_villages": "Traditional villages",
    "premium.local_guided_tours": "Local guided tours",
    "premium.classes_workshops": "Classes (language, crafts, dance)",
    "premium.volunteering_solidarity": "Volunteering & solidarity tourism",
    "premium.digital_nomads": "Digital nomads (coworking spaces, connected cafes)",
    "premium.sustainable_experiences": "Sustainable / responsible experiences",
    "premium.photography_tours": "Photography tours",
    "premium.road_trips": "Road trips (car, van, motorcycle)"
  },
  
  es: {
    // === FILTRES PREMIUM - CATÉGORIES PRINCIPALES ===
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
    "home.title": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
    "ttt.boutique": "Tienda TTT"
  },
  
  de: {
    // === FILTRES PREMIUM - CATÉGORIES PRINCIPALES ===  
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
    "home.title": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
    "ttt.boutique": "TTT-Shop"
  }
};

import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Convertir nos traductions vers le format i18next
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
    lng: 'fr',
    fallbackLng: 'fr',
    interpolation: {
      escapeValue: false
    }
  });

export default i18n;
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
    "premium.road_trips": "Viajes por carretera (coche, furgoneta, moto)",
    
    // Traductions communes
    "home.title": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
    "home.subtitle": "¿Dónde te gustaría viajar?",
    "ttt.boutique": "Tienda TTT",
    "ttt.remaining": "TTT restantes",
      
      // Navigation & Homepage
      "login": "Iniciar sesión",
      "logout": "Cerrar sesión",
      "discover_unique_experiences": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
      "use_my_location": "Usar mi ubicación",
      "start_my_journey": "Comenzar mi viaje",
      "history": "Historial", 
      "premium": "Premium",
      "inspiring_destinations": "Destinos inspiradores",
      "my_travel_history": "Mi Historial de Viaje",
      
      // Premium Modal
      "unlimited_access_exclusive": "Acceso ilimitado y funciones exclusivas",
      "exclusive_features_no_ads": "Funciones exclusivas + Sin anuncios",
      "try_premium": "Probar Premium",
      "no_ads": "Sin anuncios",
      "daily_itineraries": "Itinerarios diarios",
      "offline_access": "Acceso sin conexión",
      "advanced_ai_recommendations": "Recomendaciones de IA avanzadas", 
      "per_month": "/mes",
      "per_year": "/año",
      "savings": "-30%",
      "maybe_later": "Tal vez más tarde",
      
      // Toast Messages
      "login_successful": "¡Inicio de sesión exitoso!",
      "logout_successful": "Sesión cerrada con éxito",
      "connection_error": "Error de conexión",
      "rating_error": "Error al enviar calificación",
      "premium_activated": "Suscripción Premium activada",
      "subscription_error": "Error de suscripción", 
      "update_error": "Error de actualización",
      
      // Months
      "january": "Enero", "february": "Febrero", "march": "Marzo", "april": "Abril",
      "may": "Mayo", "june": "Junio", "july": "Julio", "august": "Agosto",
      "september": "Septiembre", "october": "Octubre", "november": "Noviembre", "december": "Diciembre",
      
      // AI Recommendations
      "ai_recommendations": "Recomendaciones IA",
      "tagline": "Descubre experiencias únicas adaptadas a tus deseos de viaje",
      "where_travel": "¿Dónde te gustaría viajar?",
      "enter_destination": "Ingresa tu destino soñado o usa tu ubicación",
      "destination_placeholder": "Ej: París, Francia o Tokio, Japón",
      "use_location": "Usar mi ubicación",
      "continue_adventure": "Continuar la aventura",
      "new_search": "Nueva búsqueda",
      
      // Profile Page Elements
      "tell_about_you": "Háblanos de ti",
      "personalize_experience": "Personalicemos tu experiencia de viaje",
      "number_travelers": "Número de viajeros",
      "travel_with_children": "¿Viajas con niños?",
      "yes": "Sí",
      "no": "No",
      "interests": "Intereses (selección múltiple)",
      "discover_activities": "Descubrir mis actividades",
      
      // Traveler Types
      "travel_type": "Tipo de viaje",
      "solo": "Solo",
      "couple": "Pareja",
      "family": "Familia",
      "group": "Grupo",
      
      // Transport Mode
      "preferred_transport": "Modo de transporte preferido",
      
      // Sidebar Information
      "cultural_tips": "Consejos culturales",
      "cost_of_living": "Costo de vida",
      "currency": "Moneda",
      "tipping": "Propinas",
      "good_to_know": "Bueno saber",
      "overall": "General",
      "restaurants": "Restaurantes",
      "housing": "Vivienda",
      "cost_data_unavailable": "Datos de costo no disponibles",
      "destination_info_loading": "Cargando información del destino...",
      
      // Transport Modes
      "walking": "Caminando",
      "cycling": "Ciclismo",
      "driving": "Conduciendo",
      "transit": "Transporte",
      
      // Interest Categories  
      "culture_heritage": "Cultura y Patrimonio",
      "gastronomy_drinks": "Gastronomía y Bebidas",
      "nature_outdoors": "Naturaleza y Aire Libre",
      "sports_adventure": "Deportes y Aventura", 
      "relaxation_wellness": "Relajación y Bienestar",
      "nightlife_entertainment": "Vida Nocturna y Entretenimiento",
      "family_children": "Familia y Niños",
      "shopping_lifestyle": "Compras y Estilo de Vida",
      "local_experiences": "Experiencias Locales e Inmersivas",
      "new_traveler_profiles": "Nuevos Perfiles de Viajeros",
      
      // Weather Terms
      "weather": "Clima",
      "humidity": "Humedad",
      "wind": "Viento",
      "forecast": "Pronóstico", 
      "today": "Hoy",
      "tomorrow": "Mañana",
      "day_after_tomorrow": "Pasado mañana",
      "annual_climate": "Clima anual",
      "best_months": "Mejores meses",
      "rainy_season": "Época de lluvias",
      "temperatures": "Temperaturas",
      "summer": "Verano", 
      "winter": "Invierno",
      "rainy": "Lluvioso",
      "sunny": "Soleado",
      "cloudy": "Nublado",
      "partly_cloudy": "Parcialmente nublado",
      
      // Weather Recommendations
      "weather_recommendations": "Recomendaciones del clima",
      "indoor_activities": "Favorece museos y actividades interiores",
      "light_clothing": "¡Perfecto para actividades al aire libre!",
      "warm_clothing": "No olvides tu ropa abrigada",
      "windproof_clothing": "Empaca ropa cortavientos",
      "local_time": "Hora local",
      "city_monument_visits": "Ideal para visitar ciudades y monumentos",
      
      // Interests
      "culture": "Cultura e Historia",
      "gastronomy": "Gastronomía",
      "sport": "Deporte y Aventura",
      "nature": "Naturaleza y Paisajes",
      "relaxation": "Relajación y Spa",
      "nightlife": "Vida Nocturna",
      
      // Results
      "personalized_activities": "Tus actividades personalizadas",
      "activities_found": "actividades encontradas",
      "generating_activities": "Generando tus actividades personalizadas...",
      "activity_locations": "Ubicaciones de actividades",
      "my_favorites": "Mis favoritos",
      "km_from_center": "km del centro de la ciudad",
      "add_to_favorites": "Agregar a favoritos",
      "remove_from_favorites": "Quitar de favoritos",
      "share": "Compartir",
      "rate_activity": "Calificar esta actividad",
      "book_now": "Reservar ahora",
      "book_with": "Reservar con",
      
      // Feedback
      "rate_experience": "Califica tu experiencia",
      "rate_stars": "Califica de 1 a 5 estrellas",
      "add_comment": "Agregar un comentario (opcional)",
      "comment_placeholder": "Comparte tu experiencia...",
      "submit_rating": "Enviar calificación",
      "average_rating": "Calificación promedio",
      "based_on_reviews": "basada en {count} reseñas",
      
      // Errors
      "error_destination": "Por favor ingresa un destino",
      "error_interests": "Por favor selecciona al menos un interés",
      "error_geolocation": "Geolocalización no disponible",
      "error_loading": "Error al cargar actividades",
      
      // Success messages
      "location_detected": "¡Ubicación detectada!",
      "added_to_favorites": "Agregado a favoritos",
      "removed_from_favorites": "Quitado de favoritos",
      "rating_submitted": "¡Calificación enviada!",
      "link_copied": "Enlace copiado al portapapeles",
      
      // Share
      "share_activity": "Compartir esta actividad",
      "share_via_email": "Compartir por email",
      "share_via_facebook": "Compartir en Facebook",
      "share_via_twitter": "Compartir en Twitter",
      "share_via_whatsapp": "Compartir en WhatsApp",
      "copy_link": "Copiar enlace",
      
      // Exclusive Tips
      "exclusive_tips": "Nuestros consejos exclusivos",
      "exclusive_tips_button": "🌟 Consejos Exclusivos",
      "detailed_data_visualizations": "Datos detallados y visualizaciones",
      "current_conditions": "Condiciones actuales",
      "detailed_indices": "Índices detallados",
      "comparison_to_france": "Comparación con Francia",
      "more_expensive": "Más caro",
      "less_expensive": "Menos caro",
      "excellent": "Excelente",
      "loading_exclusive_tips": "Cargando consejos exclusivos...",
      "back_to_activities": "Volver a actividades",
      
      // Loading messages
      "generating_activities": "Generando...",
      "ai_analysis": "Análisis IA",
      "hd_images": "Imágenes HD", 
      "finalization": "Finalización",
      "generating_personalized_activities": "🧠 Generando actividades personalizadas...",
      "ai_analysis_step": "🧠 Análisis IA",
      "hd_images_step": "🖼️ Imágenes HD", 
      "finalization_step": "✨ Finalización",
      // Additional Missing Translations
      "searching_in_progress": "Buscando...",
      "no_suggestions_found": "💡 No se encontraron sugerencias",
      "can_type_any_destination": "Puedes escribir cualquier destino y presionar Enter",
      "world_atlas": "🌍 ATLAS MUNDIAL: 1.2+ millones de ciudades • Búsqueda inteligente",
      "recent_searches": "Búsquedas Recientes",
      "hello_user": "Hola, {name}",
      "logout_button": "Cerrar sesión",
      "my_favorites_count": "Mis Favoritos ({count})",
      "activities_count_found": "{count} actividades encontradas",
      "search_date": "el {date}",
      
      // Credits and Premium System
      "credits": "Créditos",
      "remaining_credits": "Créditos restantes",
      "credit_system": "Sistema de créditos",
      "free_user": "Usuario gratuito",
      "premium_user": "Usuario Premium",
      "upgrade_to_premium": "Actualizar a Premium",
      "buy_credits": "Comprar créditos",
      "credits_needed": "Créditos necesarios: {count}",
      "insufficient_credits": "Créditos insuficientes",
      "credits_consumed": "{count} créditos consumidos",
      "refill_credits": "Recargar créditos",
      "credits_balance": "Saldo: {count} créditos",
      "daily_free_credits": "Créditos gratuitos diarios",
      "credits_recharged": "¡Créditos recargados!",
      "premium_unlimited": "Premium: ilimitado",
      
      // Traducciones faltantes identificadas en capturas de pantalla
      "ttt_boutique": "Tienda TTT",
      "choose_your_pack": "Elige tu paquete:",
      "ttt_remaining": "TTT restantes",
      "renewal_in_days": "Renovación en {days} días",
      "free_ttt_bonus": "TTT gratuitos",
      "one_search_one_ttt": "1 búsqueda = 1 TTT consumido",
      "buy_credits": "Comprar créditos",
      "unlimited_access": "Acceso ilimitado",
      "start_my_journey": "Comenzar mi viaje",
      "searches": "búsquedas",
      "buy_ttt_credits": "Comprar {amount} créditos TTT",
      "popular": "Popular",
      "off_beaten_path_title": "Fuera de lo común",
      "premium_categories_selected": "Categorías Premium ({count} seleccionadas)",
      "selected": "seleccionadas",
      // Premium Advanced Search - Extended translations
      "show_only_authentic_local_experiences": "Mostrar solo experiencias auténticas y locales",
      "algorithm_identifies_unique_activities": "Nuestro algoritmo identifica actividades únicas, menos turísticas y más auténticas",
      "subcategories": "subcategorías",
      
      // All Premium Categories and Subcategories
      "museums_exhibitions": "Museos y exposiciones",
      "historical_monuments": "Monumentos históricos",
      "architecture": "Arquitectura",
      "art_design": "Arte y diseño",
      "local_history": "Historia local",
      "religion_spirituality": "Religión y espiritualidad",
      "geek_pop_culture": "Cultura geek / pop",
      
      "local_restaurants": "Restaurantes locales",
      "street_food": "Comida callejera",
      "wines_vineyards": "Vinos y viñedos",
      "craft_beers_breweries": "Cervezas artesanales / cervecerías",
      "local_cooking_classes": "Clases de cocina local",
      "traditional_markets": "Mercados tradicionales",
      
      "hiking_trekking": "Senderismo / trekking",
      "natural_parks": "Parques naturales",
      "beaches": "Playas",
      "mountains_skiing": "Montañas y esquí",
      "wildlife_observation": "Observación de fauna / safaris",
      "gardens_botanical": "Jardines y botánica",
      "ecotourism": "Ecoturismo",
      
      "biking_mountain_biking": "Ciclismo / mountain bike",
      "surf_water_sports": "Surf / deportes acuáticos",
      "diving_snorkeling": "Buceo / snorkel",
      "rock_climbing": "Escalada en roca",
      "ski_snowboard": "Esquí / snowboard",
      "kayak_rafting": "Kayak / rafting",
      "paragliding_aerial": "Parapente / actividades aéreas",
      "running_urban_jogging": "Correr / jogging urbano",
      
      "spa_thermal_baths": "Spa y termas",
      "yoga_meditation": "Yoga y meditación",
      "wellness_retreats": "Retiros de bienestar",
      "river_cruises": "Cruceros fluviales",
      "private_beaches": "Playas privadas / relajación costera",
      
      "bars_pubs": "Bares y pubs",
      "clubs_nightlife": "Clubes y vida nocturna",
      "concerts_festivals": "Conciertos y festivales",
      "theater_shows": "Teatro y espectáculos",
      "casinos": "Casinos",
      
      "zoos_aquariums": "Zoológicos y acuarios",
      "amusement_parks": "Parques de atracciones",
      "creative_workshops_kids": "Talleres creativos para niños",
      "play_areas_educational": "Áreas de juego y actividades educativas",
      
      "local_boutiques": "Boutiques locales",
      "shopping_centers": "Centros comerciales",
      "crafts_souvenirs": "Artesanías y recuerdos",
      "luxury_fashion": "Lujo y moda",
      
      "traditional_villages": "Pueblos tradicionales",
      "local_guided_tours": "Tours guiados locales",
      "classes_language_crafts": "Clases (idioma, artesanía, danza)",
      "volunteering_solidarity": "Voluntariado y turismo solidario",
      
      "digital_nomads": "Nómadas digitales (espacios de coworking, cafés conectados)",
      "sustainable_experiences": "Experiencias sostenibles / responsables",
      "photography_trips": "Viajes fotográficos",
      "road_trips": "Viajes por carretera (coche, furgoneta, moto)",
      
      // Weather & Climate translations
      "monthly_temperatures_precipitation": "Temperaturas y precipitaciones mensuales",
      "annual_climate_overview_title": "Resumen climático anual",
      "temperature_label": "Temperatura",
      "precipitation_label": "Precipitación",
      "heavy_precipitation_period": "Período de precipitaciones intensas",
      "ideal_visiting_conditions": "Condiciones ideales para visitar",
      
      // Cost of Living translations
      "cost_of_living_comparison": "Costo de vida: {city} vs Francia",
      "city_is_cheaper": "{city} es más barato",
      "vs_france": "vs Francia",
      "category_comparison": "Comparación por categoría",
      "accommodation": "Alojamiento",
      "groceries": "Compras",
      
      // Cultural Tips translations
      "italian_language": "Italiano",
      "round_up_tip_restaurants": "Redondear la cuenta, 10% en restaurantes",
      "respect_historical_sites": "Respetar sitios históricos y monumentos",
      "lunch_break_riposo": "Pausa para almorzar (riposo) 13-16h muchos lugares cierran",
      "dinner_late_after_8pm": "La cena suele ser tarde, después de las 20h",
      "food_football_enthusiasts": "Entusiastas de la comida y el fútbol",
      
      // Safety Tips translations
      "beware_pickpockets_attractions": "Cuidado con carteristas cerca de atracciones principales",
      "beware_tourist_scams": "Cuidado con estafadores alrededor de sitios turísticos",
      "emergency_number": "Número de emergencia: 112",
      "exclusive_premium": "Exclusivo Premium",
      "upgrade_to_premium_unlimited": "¡O actualízate a Premium para acceso ilimitado!",
      
      // Modos de transporte específicos
      "on_foot": "A pie",
      "bike": "Bicicleta",
      "car": "Coche",
      "transport": "Transporte",
      
      // Categorías de interés
      "interests_multiple_selection": "Intereses (selección múltiple)",
      "culture_heritage": "Cultura e Historia",
      "gastronomy_drinks": "Gastronomía y Bebidas",
      "nature_outdoors": "Naturaleza y Aire Libre",
      "sports_adventure": "Deportes y Aventura",
      "relaxation_wellness": "Relajación y Bienestar",
      "nightlife_entertainment": "Vida Nocturna y Entretenimiento",
      "family_children": "Familia e Hijos",
      "shopping_lifestyle": "Compras y Estilo de Vida",
      "local_immersive_experiences": "Experiencias Locales e Inmersivas",
      "new_traveler_profiles": "Nuevos Perfiles de Viajero",
      
      // Búsqueda Avanzada Premium
      "premium_advanced_search": "Búsqueda Avanzada Premium",
      "advanced_filters_off_beaten_path": "Filtros avanzados y experiencias fuera de lo común",
      "discover_my_activities": "Descubrir mis actividades",
      
      // Debug (para ocultar en producción)
      "debug_account_reset": "Debug - Restablecer Cuenta",
      "premium_test_development": "Prueba Premium - Desarrollo",
      "reset_my_account": "Restablecer mi cuenta",
      "account_reset_description": "Restablece la cuenta a: 0 TTT, sin Premium, historial borrado",
      
      // Monetización
      "monetization": "Monetización",
      "pricing": "Precios",
      "free_plan": "Plan Gratuito",
      "premium_plan": "Plan Premium",
      "ttt_per_search": "TTT por búsqueda",
      "unlimited_searches": "Búsquedas ilimitadas",
      "priority_support": "Soporte prioritario",
      "advanced_features": "Características avanzadas",
      "choose_plan": "Elegir este plan",
      "current_plan": "Plan actual",
      "upgrade_now": "Actualizar a Premium ahora",
      "initially": "inicialmente",
      "basic_features": "Características básicas"
    }
  },
  de: {
    // === FILTRES PREMIUM - CATÉGORIES PRINCIPALES (10 CATÉGORIES) ===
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
    
    // === SOUS-CATÉGORIES PREMIUM COMPLÈTES (54 SOUS-CATÉGORIES) ===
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
    "premium.street_food": "Straßenessen",
    "premium.wines_vineyards": "Weine & Weinberge",
    "premium.craft_beers_breweries": "Craft-Biere / Brauereien",
    "premium.cooking_classes": "Lokale Kochkurse",
    "premium.traditional_markets": "Traditionelle Märkte",
    
    // Natur & Outdoor (7 Unterkategorien)
    "premium.hiking_trekking": "Wandern / Trekking",
    "premium.natural_parks": "Naturparks",
    "premium.beaches": "Strände",
    "premium.mountains_skiing": "Berge & Ski",
    "premium.wildlife_safaris": "Wildtierbeobachtung / Safaris",
    "premium.gardens_botanic": "Gärten & Botanik",
    "premium.ecotourism": "Ökotourismus",
    
    // Sport & Abenteuer (8 Unterkategorien)
    "premium.cycling_mountain_biking": "Radfahren / Mountainbiking",
    "premium.surfing_water_sports": "Surfen / Wassersport",
    "premium.diving_snorkeling": "Tauchen / Schnorcheln",
    "premium.climbing": "Klettern",
    "premium.skiing_snowboarding": "Ski / Snowboard",
    "premium.kayaking_rafting": "Kajak / Rafting",
    "premium.paragliding_aerial": "Paragliding / Luftaktivitäten",
    "premium.running_urban_jogging": "Laufen / Urban Jogging",
    
    // Entspannung & Wellness (5 Unterkategorien)
    "premium.spas_thermal": "Spas & Thermalbäder",
    "premium.yoga_meditation": "Yoga & Meditation",
    "premium.wellness_retreats": "Wellness-Retreats",
    "premium.river_cruises": "Flusskreuzfahrten",
    "premium.private_beaches": "Privatstrände / Entspannung am Meer",
    
    // Nachtleben & Unterhaltung (5 Unterkategorien)
    "premium.bars_pubs": "Bars & Pubs",
    "premium.clubs_discotheques": "Clubs & Diskotheken",
    "premium.concerts_festivals": "Konzerte & Festivals",
    "premium.theater_shows": "Theater & Shows",
    "premium.casinos": "Casinos",
    
    // Familie & Kinder (4 Unterkategorien)
    "premium.zoos_aquariums": "Zoos & Aquarien",
    "premium.amusement_parks": "Freizeitparks",
    "premium.creative_workshops": "Kreativ-Workshops für Kinder",
    "premium.playgrounds_educational": "Spielplätze & Bildungsaktivitäten",
    
    // Shopping & Lifestyle (4 Unterkategorien)
    "premium.local_boutiques": "Lokale Boutiquen",
    "premium.shopping_centers": "Einkaufszentren",
    "premium.crafts_souvenirs": "Handwerk & Souvenirs",
    "premium.luxury_fashion": "Luxus & Mode",
    
    // Lokale & immersive Erfahrungen (4 Unterkategorien)
    "premium.traditional_villages": "Traditionelle Dörfer",
    "premium.local_guided_tours": "Lokale geführte Touren",
    "premium.classes_workshops": "Kurse (Sprache, Handwerk, Tanz)",
    "premium.volunteering_solidarity": "Freiwilligenarbeit & Solidaritätstourismus",
    
    // Neue Reiseprofile (4 Unterkategorien)
    "premium.digital_nomads": "Digitale Nomaden (Coworking-Spaces, vernetzte Cafés)",
    "premium.sustainable_experiences": "Nachhaltige / verantwortliche Erfahrungen",
    "premium.photography_tours": "Fototouren",
    "premium.road_trips": "Road Trips (Auto, Van, Motorrad)",
    
    // Traductions communes
    "home.title": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
    "home.subtitle": "Wohin möchten Sie reisen?",
    "ttt.boutique": "TTT-Shop", 
    "ttt.remaining": "Verbleibende TTT",
      
      // Navigation & Homepage
      "login": "Anmelden",
      "logout": "Abmelden",
      "discover_unique_experiences": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
      "use_my_location": "Meinen Standort verwenden",
      "start_my_journey": "Meine Reise beginnen",
      "history": "Verlauf",
      "premium": "Premium", 
      "inspiring_destinations": "Inspirierende Reiseziele",
      "my_travel_history": "Meine Reisegeschichte",
      
      // Premium Modal
      "unlimited_access_exclusive": "Unbegrenzter Zugang und exklusive Funktionen",
      "exclusive_features_no_ads": "Exklusive Funktionen + Keine Werbung",
      "try_premium": "Premium testen",
      "no_ads": "Keine Werbung",
      "daily_itineraries": "Tägliche Reisepläne",
      "offline_access": "Offline-Zugang",
      "advanced_ai_recommendations": "Erweiterte KI-Empfehlungen",
      "per_month": "/Monat", 
      "per_year": "/Jahr",
      "savings": "-30%",
      "maybe_later": "Vielleicht später",
      
      // Toast Messages
      "login_successful": "Anmeldung erfolgreich!",
      "logout_successful": "Erfolgreich abgemeldet",
      "connection_error": "Verbindungsfehler",
      "rating_error": "Fehler beim Senden der Bewertung", 
      "premium_activated": "Premium-Abonnement aktiviert",
      "subscription_error": "Abonnement-Fehler",
      "update_error": "Aktualisierungsfehler",
      
      // Months
      "january": "Januar", "february": "Februar", "march": "März", "april": "April",
      "may": "Mai", "june": "Juni", "july": "Juli", "august": "August",
      "september": "September", "october": "Oktober", "november": "November", "december": "Dezember",
      
      // AI Recommendations
      "ai_recommendations": "KI-Empfehlungen",
      "tagline": "Entdecken Sie einzigartige Erlebnisse, die auf Ihre Reisewünsche zugeschnitten sind",
      "where_travel": "Wohin möchten Sie reisen?",
      "enter_destination": "Geben Sie Ihr Traumziel ein oder verwenden Sie Ihren Standort",
      "destination_placeholder": "Z.B.: Paris, Frankreich oder Tokyo, Japan",
      "use_location": "Meinen Standort verwenden",
      "continue_adventure": "Abenteuer fortsetzen",
      "new_search": "Neue Suche",
      
      // Profile Page Elements
      "tell_about_you": "Erzählen Sie uns von sich",
      "personalize_experience": "Lassen Sie uns Ihr Reiseerlebnis personalisieren",
      "number_travelers": "Anzahl der Reisenden",
      "travel_with_children": "Reisen Sie mit Kindern?",
      "yes": "Ja",
      "no": "Nein",
      "interests": "Interessen (Mehrfachauswahl)",
      "discover_activities": "Meine Aktivitäten entdecken",
      
      // Traveler Types
      "travel_type": "Reiseart",
      "solo": "Solo",
      "couple": "Paar",
      "family": "Familie",
      "group": "Gruppe",
      
      // Transport Mode
      "preferred_transport": "Bevorzugtes Transportmittel",
      
      // Sidebar Information
      "cultural_tips": "Kulturelle Tipps",
      "cost_of_living": "Lebenshaltungskosten",
      "currency": "Währung",
      "tipping": "Trinkgeld",
      "good_to_know": "Gut zu wissen",
      "overall": "Gesamt",
      "restaurants": "Restaurants",
      "housing": "Wohnen",
      "cost_data_unavailable": "Kostendaten nicht verfügbar",
      "destination_info_loading": "Zielinformationen werden geladen...",
      
      // Transport Modes
      "walking": "Zu Fuß", 
      "cycling": "Fahrrad",
      "driving": "Auto",
      "transit": "Öffentliche Verkehrsmittel",
      
      // Interest Categories
      "culture_heritage": "Kultur & Erbe",
      "gastronomy_drinks": "Gastronomie & Getränke",
      "nature_outdoors": "Natur & Outdoor",
      "sports_adventure": "Sport & Abenteuer",
      "relaxation_wellness": "Entspannung & Wellness", 
      "nightlife_entertainment": "Nachtleben & Unterhaltung",
      "family_children": "Familie & Kinder",
      "shopping_lifestyle": "Shopping & Lifestyle",
      "local_experiences": "Lokale & Immersive Erfahrungen",
      "new_traveler_profiles": "Neue Reisende Profile",
      
      // Weather Terms
      "weather": "Wetter",
      "humidity": "Luftfeuchtigkeit",
      "wind": "Wind",
      "forecast": "Vorhersage",
      "today": "Heute", 
      "tomorrow": "Morgen",
      "day_after_tomorrow": "Übermorgen",
      "annual_climate": "Jahresklima",
      "best_months": "Beste Monate",
      "rainy_season": "Regenzeit",
      "temperatures": "Temperaturen",
      "summer": "Sommer",
      "winter": "Winter",
      "rainy": "Regnerisch",
      "sunny": "Sonnig", 
      "cloudy": "Bewölkt",
      "partly_cloudy": "Teilweise bewölkt",
      
      // Weather Recommendations
      "weather_recommendations": "Wetterempfehlungen",
      "indoor_activities": "Bevorzugen Sie Museen und Indoor-Aktivitäten",
      "light_clothing": "Perfekt für Outdoor-Aktivitäten!",
      "warm_clothing": "Vergessen Sie nicht Ihre warme Kleidung",
      "windproof_clothing": "Packen Sie winddichte Kleidung ein",
      "local_time": "Ortszeit",
      "city_monument_visits": "Ideal für Stadtbesichtigungen und Sehenswürdigkeiten",
      
      // Interests
      "culture": "Kultur & Geschichte",
      "gastronomy": "Gastronomie",
      "sport": "Sport & Abenteuer",
      "nature": "Natur & Landschaften",
      "relaxation": "Entspannung & Spa",
      "nightlife": "Nachtleben",
      
      // Results
      "personalized_activities": "Ihre personalisierten Aktivitäten",
      "activities_found": "Aktivitäten gefunden",
      "generating_activities": "Generiere Ihre personalisierten Aktivitäten...",
      "activity_locations": "Aktivitätenstandorte",
      "my_favorites": "Meine Favoriten",
      "km_from_center": "km vom Stadtzentrum",
      "add_to_favorites": "Zu Favoriten hinzufügen",
      "remove_from_favorites": "Aus Favoriten entfernen",
      "share": "Teilen",
      "rate_activity": "Diese Aktivität bewerten",
      "book_now": "Jetzt buchen",
      "book_with": "Buchen mit",
      
      // Feedback
      "rate_experience": "Bewerten Sie Ihr Erlebnis",
      "rate_stars": "Bewerten Sie von 1 bis 5 Sternen",
      "add_comment": "Einen Kommentar hinzufügen (optional)",
      "comment_placeholder": "Teilen Sie Ihr Erlebnis...",
      "submit_rating": "Bewertung senden",
      "average_rating": "Durchschnittliche Bewertung",
      "based_on_reviews": "basierend auf {count} Bewertungen",
      
      // Errors
      "error_destination": "Bitte geben Sie ein Ziel ein",
      "error_interests": "Bitte wählen Sie mindestens ein Interesse aus",
      "error_geolocation": "Geolocation nicht verfügbar",
      "error_loading": "Fehler beim Laden der Aktivitäten",
      
      // Success messages
      "location_detected": "Standort erkannt!",
      "added_to_favorites": "Zu Favoriten hinzugefügt",
      "removed_from_favorites": "Aus Favoriten entfernt",
      "rating_submitted": "Bewertung gesendet!",
      "link_copied": "Link in die Zwischenablage kopiert",
      
      // Share
      "share_activity": "Diese Aktivität teilen",
      "share_via_email": "Per E-Mail teilen",
      "share_via_facebook": "Auf Facebook teilen",
      "share_via_twitter": "Auf Twitter teilen",
      "share_via_whatsapp": "Auf WhatsApp teilen",
      "copy_link": "Link kopieren",
      
      // Exclusive Tips
      "exclusive_tips": "Unsere exklusiven Tipps",
      "exclusive_tips_button": "🌟 Exklusive Tipps",
      "detailed_data_visualizations": "Detaillierte Daten und Visualisierungen",
      "current_conditions": "Aktuelle Bedingungen",
      "detailed_indices": "Detaillierte Indizes",
      "comparison_to_france": "Vergleich zu Frankreich",
      "more_expensive": "Teurer",
      "less_expensive": "Günstiger",
      "excellent": "Ausgezeichnet",
      "loading_exclusive_tips": "Exklusive Tipps werden geladen...",
      "back_to_activities": "Zurück zu Aktivitäten",
      
      // Loading messages  
      "generating_activities": "Generierung läuft...",
      "ai_analysis": "KI-Analyse",
      "hd_images": "HD-Bilder", 
      "finalization": "Fertigstellung",
      "generating_personalized_activities": "🧠 Generierung personalisierter Aktivitäten...",
      "ai_analysis_step": "🧠 KI-Analyse",
      "hd_images_step": "🖼️ HD-Bilder", 
      "finalization_step": "✨ Fertigstellung",
      
      // Additional Missing Translations
      "searching_in_progress": "Suche läuft...",
      "no_suggestions_found": "💡 Keine Vorschläge gefunden",
      "can_type_any_destination": "Sie können jedes Ziel eingeben und Enter drücken",
      "world_atlas": "🌍 WELTATLAS: 1.2+ Millionen Städte • Intelligente Suche",
      "recent_searches": "Letzte Suchen",
      "hello_user": "Hallo, {name}",
      "logout_button": "Abmelden",
      "my_favorites_count": "Meine Favoriten ({count})",
      "activities_count_found": "{count} Aktivitäten gefunden",
      "search_date": "am {date}",
      
      // Credits and Premium System
      "credits": "Credits",
      "remaining_credits": "Verbleibende Credits",
      "credit_system": "Credit-System",
      "free_user": "Kostenloser Benutzer",
      "premium_user": "Premium-Benutzer",
      "upgrade_to_premium": "Auf Premium upgraden",
      "buy_credits": "Credits kaufen",
      "credits_needed": "Benötigte Credits: {count}",
      "insufficient_credits": "Unzureichende Credits",
      "credits_consumed": "{count} Credits verbraucht",
      "refill_credits": "Credits aufladen",
      "credits_balance": "Guthaben: {count} Credits",
      "daily_free_credits": "Täglich kostenlose Credits",
      "credits_recharged": "Credits aufgeladen!",
      "premium_unlimited": "Premium: unbegrenzt",
      
      // Fehlende Übersetzungen aus Screenshots identifiziert
      "ttt_boutique": "TTT-Shop",
      "choose_your_pack": "Wählen Sie Ihr Paket:",
      "ttt_remaining": "Verbleibende TTT",
      "renewal_in_days": "Erneuerung in {days} Tagen",
      "free_ttt_bonus": "kostenlose TTT",
      "one_search_one_ttt": "1 Suche = 1 TTT verbraucht",
      "buy_credits": "Credits kaufen",
      "unlimited_access": "Unbegrenzter Zugang",
      "start_my_journey": "Meine Reise beginnen",
      "searches": "Suchen",
      "buy_ttt_credits": "{amount} TTT-Credits kaufen",
      "popular": "Beliebt",
      "off_beaten_path_title": "Abseits der ausgetretenen Pfade",
      "premium_categories_selected": "Premium-Kategorien ({count} ausgewählt)",
      "selected": "ausgewählt",
      // Premium Advanced Search - Extended translations
      "show_only_authentic_local_experiences": "Nur authentische und lokale Erfahrungen anzeigen",
      "algorithm_identifies_unique_activities": "Unser Algorithmus identifiziert einzigartige, weniger touristische und authentischere Aktivitäten",
      "subcategories": "Unterkategorien",
      
      // All Premium Categories and Subcategories
      "museums_exhibitions": "Museen & Ausstellungen",
      "historical_monuments": "Historische Denkmäler",
      "architecture": "Architektur",
      "art_design": "Kunst & Design",
      "local_history": "Lokale Geschichte",
      "religion_spirituality": "Religion & Spiritualität",
      "geek_pop_culture": "Geek / Pop Kultur",
      
      "local_restaurants": "Lokale Restaurants",
      "street_food": "Straßenessen",
      "wines_vineyards": "Weine & Weinberge",
      "craft_beers_breweries": "Craft-Biere / Brauereien",
      "local_cooking_classes": "Lokale Kochkurse",
      "traditional_markets": "Traditionelle Märkte",
      
      "hiking_trekking": "Wandern / Trekking",
      "natural_parks": "Naturparks",
      "beaches": "Strände",
      "mountains_skiing": "Berge & Ski",
      "wildlife_observation": "Wildtierbeobachtung / Safaris",
      "gardens_botanical": "Gärten & Botanik",
      "ecotourism": "Ökotourismus",
      
      "biking_mountain_biking": "Radfahren / Mountainbiking",
      "surf_water_sports": "Surfen / Wassersport",
      "diving_snorkeling": "Tauchen / Schnorcheln",
      "rock_climbing": "Klettern",
      "ski_snowboard": "Ski / Snowboard",
      "kayak_rafting": "Kajak / Rafting",
      "paragliding_aerial": "Paragliding / Luftaktivitäten",
      "running_urban_jogging": "Laufen / Urban Jogging",
      
      "spa_thermal_baths": "Spa & Thermalbäder",
      "yoga_meditation": "Yoga & Meditation",
      "wellness_retreats": "Wellness-Retreats",
      "river_cruises": "Flusskreuzfahrten",
      "private_beaches": "Privatstrände / Entspannung am Meer",
      
      "bars_pubs": "Bars & Pubs",
      "clubs_nightlife": "Clubs & Nachtleben",
      "concerts_festivals": "Konzerte & Festivals",
      "theater_shows": "Theater & Shows",
      "casinos": "Casinos",
      
      "zoos_aquariums": "Zoos & Aquarien",
      "amusement_parks": "Freizeitparks",
      "creative_workshops_kids": "Kreativ-Workshops für Kinder",
      "play_areas_educational": "Spielbereiche & Bildungsaktivitäten",
      
      "local_boutiques": "Lokale Boutiquen",
      "shopping_centers": "Einkaufszentren",
      "crafts_souvenirs": "Handwerk & Souvenirs",
      "luxury_fashion": "Luxus & Mode",
      
      "traditional_villages": "Traditionelle Dörfer",
      "local_guided_tours": "Lokale geführte Touren",
      "classes_language_crafts": "Kurse (Sprache, Handwerk, Tanz)",
      "volunteering_solidarity": "Freiwilligenarbeit & Solidaritätstourismus",
      
      "digital_nomads": "Digitale Nomaden (Coworking-Spaces, vernetzte Cafés)",
      "sustainable_experiences": "Nachhaltige / verantwortliche Erfahrungen",
      "photography_trips": "Fotoreisen",
      "road_trips": "Road Trips (Auto, Van, Motorrad)",
      
      // Weather & Climate translations
      "monthly_temperatures_precipitation": "Monatliche Temperaturen und Niederschlag",
      "annual_climate_overview_title": "Jährliche Klimaübersicht",
      "temperature_label": "Temperatur",
      "precipitation_label": "Niederschlag",
      "heavy_precipitation_period": "Periode starker Niederschläge",
      "ideal_visiting_conditions": "Ideale Besuchsbedingungen",
      
      // Cost of Living translations
      "cost_of_living_comparison": "Lebenshaltungskosten: {city} vs Frankreich",
      "city_is_cheaper": "{city} ist günstiger",
      "vs_france": "vs Frankreich",
      "category_comparison": "Kategorienvergleich",
      "accommodation": "Unterkunft",
      "groceries": "Lebensmittel",
      
      // Cultural Tips translations
      "italian_language": "Italienisch",
      "round_up_tip_restaurants": "Aufrunden der Rechnung, 10% in Restaurants",
      "respect_historical_sites": "Respektieren Sie historische Stätten und Denkmäler",
      "lunch_break_riposo": "Mittagspause (riposo) 13-16 Uhr viele Orte schließen",
      "dinner_late_after_8pm": "Das Abendessen ist normalerweise spät, nach 20 Uhr",
      "food_football_enthusiasts": "Essen- und Fußball-Enthusiasten",
      
      // Safety Tips translations
      "beware_pickpockets_attractions": "Vorsicht vor Taschendieben bei Hauptattraktionen",
      "beware_tourist_scams": "Hüten Sie sich vor Betrügern rund um Touristenorte",
      "emergency_number": "Notrufnummer: 112",
      "exclusive_premium": "Exklusiv Premium",
      "upgrade_to_premium_unlimited": "Oder auf Premium für unbegrenzten Zugang upgraden!",
      
      // Spezifische Transportmodi
      "on_foot": "Zu Fuß",
      "bike": "Fahrrad",
      "car": "Auto",
      "transport": "Öffentliche Verkehrsmittel",
      
      // Interessenkategorien
      "interests_multiple_selection": "Interessen (Mehrfachauswahl)",
      "culture_heritage": "Kultur und Erbe",
      "gastronomy_drinks": "Gastronomie und Getränke",
      "nature_outdoors": "Natur und Outdoor",
      "sports_adventure": "Sport und Abenteuer",
      "relaxation_wellness": "Entspannung und Wellness",
      "nightlife_entertainment": "Nachtleben und Unterhaltung",
      "family_children": "Familie und Kinder",
      "shopping_lifestyle": "Shopping und Lifestyle",
      "local_immersive_experiences": "Lokale und immersive Erfahrungen",
      "new_traveler_profiles": "Neue Reiseprofile",
      
      // Premium Erweiterte Suche
      "premium_advanced_search": "Premium Erweiterte Suche",
      "advanced_filters_off_beaten_path": "Erweiterte Filter und abseits der Touristenpfade",
      "discover_my_activities": "Meine Aktivitäten entdecken",
      
      // Debug (in Produktion ausblenden)
      "debug_account_reset": "Debug - Konto zurücksetzen",
      "premium_test_development": "Premium Test - Entwicklung",
      "reset_my_account": "Mein Konto zurücksetzen",
      "account_reset_description": "Setzt Konto zurück auf: 0 TTT, kein Premium, gelöschte Historie",
      
      // Monetization
      "monetization": "Monetarisierung",
      "pricing": "Preisgestaltung",
      "free_plan": "Kostenloser Plan",
      "premium_plan": "Premium Plan",
      "ttt_per_search": "TTT pro Suche",
      "unlimited_searches": "Unbegrenzte Suchen",
      "priority_support": "Prioritärer Support",
      "advanced_features": "Erweiterte Funktionen",
      "choose_plan": "Diesen Plan wählen",
      "current_plan": "Aktueller Plan",
      "upgrade_now": "Jetzt auf Premium upgraden",
      "initially": "anfänglich",
      "basic_features": "Grundfunktionen"
    }
  }
};

import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Convertir nos traductions vers le format i18next
const resources = {
  fr: {
    translation: translations.fr
  },
  en: {
    translation: translations.en.translation
  },
  es: {
    translation: translations.es.translation || translations.fr // Fallback temporaire
  },
  de: {
    translation: translations.de.translation || translations.fr // Fallback temporaire
  }
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'fr', // Force le français par défaut pour TTT
    fallbackLng: 'fr', // Fallback vers français par défaut pour TTT
    debug: false,

    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;