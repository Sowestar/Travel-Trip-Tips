#!/usr/bin/env python3
"""
🌍 SCRIPT D'UPLOAD DES CARROUSELS PAR PAYS SUR CLOUDINARY
=========================================================

Ce script upload toutes les images de carrousel sur Cloudinary pour :
- Meilleure performance (CDN global)
- Fiabilité (éviter les liens Unsplash expirés)
- Transformations automatiques (resize, compression)

Usage:
    python3 upload_carousel_to_cloudinary.py
"""

import os
import sys
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from country_carousel_data import COUNTRY_CAROUSELS

# Charger les variables d'environnement
load_dotenv()

# Configuration Cloudinary
CLOUDINARY_CLOUD_NAME = os.getenv('CLOUDINARY_CLOUD_NAME')
CLOUDINARY_API_KEY = os.getenv('CLOUDINARY_API_KEY')
CLOUDINARY_API_SECRET = os.getenv('CLOUDINARY_API_SECRET')

if not all([CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET]):
    print("❌ Erreur : Configuration Cloudinary manquante dans .env")
    print("Assurez-vous que CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY et CLOUDINARY_API_SECRET sont définis")
    sys.exit(1)

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET
)

print(f"✅ Cloudinary configuré : {CLOUDINARY_CLOUD_NAME}")
print("="*70)


def upload_all_carousels():
    """
    Upload toutes les images de carrousel sur Cloudinary
    avec transformations optimisées pour la performance
    """
    
    total_images = sum(len(data['images']) for data in COUNTRY_CAROUSELS.values())
    current = 0
    success = 0
    failed = 0
    
    print(f"📊 Total d'images à uploader : {total_images}")
    print("="*70)
    
    results = {}
    
    for country_key, country_data in COUNTRY_CAROUSELS.items():
        print(f"\n🌍 {country_data['name']} ({country_key})")
        print("-" * 70)
        
        country_results = []
        
        for i, image in enumerate(country_data['images']):
            current += 1
            
            try:
                # Générer un public_id descriptif
                title_slug = image['title'].lower().replace(' ', '_').replace('-', '_')
                title_slug = ''.join(c for c in title_slug if c.isalnum() or c == '_')
                public_id = f"country_carousels/{country_key}/{i+1:02d}_{image['category']}_{title_slug}"
                
                print(f"  [{current}/{total_images}] Uploading: {image['title']}...")
                
                # Upload vers Cloudinary avec transformations
                result = cloudinary.uploader.upload(
                    image['url'],
                    public_id=public_id,
                    folder='country_carousels',
                    overwrite=True,
                    transformation=[
                        {
                            'width': 1200,
                            'height': 800,
                            'crop': 'fill',
                            'gravity': 'auto'  # Focus automatique sur le contenu principal
                        },
                        {
                            'quality': 'auto:best',
                            'fetch_format': 'auto'  # Format optimal selon le navigateur (WebP, etc.)
                        }
                    ],
                    tags=[country_key, image['category'], 'carousel']
                )
                
                new_url = result['secure_url']
                
                country_results.append({
                    'original_title': image['title'],
                    'original_url': image['url'],
                    'cloudinary_url': new_url,
                    'cloudinary_public_id': public_id,
                    'category': image['category']
                })
                
                print(f"      ✅ Succès : {new_url}")
                success += 1
                
            except Exception as e:
                print(f"      ❌ Erreur : {str(e)}")
                failed += 1
        
        results[country_key] = {
            'name': country_data['name'],
            'images': country_results
        }
    
    print("\n" + "="*70)
    print(f"📊 RÉSUMÉ :")
    print(f"   ✅ Succès : {success}/{total_images}")
    print(f"   ❌ Échecs : {failed}/{total_images}")
    print("="*70)
    
    return results


def generate_updated_config(results):
    """
    Génère le code Python mis à jour pour country_carousel_data.py
    avec les nouvelles URLs Cloudinary
    """
    
    print("\n" + "="*70)
    print("📝 CODE MIS À JOUR POUR country_carousel_data.py")
    print("="*70)
    print("\n# Copiez-collez ce code dans country_carousel_data.py :\n")
    print("COUNTRY_CAROUSELS = {")
    
    for country_key, country_data in results.items():
        print(f'    "{country_key}": {{')
        print(f'        "name": "{country_data["name"]}",')
        print('        "images": [')
        
        for img in country_data['images']:
            print('            {')
            print(f'                "title": "{img["original_title"]}",')
            print(f'                "url": "{img["cloudinary_url"]}",')
            print(f'                "category": "{img["category"]}"')
            print('            },')
        
        print('        ]')
        print('    },')
    
    print("}\n")


def main():
    """Fonction principale"""
    
    print("\n🚀 Démarrage de l'upload des carrousels sur Cloudinary...\n")
    
    # Upload toutes les images
    results = upload_all_carousels()
    
    # Générer le code mis à jour
    generate_updated_config(results)
    
    print("\n✅ Upload terminé !")
    print("\n💡 PROCHAINES ÉTAPES :")
    print("   1. Copiez le code ci-dessus")
    print("   2. Remplacez le contenu de COUNTRY_CAROUSELS dans country_carousel_data.py")
    print("   3. Redémarrez le backend : sudo supervisorctl restart backend")
    print("   4. Testez : curl 'http://localhost:8001/api/country-carousel/france'")
    print("\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Upload interrompu par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur fatale : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
