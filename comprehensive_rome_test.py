#!/usr/bin/env python3
"""
Test complet pour détecter le bug des images identiques mentionné dans la review française
Génère plusieurs activités pour Rome avec différents intérêts et vérifie l'unicité des images
"""

import requests
import json
import time
from datetime import datetime
from collections import Counter

class ComprehensiveRomeImageTest:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_session = f"comprehensive_rome_test_{int(time.time())}"
        self.all_activities = []
        self.all_photo_ids = []
        
    def log(self, message, level="INFO"):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
    
    def make_request(self, method, endpoint, data=None, params=None):
        """Make HTTP request with error handling"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            
            return response
        except Exception as e:
            self.log(f"Request error: {str(e)}", "ERROR")
            return None
    
    def extract_unsplash_photo_id(self, image_url):
        """Extraire le photo ID d'une URL Unsplash"""
        try:
            if "unsplash.com" in image_url:
                if "/photo-" in image_url:
                    start = image_url.find("/photo-") + 1
                    end = image_url.find("?", start)
                    if end == -1:
                        end = len(image_url)
                    return image_url[start:end]
            return None
        except Exception:
            return None
    
    def generate_activities_for_profile(self, profile_name, interests, session_suffix):
        """Générer des activités pour un profil spécifique"""
        self.log(f"🎯 Génération d'activités pour {profile_name} (intérêts: {interests})")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": interests,
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"{self.test_session}_{session_suffix}"
        }
        
        request_data = {
            "destination": "Rome, Italie",
            "profile": test_profile
        }
        
        response = self.make_request("POST", "generate-activities", data=request_data)
        
        if response and response.status_code == 200:
            try:
                data = response.json()
                activities = data.get('activities', [])
                
                self.log(f"   ✅ {len(activities)} activités générées pour {profile_name}")
                
                # Stocker les activités avec le profil
                for activity in activities:
                    activity['profile_name'] = profile_name
                    activity['interests'] = interests
                    self.all_activities.append(activity)
                
                return True, activities
            except Exception as e:
                self.log(f"   ❌ Erreur parsing JSON: {str(e)}", "ERROR")
                return False, []
        else:
            status = response.status_code if response else "No response"
            self.log(f"   ❌ Échec génération pour {profile_name}: {status}", "ERROR")
            return False, []
    
    def get_activity_details_and_extract_images(self, activity):
        """Récupérer les détails d'une activité et extraire les images"""
        activity_id = activity.get('id')
        profile_name = activity.get('profile_name', 'Unknown')
        title = activity.get('title', 'N/A')
        
        response = self.make_request("GET", f"activities/{activity_id}", params={"language": "fr"})
        
        if response and response.status_code == 200:
            try:
                detail_data = response.json()
                images = detail_data.get('images', [])
                
                for image_url in images:
                    photo_id = self.extract_unsplash_photo_id(image_url)
                    if photo_id:
                        self.all_photo_ids.append({
                            'photo_id': photo_id,
                            'activity_id': activity_id,
                            'activity_title': title,
                            'profile_name': profile_name,
                            'image_url': image_url
                        })
                
                return True, images
            except Exception as e:
                self.log(f"   ❌ Erreur récupération détails {activity_id}: {str(e)}", "ERROR")
                return False, []
        else:
            status = response.status_code if response else "No response"
            self.log(f"   ❌ Échec récupération détails {activity_id}: {status}", "ERROR")
            return False, []
    
    def run_comprehensive_test(self):
        """Exécuter le test complet pour détecter les images identiques"""
        self.log("🚀 DÉMARRAGE DU TEST COMPLET - DÉTECTION IMAGES IDENTIQUES ROME")
        self.log("=" * 80)
        
        # Définir plusieurs profils avec différents intérêts
        test_profiles = [
            {"name": "Culture Musées", "interests": ["culture", "museums"], "suffix": "culture_museums"},
            {"name": "Culture Histoire", "interests": ["culture", "history"], "suffix": "culture_history"},
            {"name": "Gastronomie Restaurants", "interests": ["gastronomie", "restaurants"], "suffix": "gastro_restaurants"},
            {"name": "Gastronomie Food", "interests": ["gastronomie", "food"], "suffix": "gastro_food"},
            {"name": "Nature Parcs", "interests": ["nature", "parks"], "suffix": "nature_parks"},
            {"name": "Nature Outdoor", "interests": ["nature", "outdoor"], "suffix": "nature_outdoor"},
        ]
        
        # Étape 1: Générer des activités pour tous les profils
        self.log("\n📋 ÉTAPE 1: GÉNÉRATION D'ACTIVITÉS POUR TOUS LES PROFILS")
        self.log("=" * 60)
        
        successful_generations = 0
        for profile in test_profiles:
            success, activities = self.generate_activities_for_profile(
                profile["name"], 
                profile["interests"], 
                profile["suffix"]
            )
            if success:
                successful_generations += 1
        
        self.log(f"\n📊 Profils générés avec succès: {successful_generations}/{len(test_profiles)}")
        self.log(f"📊 Total activités générées: {len(self.all_activities)}")
        
        if len(self.all_activities) == 0:
            self.log("❌ Aucune activité générée, impossible de continuer", "ERROR")
            return False
        
        # Étape 2: Récupérer les détails et extraire les images
        self.log("\n🖼️  ÉTAPE 2: RÉCUPÉRATION DES DÉTAILS ET EXTRACTION DES IMAGES")
        self.log("=" * 60)
        
        successful_details = 0
        for i, activity in enumerate(self.all_activities, 1):
            self.log(f"   Récupération {i}/{len(self.all_activities)}: {activity.get('title', 'N/A')[:50]}...")
            success, images = self.get_activity_details_and_extract_images(activity)
            if success:
                successful_details += 1
        
        self.log(f"\n📊 Détails récupérés avec succès: {successful_details}/{len(self.all_activities)}")
        self.log(f"📊 Total photo IDs extraits: {len(self.all_photo_ids)}")
        
        # Étape 3: Analyser l'unicité des images
        self.log("\n🔍 ÉTAPE 3: ANALYSE D'UNICITÉ DES IMAGES")
        self.log("=" * 60)
        
        if len(self.all_photo_ids) == 0:
            self.log("❌ Aucun photo ID extrait, impossible d'analyser", "ERROR")
            return False
        
        # Compter les occurrences de chaque photo ID
        photo_id_counts = Counter([item['photo_id'] for item in self.all_photo_ids])
        unique_photo_ids = len(photo_id_counts)
        total_photo_ids = len(self.all_photo_ids)
        
        self.log(f"📊 Total photo IDs: {total_photo_ids}")
        self.log(f"📊 Photo IDs uniques: {unique_photo_ids}")
        self.log(f"📊 Taux d'unicité: {(unique_photo_ids/total_photo_ids)*100:.1f}%")
        
        # Détecter les doublons
        duplicates = {photo_id: count for photo_id, count in photo_id_counts.items() if count > 1}
        
        if duplicates:
            self.log(f"\n❌ DOUBLONS DÉTECTÉS! {len(duplicates)} photo IDs utilisés plusieurs fois:", "ERROR")
            
            for photo_id, count in duplicates.items():
                self.log(f"\n🔴 Photo ID: {photo_id} (utilisé {count} fois)", "ERROR")
                
                # Vérifier si c'est le photo ID problématique mentionné dans la review
                if photo_id == "photo-1624079576555-cc58a0d8fb7f":
                    self.log(f"   ⚠️  ATTENTION: C'est le photo ID problématique mentionné dans la review!", "ERROR")
                
                # Lister toutes les activités qui utilisent ce photo ID
                activities_with_this_id = [item for item in self.all_photo_ids if item['photo_id'] == photo_id]
                for item in activities_with_this_id:
                    self.log(f"   - {item['profile_name']}: {item['activity_title'][:60]}...", "ERROR")
            
            # Analyser les patterns de doublons
            self.log(f"\n🔍 ANALYSE DES PATTERNS DE DOUBLONS:")
            
            # Grouper par profil
            profile_usage = {}
            for item in self.all_photo_ids:
                profile = item['profile_name']
                if profile not in profile_usage:
                    profile_usage[profile] = []
                profile_usage[profile].append(item['photo_id'])
            
            for profile, photo_ids in profile_usage.items():
                unique_in_profile = len(set(photo_ids))
                total_in_profile = len(photo_ids)
                self.log(f"   {profile}: {unique_in_profile}/{total_in_profile} images uniques ({(unique_in_profile/total_in_profile)*100:.1f}%)")
            
            return False
        else:
            self.log(f"\n✅ AUCUN DOUBLON DÉTECTÉ!")
            self.log(f"✅ Toutes les {total_photo_ids} images sont uniques")
            self.log(f"✅ Le bug des images identiques n'est pas présent")
            
            # Afficher quelques exemples d'images
            self.log(f"\n📸 EXEMPLES D'IMAGES GÉNÉRÉES:")
            for i, item in enumerate(self.all_photo_ids[:5], 1):
                self.log(f"   {i}. {item['profile_name']}: {item['photo_id']}")
            
            return True
    
    def run_specific_bug_test(self):
        """Test spécifique pour reproduire le bug mentionné dans la review"""
        self.log("\n🐛 TEST SPÉCIFIQUE POUR REPRODUIRE LE BUG DE LA REVIEW")
        self.log("=" * 60)
        
        # Générer exactement comme dans la review: Rome, Italie avec culture, gastronomie, nature
        bug_test_profiles = [
            {"name": "Culture Rome", "interests": ["culture"], "suffix": "bug_culture"},
            {"name": "Gastronomie Rome", "interests": ["gastronomie"], "suffix": "bug_gastro"},
            {"name": "Nature Rome", "interests": ["nature"], "suffix": "bug_nature"},
        ]
        
        bug_photo_ids = []
        
        for profile in bug_test_profiles:
            success, activities = self.generate_activities_for_profile(
                profile["name"], 
                profile["interests"], 
                profile["suffix"]
            )
            
            if success and activities:
                # Prendre la première activité de chaque profil
                first_activity = activities[0]
                success, images = self.get_activity_details_and_extract_images(first_activity)
                
                if success and images:
                    photo_id = self.extract_unsplash_photo_id(images[0])
                    if photo_id:
                        bug_photo_ids.append({
                            'profile': profile["name"],
                            'photo_id': photo_id,
                            'title': first_activity.get('title', 'N/A')
                        })
                        self.log(f"   {profile['name']}: {photo_id}")
        
        # Vérifier si toutes les activités ont le même photo ID
        if len(bug_photo_ids) >= 3:
            unique_ids = set([item['photo_id'] for item in bug_photo_ids])
            
            if len(unique_ids) == 1:
                photo_id = list(unique_ids)[0]
                self.log(f"\n❌ BUG CONFIRMÉ: Toutes les activités utilisent le même photo ID: {photo_id}", "ERROR")
                
                if photo_id == "photo-1624079576555-cc58a0d8fb7f":
                    self.log(f"❌ C'est exactement le photo ID problématique mentionné dans la review!", "ERROR")
                
                return False
            else:
                self.log(f"\n✅ Pas de bug détecté: {len(unique_ids)} photo IDs différents utilisés")
                return True
        else:
            self.log(f"\n⚠️  Test incomplet: seulement {len(bug_photo_ids)} activités testées")
            return False

def main():
    """Point d'entrée principal"""
    print("🇫🇷 Test complet pour détecter le bug des images identiques - Rome, Italie")
    print("=" * 80)
    
    tester = ComprehensiveRomeImageTest()
    
    # Test complet
    comprehensive_success = tester.run_comprehensive_test()
    
    # Test spécifique pour le bug
    bug_test_success = tester.run_specific_bug_test()
    
    # Résumé final
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ FINAL")
    print("=" * 80)
    
    if comprehensive_success and bug_test_success:
        print("✅ TOUS LES TESTS RÉUSSIS")
        print("✅ Aucun problème d'images identiques détecté")
        print("✅ Le système génère des images uniques pour chaque activité")
    else:
        print("❌ PROBLÈMES DÉTECTÉS")
        if not comprehensive_success:
            print("❌ Test complet: Images identiques détectées")
        if not bug_test_success:
            print("❌ Test spécifique: Bug de la review confirmé")
    
    return comprehensive_success and bug_test_success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)