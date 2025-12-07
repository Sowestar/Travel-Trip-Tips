#!/usr/bin/env python3
"""
🌍 UPLOAD DES CARROUSELS ÉTENDUS SUR CLOUDINARY
================================================

Upload des 60+ pays sur Cloudinary avec organisation par priorité.
"""

import os
import sys
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from extended_country_carousels import ALL_COUNTRIES

# Charger les variables d'environnement
load_dotenv()

# Configuration Cloudinary
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET')

if not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
    print("❌ Erreur : Configuration Cloudinary manquante dans .env")
    sys.exit(1)

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET
)

print(f"✅ Cloudinary configuré : {CLOUDINARY_CLOUD_NAME}")
print("="*70)


def upload_extended_carousels():
    """Upload tous les carrousels étendus (60+ pays)"""
    
    total_images = sum(len(data['images']) for data in ALL_COUNTRIES.values())
    current = 0
    success = 0
    failed = 0
    
    print(f"📊 Total : {len(ALL_COUNTRIES)} pays, {total_images} images")
    print("="*70)
    
    results_by_priority = {1: {}, 2: {}, 3: {}}
    
    # Organiser par priorité
    for country_key, country_data in sorted(ALL_COUNTRIES.items(), key=lambda x: x[1].get('priority', 99)):
        priority = country_data.get('priority', 3)
        
        print(f"\n🌍 [{priority}] {country_data['name']} ({country_key})")
        print("-" * 70)
        
        country_results = []
        
        for i, image in enumerate(country_data['images']):
            current += 1
            
            try:
                # Public ID avec priorité
                title_slug = ''.join(c for c in image['title'].lower().replace(' ', '_').replace('-', '_') if c.isalnum() or c == '_')
                public_id = f"country_carousels_v2/priority_{priority}/{country_key}/{i+1:02d}_{image['category']}_{title_slug}"
                
                print(f"  [{current}/{total_images}] {image['title'][:50]}...", end=" ")
                
                # Upload vers Cloudinary
                result = cloudinary.uploader.upload(
                    image['url'],
                    public_id=public_id,
                    folder='country_carousels_v2',
                    overwrite=True,
                    transformation=[
                        {'width': 1200, 'height': 800, 'crop': 'fill', 'gravity': 'auto'},
                        {'quality': 'auto:best', 'fetch_format': 'auto'}
                    ],
                    tags=[f'priority_{priority}', country_key, image['category'], 'carousel_v2']
                )
                
                new_url = result['secure_url']
                
                country_results.append({
                    'title': image['title'],
                    'url': new_url,
                    'category': image['category'],
                    'original_url': image['url']
                })
                
                print(f"✅")
                success += 1
                
            except Exception as e:
                print(f"❌ {str(e)[:50]}")
                failed += 1
        
        results_by_priority[priority][country_key] = {
            'name': country_data['name'],
            'images': country_results
        }
    
    print("\n" + "="*70)
    print(f"📊 RÉSUMÉ :")
    print(f"   ✅ Succès : {success}/{total_images}")
    print(f"   ❌ Échecs : {failed}/{total_images}")
    print("="*70)
    
    return results_by_priority


def generate_updated_code(results_by_priority):
    """Génère le code Python mis à jour"""
    
    print("\n" + "="*70)
    print("📝 CODE MIS À JOUR (à copier dans extended_country_carousels.py)")
    print("="*70)
    print("\nRemplacer les sections avec les URLs Cloudinary :\n")
    
    for priority, countries in sorted(results_by_priority.items()):
        if not countries:
            continue
            
        priority_names = {1: "Priorité 1: Langues de l'app", 2: "Priorité 2: Top visités", 3: "Priorité 3: Autres"}
        print(f"\n# {priority_names[priority]}")
        
        for country_key, country_data in countries.items():
            print(f'    "{country_key}": {{')
            print(f'        "name": "{country_data["name"]}",')
            print(f'        "priority": {priority},')
            print('        "images": [')
            
            for img in country_data['images']:
                print('            {')
                print(f'                "title": "{img["title"]}",')
                print(f'                "url": "{img["url"]}",')
                print(f'                "category": "{img["category"]}"')
                print('            },')
            
            print('        ]')
            print('    },')


def main():
    """Fonction principale"""
    
    print("\n🚀 Démarrage de l'upload des carrousels étendus (60+ pays)...\n")
    
    # Upload toutes les images
    results = upload_extended_carousels()
    
    # Générer le code mis à jour
    generate_updated_code(results)
    
    print("\n✅ Upload terminé !")
    print("\n💡 Les URLs Cloudinary sont affichées ci-dessus.")
    print("   Pour de meilleures performances, copiez-les dans extended_country_carousels.py")
    print("\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Upload interrompu")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur fatale : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
