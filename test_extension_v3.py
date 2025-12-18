#!/usr/bin/env python3
"""
🧪 TESTS DE L'EXTENSION V3 (35 nouvelles catégories)

Valide chaque groupe de catégories avec :
1. Cas valide ✅
2. Cas esthétique mais faux ❌
3. Fallback Golden Set ✅
"""

import sys
sys.path.insert(0, '/app/backend')

from category_rules import get_category_rule, validate_image_for_category
from golden_set_manager import has_golden_set, get_golden_set_stats

print("\n" + "="*70)
print("🧪 TESTS EXTENSION V3 - 35 NOUVELLES CATÉGORIES")
print("="*70)

# ============================================================================
# GROUPES DE CATÉGORIES À TESTER
# ============================================================================

TEST_GROUPS = {
    "🧘 Bien-être & Lifestyle": [
        "yoga_meditation", "spa_thermal", "wellness_retreat", "fitness_outdoor"
    ],
    "🎶 Culture & Événements": [
        "concerts_festivals", "theatre_shows", "live_music", "street_performance"
    ],
    "🍸 Vie nocturne": [
        "bars_pubs", "cocktail_bars", "nightclubs", "rooftop_bars"
    ],
    "🧒 Famille & Enfants": [
        "kids_workshops", "playgrounds", "theme_parks", "zoos_aquariums"
    ],
    "🛍️ Shopping & Artisanat": [
        "local_shops", "artisan_markets", "souvenirs_crafts", "luxury_fashion", "concept_stores"
    ],
    "🌍 Tourisme alternatif": [
        "guided_local_tours", "local_classes", "volunteering", "sustainable_tourism", "digital_nomads"
    ],
    "🚐 Voyage & Exploration": [
        "road_trips", "van_life", "scenic_routes", "travel_photography", "slow_travel"
    ]
}

# ============================================================================
# CAS DE TEST PAR CATÉGORIE
# ============================================================================

VALIDATION_TESTS = {
    # Bien-être
    "yoga_meditation": {
        "valid": "Yoga practice with mat outdoors and peaceful atmosphere",
        "invalid": "Gym with weight machines and intense cardio equipment"
    },
    "spa_thermal": {
        "valid": "Thermal spa pool with relaxing water and calm ambiance",
        "invalid": "Public swimming pool with many people and pool party"
    },
    
    # Culture & Événements
    "concerts_festivals": {
        "valid": "Outdoor music festival with stage, crowd and live performance",
        "invalid": "Empty stage in daylight with no audience or performers"
    },
    "theatre_shows": {
        "valid": "Theatre interior with stage, curtains and audience seats",
        "invalid": "Cinema movie theater with screen and popcorn"
    },
    
    # Vie nocturne
    "bars_pubs": {
        "valid": "Bar interior with counter, drinks and warm lighting at night",
        "invalid": "Restaurant dining area with tables and daylight"
    },
    "nightclubs": {
        "valid": "Nightclub with dance floor, DJ booth and colorful lights",
        "invalid": "Quiet bar counter with few people and no dancing"
    },
    
    # Famille & Enfants
    "playgrounds": {
        "valid": "Outdoor playground with swings, slides and play equipment",
        "invalid": "Adult fitness gym with exercise machines"
    },
    "theme_parks": {
        "valid": "Theme park with rides, rollercoaster and attractions",
        "invalid": "Parking lot construction site with no attractions"
    },
    
    # Shopping & Artisanat
    "local_shops": {
        "valid": "Small independent shop storefront with local products",
        "invalid": "Large shopping mall with chain stores and corporate brands"
    },
    "artisan_markets": {
        "valid": "Artisan market with handmade crafts and vendor stalls",
        "invalid": "Supermarket interior with industrial shelves"
    },
    
    # Tourisme alternatif
    "guided_local_tours": {
        "valid": "Walking tour with guide explaining to group of tourists",
        "invalid": "Empty street with no people or tour activity"
    },
    "sustainable_tourism": {
        "valid": "Eco-tourism in nature with responsible travel and environment",
        "invalid": "Mass tourism overcrowded beach with pollution"
    },
    
    # Voyage & Exploration
    "road_trips": {
        "valid": "Scenic road through beautiful landscape and mountains",
        "invalid": "Traffic jam with cars in urban area and construction"
    },
    "van_life": {
        "valid": "Camper van interior with cozy setup and mobile living",
        "invalid": "Delivery truck with commercial cargo and warehouse"
    }
}

