#!/usr/bin/env python3
"""
🧪 TESTS DE L'ACTIVITY VISIBILITY GUARD

Valide que les activités mentionnées sont visuellement présentes :
- Escalade → doit voir grimpeur
- Sports nautiques → doit voir activité
- Parcours santé → doit voir exercice

Un lieu seul n'est PAS suffisant.
"""

import sys
sys.path.insert(0, '/app/backend')

from category_rules import (
    detect_activity_in_title,
    check_activity_visibility,
    ACTIVITY_VISUAL_PROOF
)

print("\n" + "="*70)
print("🧪 TESTS DE L'ACTIVITY VISIBILITY GUARD")
print("="*70)

# ============================================================================
# TEST 1 : Détection d'activité dans le titre
# ============================================================================

print("\n1️⃣ TEST: Détection d'activité dans le titre")
print("-" * 70)

title_detection_tests = [
    ("Escalade en salle à Nantes", "escalade", True),
    ("Via ferrata des Gorges du Tarn", "via ferrata", True),
    ("Kayak sur la Loire", "kayak", True),
    ("Cours de yoga en plein air", "yoga", True),
    ("Randonnée en montagne", "randonnée", True),
    ("Parcours de santé urbain", "parcours santé", True),
    ("Musée du Louvre visite guidée", None, False),
    ("Restaurant gastronomique", None, False)
]

passed_detection = 0
failed_detection = 0

for title, expected_activity, should_detect in title_detection_tests:
    detected = detect_activity_in_title(title)
    
    if should_detect:
        passed = (detected == expected_activity)
        result = f"'{detected}'" if detected else "None"
        expected_str = f"'{expected_activity}'"
    else:
        passed = (detected is None)
        result = "None" if detected is None else f"'{detected}'"
        expected_str = "None"
    
    status = "✅" if passed else "❌"
    print(f"  {status} {title:45s} → {result:20s} (attendu: {expected_str})")
    
    if passed:
        passed_detection += 1
    else:
        failed_detection += 1

print(f"\n  📊 {passed_detection} PASS | {failed_detection} FAIL")

# ============================================================================
# TEST 2 : Validation Activity Visibility
# ============================================================================

print("\n2️⃣ TEST: Validation Activity Visibility")
print("-" * 70)

visibility_tests = [
    # Escalade
    {
        "title": "Escalade en falaise",
        "description": "Beautiful rock face landscape with mountain views",
        "should_reject": True,
        "label": "Escalade: paysage sans grimpeur"
    },
    {
        "title": "Escalade en falaise",
        "description": "Climber on rock face with harness and rope ascending",
        "should_reject": False,
        "label": "Escalade: grimpeur visible"
    },
    
    # Kayak
    {
        "title": "Kayak sur la rivière",
        "description": "River landscape with calm water and trees",
        "should_reject": True,
        "label": "Kayak: rivière sans kayakiste"
    },
    {
        "title": "Kayak sur la rivière",
        "description": "Person kayaking on river with paddle in use",
        "should_reject": False,
        "label": "Kayak: kayakiste en action"
    },
    
    # Via Ferrata
    {
        "title": "Via ferrata des Gorges",
        "description": "Mountain gorge landscape with cliffs and cable",
        "should_reject": True,
        "label": "Via ferrata: gorge sans grimpeur"
    },
    {
        "title": "Via ferrata des Gorges",
        "description": "Climber on cable with harness and helmet on rock face",
        "should_reject": False,
        "label": "Via ferrata: grimpeur sur câble"
    },
    
    # Ski
    {
        "title": "Ski dans les Alpes",
        "description": "Snowy mountain landscape with ski resort in background",
        "should_reject": True,
        "label": "Ski: paysage sans skieur"
    },
    {
        "title": "Ski dans les Alpes",
        "description": "Skier skiing down slope with snow and mountains",
        "should_reject": False,
        "label": "Ski: skieur en action"
    },
    
    # Randonnée
    {
        "title": "Randonnée en forêt",
        "description": "Forest trail with trees and path through woods",
        "should_reject": True,
        "label": "Randonnée: sentier vide"
    },
    {
        "title": "Randonnée en forêt",
        "description": "Hikers on forest trail with backpacks trekking",
        "should_reject": False,
        "label": "Randonnée: randonneurs visibles"
    },
    
    # Yoga
    {
        "title": "Yoga en plein air",
        "description": "Park landscape with grass and trees outdoor setting",
        "should_reject": True,
        "label": "Yoga: parc sans yogi"
    },
    {
        "title": "Yoga en plein air",
        "description": "Person doing yoga pose on mat outdoors peaceful",
        "should_reject": False,
        "label": "Yoga: posture visible"
    },
    
    # Parcours santé
    {
        "title": "Parcours de santé",
        "description": "Urban park view with path and green space",
        "should_reject": True,
        "label": "Parcours: parc sans exercice"
    },
    {
        "title": "Parcours de santé",
        "description": "Person exercising on outdoor equipment workout station",
        "should_reject": False,
        "label": "Parcours: exercice visible"
    },
    
    # Plongée
    {
        "title": "Plongée sous-marine",
        "description": "Beach with clear water and coral reef underwater view",
        "should_reject": True,
        "label": "Plongée: eau sans plongeur"
    },
    {
        "title": "Plongée sous-marine",
        "description": "Diver underwater with scuba gear swimming near coral",
        "should_reject": False,
        "label": "Plongée: plongeur visible"
    },
    
    # Cas sans activité (ne doit pas rejeter)
    {
        "title": "Musée du Louvre",
        "description": "Museum gallery with artwork and visitors",
        "should_reject": False,
        "label": "Musée: pas d'activité sport"
    },
    {
        "title": "Restaurant gastronomique",
        "description": "Restaurant interior with tables and dining area",
        "should_reject": False,
        "label": "Restaurant: pas d'activité sport"
    }
]

