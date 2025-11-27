#!/usr/bin/env python3
"""
Test rapide pour vérifier le bug des images identiques mentionné dans la review française
Test spécifique: 3 activités pour Rome avec culture, gastronomie, nature
"""

import requests
import json
import time
from datetime import datetime

def log(message, level="INFO"):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {level}: {message}")

def make_request(method, endpoint, data=None, params=None):
    """Make HTTP request"""
    base_url = "https://travel-load-enhance.preview.emergentagent.com"
    url = f"{base_url}/api/{endpoint}"
    headers = {'Content-Type': 'application/json'}
    
    try:
        if method == 'GET':
            response = requests.get(url, headers=headers, params=params, timeout=30)
        elif method == 'POST':
            response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
        return response
    except Exception as e:
        log(f"Request error: {str(e)}", "ERROR")
        return None

def extract_photo_id(image_url):
    """Extraire le photo ID d'une URL Unsplash"""
    try:
        if "unsplash.com" in image_url and "/photo-" in image_url:
            start = image_url.find("/photo-") + 1
            end = image_url.find("?", start)
            if end == -1:
                end = len(image_url)
            return image_url[start:end]
        return None
    except Exception:
        return None

def test_rome_image_uniqueness():
    """Test principal pour vérifier l'unicité des images Rome"""
    log("🚀 TEST RAPIDE - VÉRIFICATION IMAGES UNIQUES ROME")
    log("=" * 60)
    
    test_session = f"quick_rome_test_{int(time.time())}"
    
    # Définir les 3 profils comme mentionné dans la review
    profiles = [
        {"name": "Culture", "interests": ["culture"], "suffix": "culture"},
        {"name": "Gastronomie", "interests": ["gastronomie"], "suffix": "gastro"},
        {"name": "Nature", "interests": ["nature"], "suffix": "nature"}
    ]
    
    activities_data = []
    
    # Étape 1: Générer une activité pour chaque profil
    log("\n📋 GÉNÉRATION D'ACTIVITÉS")
    for profile in profiles:
        log(f"🎯 Génération pour {profile['name']}...")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": profile["interests"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"{test_session}_{profile['suffix']}"
        }
        
        request_data = {
            "destination": "Rome, Italie",
            "profile": test_profile
        }
        
        response = make_request("POST", "generate-activities", data=request_data)
        
        if response and response.status_code == 200:
            try:
                data = response.json()
                activities = data.get('activities', [])
                if activities:
                    # Prendre la première activité
                    activity = activities[0]
                    activity['profile_name'] = profile['name']
                    activities_data.append(activity)
                    log(f"   ✅ Activité générée: {activity.get('title', 'N/A')[:50]}...")
                else:
                    log(f"   ❌ Aucune activité générée pour {profile['name']}", "ERROR")
            except Exception as e:
                log(f"   ❌ Erreur parsing pour {profile['name']}: {str(e)}", "ERROR")
        else:
            status = response.status_code if response else "No response"
            log(f"   ❌ Échec pour {profile['name']}: {status}", "ERROR")
    
    if len(activities_data) != 3:
        log(f"❌ Seulement {len(activities_data)}/3 activités générées", "ERROR")
        return False
    
    # Étape 2: Récupérer les détails et extraire les images
    log(f"\n🖼️  RÉCUPÉRATION DES IMAGES")
    image_data = []
    
    for activity in activities_data:
        activity_id = activity.get('id')
        profile_name = activity.get('profile_name')
        title = activity.get('title', 'N/A')
        
        log(f"🔍 Récupération détails pour {profile_name}...")
        
        response = make_request("GET", f"activities/{activity_id}", params={"language": "fr"})
        
        if response and response.status_code == 200:
            try:
                detail_data = response.json()
                images = detail_data.get('images', [])
                
                if images:
                    image_url = images[0]  # Première image
                    photo_id = extract_photo_id(image_url)
                    
                    image_info = {
                        'profile_name': profile_name,
                        'activity_title': title,
                        'image_url': image_url,
                        'photo_id': photo_id
                    }
                    image_data.append(image_info)
                    
                    log(f"   ✅ Image récupérée: {photo_id}")
                else:
                    log(f"   ❌ Aucune image pour {profile_name}", "ERROR")
            except Exception as e:
                log(f"   ❌ Erreur récupération {profile_name}: {str(e)}", "ERROR")
        else:
            status = response.status_code if response else "No response"
            log(f"   ❌ Échec récupération {profile_name}: {status}", "ERROR")
    
    if len(image_data) != 3:
        log(f"❌ Seulement {len(image_data)}/3 images récupérées", "ERROR")
        return False
    
    # Étape 3: Analyser l'unicité
    log(f"\n🔍 ANALYSE D'UNICITÉ")
    log("=" * 40)
    
    photo_ids = [item['photo_id'] for item in image_data if item['photo_id']]
    unique_photo_ids = set(photo_ids)
    
    log(f"📊 Total images analysées: {len(photo_ids)}")
    log(f"📊 Photo IDs uniques: {len(unique_photo_ids)}")
    
    # Afficher les détails
    for i, item in enumerate(image_data, 1):
        log(f"   {i}. {item['profile_name']}: {item['photo_id']}")
        log(f"      Titre: {item['activity_title'][:60]}...")
        log(f"      URL: {item['image_url'][:80]}...")
    
    # Vérifier les doublons
    if len(unique_photo_ids) < len(photo_ids):
        log(f"\n❌ DOUBLONS DÉTECTÉS!", "ERROR")
        
        # Identifier les doublons
        from collections import Counter
        photo_counts = Counter(photo_ids)
        duplicates = [photo_id for photo_id, count in photo_counts.items() if count > 1]
        
        for duplicate in duplicates:
            log(f"❌ Photo ID dupliqué: {duplicate}", "ERROR")
            
            # Vérifier si c'est le photo ID problématique de la review
            if duplicate == "photo-1624079576555-cc58a0d8fb7f":
                log(f"⚠️  ATTENTION: C'est le photo ID problématique mentionné dans la review!", "ERROR")
            
            # Lister les activités qui utilisent ce photo ID
            activities_with_duplicate = [item for item in image_data if item['photo_id'] == duplicate]
            for item in activities_with_duplicate:
                log(f"   - {item['profile_name']}: {item['activity_title'][:50]}...", "ERROR")
        
        return False
    else:
        log(f"\n✅ TOUTES LES IMAGES SONT UNIQUES!")
        log(f"✅ Aucun doublon détecté")
        log(f"✅ Le bug des images identiques n'est pas présent")
        return True

def main():
    """Point d'entrée principal"""
    success = test_rome_image_uniqueness()
    
    log("\n" + "=" * 60)
    log("📊 RÉSULTAT FINAL")
    log("=" * 60)
    
    if success:
        log("✅ TEST RÉUSSI - Images uniques générées")
        log("✅ Le système fonctionne correctement")
    else:
        log("❌ TEST ÉCHOUÉ - Problème d'images identiques détecté")
        log("❌ Le bug mentionné dans la review est confirmé")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)