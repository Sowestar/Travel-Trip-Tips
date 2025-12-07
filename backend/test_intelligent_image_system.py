"""
🧪 TEST & ADMIN - Système d'Images Intelligent
===============================================

Script pour tester et administrer le système d'images intelligent

Commandes disponibles:
- test: Tester le système avec quelques activités
- stats: Afficher les statistiques
- cleanup: Nettoyer les images expirées
- seed-sample: Ajouter des images d'exemple pour monuments

Usage:
    python test_intelligent_image_system.py test
    python test_intelligent_image_system.py stats
    python test_intelligent_image_system.py cleanup
"""

import asyncio
import sys
from intelligent_image_system import intelligent_image_system
from cloudinary_image_cache import cache_service
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_system():
    """Teste le système avec quelques activités d'exemple"""
    print("\n🧪 TEST - Système d'Images Intelligent\n")
    print("=" * 60)
    
    # Test 1: Activité avec monument connu (Paris - Tour Eiffel)
    print("\n📍 Test 1: Monument connu (Tour Eiffel)")
    print("-" * 60)
    result1 = await intelligent_image_system.get_best_image(
        city="Paris",
        activity_title="Visite guidée de la Tour Eiffel",
        activity_type="monument"
    )
    print(f"✅ Source: {result1['source']}")
    print(f"📸 URL: {result1['url'][:80]}...")
    print(f"👤 Photographe: {result1['photographer']}")
    print(f"🎯 Confiance: {result1['confidence']}%")
    
    # Test 2: Activité sans monument (Paris - Dégustation)
    print("\n📍 Test 2: Activité gastronomique (cache ou API)")
    print("-" * 60)
    result2 = await intelligent_image_system.get_best_image(
        city="Paris",
        activity_title="Dégustation de fromages français",
        activity_type="gastronomie"
    )
    print(f"✅ Source: {result2['source']}")
    print(f"📸 URL: {result2['url'][:80]}...")
    print(f"👤 Photographe: {result2['photographer']}")
    print(f"🎯 Confiance: {result2['confidence']}%")
    
    # Test 3: Batch d'activités avec anti-duplicate
    print("\n📍 Test 3: Batch d'activités avec anti-duplicate")
    print("-" * 60)
    activities = [
        {"title": "Louvre Museum Tour", "type": "museum"},
        {"title": "Seine River Cruise", "type": "cruise"},
        {"title": "Montmartre Walking Tour", "type": "walking"}
    ]
    
    results = await intelligent_image_system.get_images_for_activities(
        activities=activities,
        city="Paris",
        anti_duplicate=True
    )
    
    for i, activity in enumerate(results, 1):
        print(f"\n   {i}. {activity['title']}")
        print(f"      Source: {activity['image_source']}")
        print(f"      URL: {activity['image_url'][:70]}...")
        print(f"      Confiance: {activity['image_confidence']}%")
    
    # Vérification anti-duplicate
    urls = [a['image_url'] for a in results]
    duplicates = len(urls) - len(set(urls))
    print(f"\n   🚫 Duplicates détectés: {duplicates}")
    
    print("\n" + "=" * 60)
    print("✅ Tests terminés avec succès!\n")


def show_stats():
    """Affiche les statistiques du système"""
    print("\n📊 STATISTIQUES - Système d'Images Intelligent\n")
    print("=" * 60)
    
    stats = intelligent_image_system.get_system_stats()
    
    # Monuments DB
    print("\n🏛️  MONUMENTS DATABASE")
    print("-" * 60)
    monuments = stats['monuments_db']
    print(f"Total monuments: {monuments['total_monuments']}")
    print(f"Villes couvertes: {monuments['cities_covered']}")
    print(f"Monuments avec images: {monuments['monuments_with_curated_images']}")
    print(f"Couverture: {monuments['coverage_percentage']}%")
    
    # Cache Cloudinary
    print("\n☁️  CLOUDINARY CACHE")
    print("-" * 60)
    cache = stats['cloudinary_cache']
    print(f"Images en cache: {cache['total_images']}")
    print(f"Images valides: {cache['valid_images']}")
    print(f"Images expirées: {cache['expired_images']}")
    
    print("\n📈 Top 5 villes en cache:")
    for city_stat in cache['top_cities']:
        print(f"   - {city_stat['_id']}: {city_stat['count']} images")
    
    print("\n🔥 Images les plus utilisées:")
    for img in cache['most_used_images']:
        print(f"   - {img['city']}: {img['activity_title'][:40]}... ({img['usage_count']} utilisations)")
    
    # Santé du système
    print("\n💚 SANTÉ DU SYSTÈME")
    print("-" * 60)
    print(f"État: {stats['system_health'].upper()}")
    
    print("\n" + "=" * 60 + "\n")


def cleanup_expired():
    """Nettoie les images expirées"""
    print("\n🧹 NETTOYAGE - Images expirées\n")
    print("=" * 60)
    
    deleted = cache_service.cleanup_expired()
    
    print(f"\n✅ {deleted} images expirées supprimées")
    print("=" * 60 + "\n")


async def seed_sample_images():
    """Ajoute quelques images d'exemple pour les monuments"""
    print("\n🌱 SEED - Images d'exemple pour monuments\n")
    print("=" * 60)
    
    # Exemples d'URLs Cloudinary (à remplacer par vos vraies URLs)
    sample_urls = {
        "Tour Eiffel": [
            "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/paris_eiffel_day.jpg",
            "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/paris_eiffel_night.jpg"
        ],
        "Louvre Museum": [
            "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/paris_louvre_pyramid.jpg"
        ],
        "Big Ben": [
            "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/london_bigben.jpg"
        ],
        "Colosseum": [
            "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/rome_colosseum.jpg"
        ]
    }
    
    monuments_collection = intelligent_image_system.monuments_collection
    
    updated_count = 0
    for monument_name, urls in sample_urls.items():
        result = monuments_collection.update_one(
            {"monument_name": monument_name},
            {"$set": {"cloudinary_urls": urls}}
        )
        if result.modified_count > 0:
            updated_count += 1
            print(f"✅ Updated: {monument_name} ({len(urls)} images)")
    
    print(f"\n📊 Total monuments updated: {updated_count}")
    print("=" * 60 + "\n")
    print("⚠️  Note: Les URLs d'exemple doivent être remplacées par de vraies images Cloudinary")


def main():
    """Point d'entrée principal"""
    if len(sys.argv) < 2:
        print("\n❌ Usage: python test_intelligent_image_system.py [command]")
        print("\nCommandes disponibles:")
        print("  test        - Tester le système")
        print("  stats       - Afficher les statistiques")
        print("  cleanup     - Nettoyer les images expirées")
        print("  seed-sample - Ajouter des images d'exemple\n")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "test":
        asyncio.run(test_system())
    elif command == "stats":
        show_stats()
    elif command == "cleanup":
        cleanup_expired()
    elif command == "seed-sample":
        asyncio.run(seed_sample_images())
    else:
        print(f"\n❌ Commande inconnue: {command}")
        print("Utilisez 'test', 'stats', 'cleanup' ou 'seed-sample'\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
