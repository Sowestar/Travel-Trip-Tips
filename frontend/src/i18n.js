import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

const resources = {
  fr: {
    translation: {
      // Navigation & Homepage
      "login": "Se connecter",
      "logout": "Se déconnecter", 
      "discover_unique_experiences": "Découvrez des expériences uniques adaptées à vos envies de voyage",
      "use_my_location": "Utiliser ma position",
      "start_my_journey": "Commencer mon voyage",
      "history": "Historique",
      "premium": "Premium",
      "inspiring_destinations": "Destinations inspirantes",
      "my_travel_history": "Mon Historique de Voyage",
      
      // Premium Modal
      "unlimited_access_exclusive": "Accès illimité et fonctionnalités exclusives",
      "exclusive_features_no_ads": "Fonctionnalités exclusives + Sans publicité",
      "try_premium": "Essayer Premium",
      "no_ads": "Sans publicités",
      "daily_itineraries": "Itinéraires jour par jour", 
      "offline_access": "Accès hors ligne",
      "advanced_ai_recommendations": "Recommandations IA avancées",
      "per_month": "/mois",
      "per_year": "/an",
      "savings": "-30%",
      "maybe_later": "Peut-être plus tard",
      
      // Toast Messages
      "login_successful": "Connexion réussie !",
      "logout_successful": "Déconnecté avec succès", 
      "connection_error": "Erreur de connexion",
      "rating_error": "Erreur lors de l'envoi de la note",
      "premium_activated": "Abonnement Premium activé",
      "subscription_error": "Erreur lors de l'abonnement",
      "update_error": "Erreur lors de la mise à jour",
      
      // Months
      "january": "Janvier", "february": "Février", "march": "Mars", "april": "Avril",
      "may": "Mai", "june": "Juin", "july": "Juillet", "august": "Août", 
      "september": "Septembre", "october": "Octobre", "november": "Novembre", "december": "Décembre",
      
      // AI Recommendations
      "ai_recommendations": "Recommandations IA",
      "tagline": "Découvrez des expériences uniques adaptées à vos envies de voyage",
      "where_travel": "Où souhaitez-vous voyager ?",
      "enter_destination": "Entrez votre destination de rêve ou utilisez votre position",
      "destination_placeholder": "Ex: Paris, France ou Tokyo, Japon",
      "use_location": "Utiliser ma position",
      "continue_adventure": "Continuer l'aventure",
      "new_search": "Nouvelle recherche",
      
      // Profile Page Elements
      "tell_about_you": "Parlez-nous de vous",
      "personalize_experience": "Personnalisons votre expérience de voyage",
      "number_travelers": "Nombre de voyageurs",
      "travel_with_children": "Voyagez-vous avec des enfants ?",
      "yes": "Oui",
      "no": "Non",
      "interests": "Centres d'intérêt (sélection multiple)",
      "discover_activities": "Découvrir mes activités",
      
      // Traveler Types
      "travel_type": "Type de voyage",
      "solo": "Solo",
      "couple": "Couple", 
      "family": "Famille",
      "group": "Groupe",
      
      // Transport Mode
      "preferred_transport": "Mode de transport préféré",
      
      // Sidebar Information
      "cultural_tips": "Conseils culturels",
      "cost_of_living": "Coût de la vie",
      "currency": "Monnaie",
      "tipping": "Pourboires",
      "good_to_know": "À savoir",
      "overall": "Global",
      "restaurants": "Restaurants", 
      "housing": "Logement",
      "cost_data_unavailable": "Données de coût indisponibles",
      "destination_info_loading": "Informations de destination en cours de chargement...",
      
      // Transport Modes
      "walking": "À pied",
      "cycling": "Vélo", 
      "driving": "Voiture",
      "transit": "Transport",
      
      // Interest Categories
      "culture_heritage": "Culture & patrimoine",
      "gastronomy_drinks": "Gastronomie & boissons",  
      "nature_outdoors": "Nature & plein air",
      "sports_adventure": "Sport & aventure",
      "relaxation_wellness": "Détente & bien-être",
      "nightlife_entertainment": "Vie nocturne & divertissement",
      "family_children": "Famille & enfants",
      "shopping_lifestyle": "Shopping & lifestyle", 
      "local_experiences": "Expériences locales & immersives",
      "new_traveler_profiles": "Nouveaux profils de voyageurs",
      
      // Weather Terms
      "weather": "Météo",
      "humidity": "Humidité", 
      "wind": "Vent",
      "forecast": "Prévisions",
      "today": "Aujourd'hui",
      "tomorrow": "Demain", 
      "day_after_tomorrow": "Après-demain",
      "annual_climate": "Climat annuel",
      "best_months": "Meilleurs mois",
      "rainy_season": "Saison des pluies",
      "temperatures": "Températures",
      "summer": "Été",
      "winter": "Hiver",
      "rainy": "Pluvieux",
      "sunny": "Ensoleillé",
      "cloudy": "Nuageux", 
      "partly_cloudy": "Partiellement nuageux",
      
      // Weather Recommendations
      "weather_recommendations": "Recommandations météo",
      "indoor_activities": "Privilégiez les musées et activités intérieures",
      "light_clothing": "Parfait pour les activités en plein air !",
      "warm_clothing": "N'oubliez pas vos vêtements chauds",
      "windproof_clothing": "Prévoyez des vêtements coupe-vent",
      "local_time": "Heure locale",
      "city_monument_visits": "Idéal pour la visite des villes et monuments",
      
      // Interests
      "culture": "Culture & Histoire",
      "gastronomy": "Gastronomie",
      "sport": "Sport & Aventure", 
      "nature": "Nature & Paysages",
      "relaxation": "Détente & Spa",
      "nightlife": "Vie Nocturne",
      
      // Results
      "personalized_activities": "Vos activités personnalisées",
      "activities_found": "activités trouvées",
      "generating_activities": "Génération de vos activités personnalisées...",
      "activity_locations": "Localisation des activités",
      "my_favorites": "Mes favoris",
      "km_from_center": "km du centre-ville",
      "add_to_favorites": "Ajouter aux favoris",
      "remove_from_favorites": "Retirer des favoris",
      "share": "Partager",
      "rate_activity": "Noter cette activité",
      "book_now": "Réserver maintenant",
      "book_with": "Réserver avec",
      
      // Feedback
      "rate_experience": "Évaluez votre expérience",
      "rate_stars": "Notez de 1 à 5 étoiles",
      "add_comment": "Ajouter un commentaire (optionnel)",
      "comment_placeholder": "Partagez votre expérience...",
      "submit_rating": "Envoyer la note",
      "average_rating": "Note moyenne",
      "based_on_reviews": "basée sur {count} avis",
      
      // Errors
      "error_destination": "Veuillez entrer une destination",
      "error_interests": "Veuillez sélectionner au moins un centre d'intérêt",
      "error_geolocation": "Géolocalisation non disponible",
      "error_loading": "Erreur lors du chargement des activités",
      
      // Success messages
      "location_detected": "Position détectée !",
      "added_to_favorites": "Ajouté aux favoris",
      "removed_from_favorites": "Retiré des favoris",
      "rating_submitted": "Note enregistrée !",
      "link_copied": "Lien copié dans le presse-papier",
      
      // Share
      "share_activity": "Partager cette activité",
      "share_via_email": "Partager par email",
      "share_via_facebook": "Partager sur Facebook",
      "share_via_twitter": "Partager sur Twitter",
      "share_via_whatsapp": "Partager sur WhatsApp",
      "copy_link": "Copier le lien",
      
      // Exclusive Tips
      "exclusive_tips": "Nos conseils exclusifs",
      "detailed_data_visualizations": "Données détaillées et visualisations",
      "current_conditions": "Conditions actuelles",
      "detailed_indices": "Indices détaillés",
      "comparison_to_france": "Comparaison par rapport à la France",
      "more_expensive": "Plus cher",
      "less_expensive": "Moins cher",
      "excellent": "Excellent",
      "loading_exclusive_tips": "Chargement des conseils exclusifs...",
      "back_to_activities": "Retour aux activités",
      
      // Results Page & Activity Generation
      "personalized_activities": "Vos activités personnalisées",
      "activities_found": "activités trouvées",
      "generation_in_progress": "Génération en cours...",
      "personalizing_experience": "🧠 Personnalisation de votre expérience...",
      "ai_analysis": "Analyse IA",
      "hd_images": "Images HD",
      "finalization": "Finalisation",
      "optimized_performance": "Performance optimisée",
      "parallel_algorithms_text": "Nos algorithmes parallèles génèrent vos activités 3x plus rapidement avec des images ultra-pertinentes !",
      "exclusive_tips_button": "Nos conseils exclusifs 🌟",
      
      // Activity Details
      "duration": "Durée",
      "minutes": "minutes",
      "from": "À partir de",
      "book_now": "Réserver maintenant",
      "add_to_favorites": "Ajouter aux favoris",
      "remove_from_favorites": "Retirer des favoris",
      "rating": "Note",
      "distance": "Distance",
      "transportation": "Transport",
      "book_with": "Réserver avec",
      "view_on_map": "Voir sur la carte",
      "share_activity": "Partager cette activité",
      "add_to_google_maps": "Ajouter à Google Maps",
      
      // Loading Messages
      "generating_personalized_activities": "🧠 Génération des activités personnalisées...",
      "optimizing_images": "🖼️ Optimisation des images...",
      "activities_ready": "✅ Activités prêtes !",
      "error_loading": "Erreur lors du chargement",
      "loading_activities": "Chargement des activités...",
      "generation_in_progress": "Génération en cours...",
      "personalizing_experience": "🧠 Personnalisation de votre expérience...",
      "ai_analysis": "Analyse IA",
      "hd_images": "Images HD", 
      "finalization": "Finalisation",
      "optimized_performance": "Performance optimisée",
      "parallel_algorithms_text": "Nos algorithmes parallèles génèrent vos activités 3x plus rapidement avec des images ultra-pertinentes !",
      
      // Weather Details
      "current_conditions": "Conditions actuelles",
      "temperature": "Température",
      "condition": "Condition",
      "humidity": "Humidité",
      "wind": "Vent",
      "annual_climate_title": "Climat annuel",
      "monthly_temp_precipitation": "Températures et précipitations mois par mois",
      "forecast": "Prévisions",
      "today": "Aujourd'hui",
      "tomorrow": "Demain", 
      "day_after_tomorrow": "Après-demain",
      "climate_overview": "Aperçu climatique annuel",
      "ideal_conditions_visit": "Conditions idéales pour visiter",
      "heavy_precipitation_period": "Période de fortes précipitations",
      
      // Cost of Living Details
      "cost_comparison_vs": "vs",
      "cheaper": "moins cher",
      "more_expensive": "plus cher",
      "global_cost_comparison": "Comparaison globale du coût de la vie",
      "comparison_by_category": "Comparaison par catégorie",
      "global": "Global",
      "index": "Indice",
      "similar_price": "Prix similaire à la France",
      
      // Cultural Details
      "currency": "Devise",
      "language": "Langue",
      "tipping": "Pourboires",
      "good_to_know": "Bon à savoir",
      "safety_tips": "Conseils de sécurité",
      "local_currency": "Monnaie locale",
      "local_language": "Langue locale",
      "check_local_customs": "Se renseigner sur les coutumes locales",
      "observe_respect_customs": "Observer et respecter les coutumes locales",
      "be_open_respectful": "Être ouvert et respectueux des différences",
      "learn_history_culture": "Se renseigner sur l'histoire et la culture",
      "check_safety_recommendations": "Vérifier les recommandations de sécurité actuelles",
      "keep_emergency_contacts": "Garder les contacts d'urgence à portée",
      "stay_vigilant_tourist_areas": "Rester vigilant dans les zones touristiques",
      
      // Weather & Climate
      "weather": "Météo",
      "annual_climate": "Climat annuel",
      "forecast": "Prévisions",
      "humidity": "Humidité",
      "wind": "Vent",
      "temperatures": "Températures",
      "summer": "Été",
      "winter": "Hiver",
      "best_months": "Meilleurs mois",
      "rainy_season": "Saison des pluies",
      "safety_tips": "Conseils de sécurité",
      
      // Cost of Living
      "cost_of_living": "Coût de la vie",
      "overall": "Global",
      "restaurants": "Restaurants", 
      "housing": "Logement",
      "cost_data_unavailable": "Données de coût indisponibles",
      
      // Cultural Tips
      "cultural_tips": "Conseils culturels",
      "currency": "Devise",
      "tipping": "Pourboires",
      "good_to_know": "Bon à savoir",
      
      // Additional Missing Translations
      "searching_in_progress": "Recherche en cours...",
      "no_suggestions_found": "💡 Aucune suggestion trouvée",
      "can_type_any_destination": "Vous pouvez taper n'importe quelle destination et appuyer sur Entrée",
      "world_atlas": "🌍 ATLAS MONDIAL : 1.2+ million de villes • Recherche intelligente",
      "recent_searches": "Recherches Récentes",
      "hello_user": "Bonjour, {name}",
      "logout_button": "Déconnexion",
      "my_favorites_count": "Mes Favoris ({count})",
      "activities_count_found": "{count} activités trouvées",
      "search_date": "le {date}",
      
      // TTT Credits and Premium System
      "ttt": "TTT",
      "remaining_ttt": "TTT restants",
      "ttt_system": "Système TTT",
      "free_user": "Utilisateur gratuit",
      "premium_user": "Utilisateur Premium",
      "upgrade_to_premium": "Passer à Premium",
      "buy_ttt": "Acheter des TTT",
      "ttt_needed": "TTT nécessaires : {count}",
      "insufficient_ttt": "TTT insuffisants",
      "ttt_consumed": "{count} TTT consommés",
      "refill_ttt": "Recharger les TTT",
      "ttt_balance": "Solde : {count} TTT",
      "monthly_free_ttt": "TTT gratuits mensuels",
      "ttt_recharged": "TTT rechargés !",
      "premium_unlimited": "Premium : illimité",
      "ttt_remaining_this_month": "Il vous reste {count} TTT ce mois-ci",
      "search_costs_one_ttt": "1 recherche = 1 TTT",
      "monthly_reset": "Renouvellement mensuel",
      "days_until_reset": "Jours avant renouvellement : {count}",
      "ttt_packs": "Packs TTT",
      "pack_5_ttt": "Pack 5 TTT - 1.99€",
      "pack_20_ttt": "Pack 20 TTT - 6.99€", 
      "pack_50_ttt": "Pack 50 TTT - 14.99€",
      "no_ttt_left": "Plus de TTT !",
      "recharge_or_upgrade": "Rechargez vos TTT ou passez à Premium pour un accès illimité",
      "monthly_ttt_allowance": "10 TTT par mois",
      "ttt_shop": "Boutique TTT",
      "current_ttt_balance": "Solde TTT actuel",
      "searches_remaining": "recherches restantes",
      "per_month": "par mois",
      "per_year": "par an",
      "no_ads": "Sans publicité",
      "savings": "Économies",
      
      // Monetization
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
      "basic_features": "Fonctionnalités de base"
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
      
      // Additional Missing Translations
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
  es: {
    translation: {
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
      "detailed_data_visualizations": "Datos detallados y visualizaciones",
      "current_conditions": "Condiciones actuales",
      "detailed_indices": "Índices detallados",
      "comparison_to_france": "Comparación con Francia",
      "more_expensive": "Más caro",
      "less_expensive": "Menos caro",
      "excellent": "Excelente",
      "loading_exclusive_tips": "Cargando consejos exclusivos...",
      "back_to_activities": "Volver a actividades",
      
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
      
      // Monetization
      "monetization": "Monetización",
      "pricing": "Precios",
      "free_plan": "Plan Gratuito",
      "premium_plan": "Plan Premium",
      "credits_per_search": "créditos por búsqueda",
      "unlimited_searches": "Búsquedas ilimitadas",
      "priority_support": "Soporte prioritario",
      "advanced_features": "Funciones avanzadas",
      "choose_plan": "Elegir este plan",
      "current_plan": "Plan actual",
      "upgrade_now": "Actualizar a Premium ahora",
      "initially": "inicialmente",
      "basic_features": "Funciones básicas"
    }
  },
  de: {
    translation: {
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
      "detailed_data_visualizations": "Detaillierte Daten und Visualisierungen",
      "current_conditions": "Aktuelle Bedingungen",
      "detailed_indices": "Detaillierte Indizes",
      "comparison_to_france": "Vergleich zu Frankreich",
      "more_expensive": "Teurer",
      "less_expensive": "Günstiger",
      "excellent": "Ausgezeichnet",
      "loading_exclusive_tips": "Exklusive Tipps werden geladen...",
      "back_to_activities": "Zurück zu Aktivitäten",
      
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
      
      // Monetization
      "monetization": "Monetarisierung",
      "pricing": "Preise",
      "free_plan": "Kostenloser Plan",
      "premium_plan": "Premium-Plan",
      "credits_per_search": "Credits pro Suche",
      "unlimited_searches": "Unbegrenzte Suchen",
      "priority_support": "Prioritäts-Support",
      "advanced_features": "Erweiterte Funktionen",
      "choose_plan": "Diesen Plan wählen",
      "current_plan": "Aktueller Plan",
      "upgrade_now": "Jetzt auf Premium upgraden",
      "initially": "anfangs",
      "basic_features": "Grundfunktionen"
    }
  }
};

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    fallbackLng: 'fr',
    
    detection: {
      order: ['navigator', 'localStorage', 'htmlTag'],
      caches: ['localStorage'],
    },
    
    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;