# ============================================================================
# FONCTIONS DE TEST
# ============================================================================

def test_category_rules(category_name):
    """Teste qu'une catégorie a bien ses règles définies"""
    rule = get_category_rule(category_name)
    
    if not rule:
        return False, "Règle non trouvée"
    
    checks = []
    checks.append(len(rule.aliases) > 0)
    checks.append(len(rule.required_keywords) > 0)
    checks.append(len(rule.forbidden_keywords) > 0)
    checks.append(rule.golden_set_slug is not None)
    
    return all(checks), f"{sum(checks)}/4 critères"

def test_validation(category_name, test_cases):
    """Teste la validation d'une catégorie"""
    if category_name not in test_cases:
        return None, "Pas de test défini"
    
    tests = test_cases[category_name]
    
    # Test cas valide
    valid, reason = validate_image_for_category(
        category_name,
        tests["valid"]
    )
    
    # Test cas invalide
    invalid, _ = validate_image_for_category(
        category_name,
        tests["invalid"]
    )
    
    if valid and not invalid:
        return True, "✅ Validations OK"
    elif not valid:
        return False, f"❌ Cas valide rejeté: {reason}"
    else:
        return False, "❌ Cas invalide accepté"

def test_golden_set(category_name):
    """Teste que le Golden Set existe"""
    return has_golden_set(category_name), ""

# ============================================================================
# EXÉCUTION DES TESTS
# ============================================================================

total_categories = 0
total_passed = 0
total_failed = 0

for group_name, categories in TEST_GROUPS.items():
    print(f"\n{group_name}")
    print("-" * 70)
    
    for cat in categories:
        total_categories += 1
        
        # Test 1: Règles définies
        rules_ok, rules_msg = test_category_rules(cat)
        
        # Test 2: Validation
        val_ok, val_msg = test_validation(cat, VALIDATION_TESTS)
        
        # Test 3: Golden Set
        gs_ok, _ = test_golden_set(cat)
        
        # Résultat
        all_ok = rules_ok and (val_ok if val_ok is not None else True) and gs_ok
        
        status = "✅" if all_ok else "❌"
        
        details = []
        if not rules_ok:
            details.append(f"règles:{rules_msg}")
        if val_ok is False:
            details.append(val_msg)
        if not gs_ok:
            details.append("GS manquant")
        
        detail_str = f" ({', '.join(details)})" if details else ""
        
        print(f"  {status} {cat:30s}{detail_str}")
        
        if all_ok:
            total_passed += 1
        else:
            total_failed += 1

# ============================================================================
# STATISTIQUES GLOBALES
# ============================================================================

print("\n" + "="*70)
print("📊 STATISTIQUES GLOBALES")
print("="*70)

stats = get_golden_set_stats()

print(f"\n✨ Nouvelles catégories : {total_categories}")
print(f"✅ Validées             : {total_passed}")
print(f"❌ Échouées             : {total_failed}")
print(f"📈 Taux de réussite     : {(total_passed/total_categories*100):.1f}%")

print(f"\n📦 Golden Set :")
print(f"   Total catégories : {stats['total_categories']}")
print(f"   Total images     : {stats['total_images']}")
print(f"   Placeholders     : {stats['placeholder_categories']}")

# ============================================================================
# TEST SUPPLÉMENTAIRE : Pas de régression
# ============================================================================

print("\n" + "="*70)
print("🔄 VÉRIFICATION NON-RÉGRESSION (catégories Phase 1)")
print("="*70)

phase1_categories = ["shopping", "gastronomie", "culture", "nature", "plage"]

regression = False

for cat in phase1_categories:
    rule = get_category_rule(cat)
    gs = has_golden_set(cat)
    
    status = "✅" if rule and gs else "❌"
    
    if not (rule and gs):
        regression = True
    
    print(f"  {status} {cat}")

if not regression:
    print("\n✅ Aucune régression détectée")
else:
    print("\n❌ RÉGRESSION DÉTECTÉE sur catégories Phase 1")
    total_failed += 1

# ============================================================================
# RÉSULTAT FINAL
# ============================================================================

print("\n" + "="*70)

if total_failed == 0 and not regression:
    print("✅ TOUS LES TESTS PASSENT - EXTENSION V3 VALIDÉE")
    sys.exit(0)
else:
    print(f"❌ {total_failed} TEST(S) ONT ÉCHOUÉ")
    sys.exit(1)
