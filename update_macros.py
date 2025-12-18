#!/usr/bin/env python3
"""
Script pour ajouter les macros à toutes les catégories existantes
"""

# Mapping catégories → macros
CATEGORY_MACROS = {
    # Shopping
    "shopping": ("shopping", "place_over_people"),
    "local_shops": ("shopping", "place_over_people"),
    "artisan_markets": ("shopping", "place_over_people"),
    "souvenirs_crafts": ("shopping", "place_over_people"),
    "luxury_fashion": ("shopping", "place_over_people"),
    "concept_stores": ("shopping", "place_over_people"),
    
    # Culture
    "culture": ("culture", "place_over_people"),
    "concerts_festivals": ("culture", "activity_over_people"),
    "theatre_shows": ("culture", "activity_over_people"),
    "live_music": ("culture", "activity_over_people"),
    "street_performance": ("culture", "activity_over_people"),
    
    # Food
    "gastronomie": ("food", "activity_over_people"),
    
    # Nature
    "nature": ("nature", "place_over_people"),
    "plage": ("nature", "place_over_people"),
    
    # Sport & Adventure
    "fitness_outdoor": ("sport_adventure", "activity_over_people"),
    "road_trips": ("sport_adventure", "place_over_people"),
    "van_life": ("sport_adventure", "activity_over_people"),
    "scenic_routes": ("sport_adventure", "place_over_people"),
    "travel_photography": ("sport_adventure", "place_over_people"),
    
    # Nightlife
    "bars_pubs": ("nightlife", "activity_over_people"),
    "cocktail_bars": ("nightlife", "activity_over_people"),
    "nightclubs": ("nightlife", "activity_over_people"),
    "rooftop_bars": ("nightlife", "activity_over_people"),
    
    # Wellness
    "yoga_meditation": ("wellness", "people_allowed"),
    "spa_thermal": ("wellness", "people_allowed"),
    "wellness_retreat": ("wellness", "place_over_people"),
    
    # Family
    "kids_workshops": ("family", "activity_over_people"),
    "playgrounds": ("family", "place_over_people"),
    "theme_parks": ("family", "place_over_people"),
    "zoos_aquariums": ("family", "place_over_people"),
    
    # Tourism
    "guided_local_tours": ("culture", "activity_over_people"),
    "local_classes": ("food", "activity_over_people"),
    "volunteering": ("family", "activity_over_people"),
    "sustainable_tourism": ("nature", "place_over_people"),
    "digital_nomads": ("wellness", "activity_over_people"),
    "slow_travel": ("nature", "place_over_people")
}

print("="*70)
print("📝 CATEGORY → MACRO MAPPING")
print("="*70)

for cat, (macro, priority) in sorted(CATEGORY_MACROS.items()):
    print(f"{cat:30s} → {macro:20s} | {priority}")

print(f"\nTotal: {len(CATEGORY_MACROS)} catégories")