passed_visibility = 0
failed_visibility = 0

for test in visibility_tests:
    is_visible, reason = check_activity_visibility(
        test['title'],
        test['description']
    )
    
    expected_reject = test['should_reject']
    actual_reject = not is_visible
    
    passed = (actual_reject == expected_reject)
    
    status = "✅" if passed else "❌"
    result = "REJET" if actual_reject else "OK"
    expected = "REJET" if expected_reject else "OK"
    
    print(f"  {status} {test['label']:40s} → {result:6s} (attendu: {expected})")
    
    if not passed:
        print(f"      Raison: {reason[:70]}")
    
    if passed:
        passed_visibility += 1
    else:
        failed_visibility += 1

print(f"\n  📊 {passed_visibility} PASS | {failed_visibility} FAIL")

# ============================================================================
# TEST 3 : Couverture des activités
# ============================================================================

print("\n3️⃣ TEST: Couverture des activités définies")
print("-" * 70)

activity_categories = {
    "Escalade & Via Ferrata": ["escalade", "climbing", "via ferrata", "bouldering"],
    "Sports nautiques": ["kayak", "surf", "paddle", "plongée", "voile"],
    "Sports de neige": ["ski", "snowboard"],
    "Cyclisme": ["vélo", "cycling", "vtt"],
    "Randonnée": ["randonnée", "hiking", "trekking"],
    "Sports aériens": ["parapente", "parachute"],
    "Yoga & Fitness": ["yoga", "fitness", "gym"],
    "Parcours": ["parcours santé", "parcours", "exercice"],
}

total_activities = sum(len(activities) for activities in activity_categories.values())
defined_activities = len(ACTIVITY_VISUAL_PROOF)

print(f"  Total activités couvertes: {defined_activities}")
print(f"\n  Par catégorie:")

for cat_name, activities in activity_categories.items():
    defined = sum(1 for act in activities if act in ACTIVITY_VISUAL_PROOF)
    print(f"    {cat_name:25s}: {defined}/{len(activities)}")

# ============================================================================
# RÉSUMÉ GLOBAL
# ============================================================================

print("\n" + "="*70)
print("📊 RÉSUMÉ GLOBAL")
print("="*70)

total_tests = passed_detection + failed_detection + passed_visibility + failed_visibility
total_passed = passed_detection + passed_visibility
total_failed = failed_detection + failed_visibility

print(f"\n  Total tests         : {total_tests}")
print(f"  ✅ PASS             : {total_passed}")
print(f"  ❌ FAIL             : {total_failed}")
print(f"  📈 Taux de réussite : {(total_passed/total_tests*100):.1f}%")

print(f"\n  Détail:")
print(f"    Détection activités : {passed_detection}/{passed_detection + failed_detection}")
print(f"    Validation visibilité : {passed_visibility}/{passed_visibility + failed_visibility}")
print(f"    Activités définies : {defined_activities}")

if total_failed == 0:
    print(f"\n  🎉 TOUS LES TESTS D'ACTIVITY VISIBILITY PASSENT !")
    sys.exit(0)
else:
    print(f"\n  ⚠️ {total_failed} test(s) ont échoué")
    sys.exit(1)
