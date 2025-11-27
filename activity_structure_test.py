#!/usr/bin/env python3
"""
Test de la structure de données retournée par /api/activities/{id} après correction.

Ce test vérifie spécifiquement les champs ajoutés :
- coordinates (tableau [lat, lng])
- lat et lng (présents séparément)
- distance_from_center (nombre en km)
- duration_minutes (nombre de minutes)
- Champs de contact (full_address, phone, website, email, district, neighborhood)
- city, country (présents)
"""

import requests
import json
import sys
from datetime import datetime
import time

class ActivityStructureTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_session = f"test_structure_{int(time.time())}"
        
    def log(self, message, level="INFO"):
        """Log avec timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
    
    def generate_activity_for_paris(self):
        """Générer une activité pour Paris, France avec intérêts culture"""
        self.log("🎯 Génération d'une activité pour Paris, France avec intérêts 'culture'")
        
        test_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": self.test_session
        }
        
        request_data = {
            "destination": "Paris, France",
            "profile": test_profile
        }
        
        try:
            url = f"{self.api_url}/generate-activities"
            self.log(f"POST {url}")
            self.log(f"Payload: {json.dumps(request_data, indent=2)}")
            
            response = requests.post(
                url,
                json=request_data,
                headers={'Content-Type': 'application/json'},
                timeout=60
            )
            
            self.log(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                
                if activities:
                    activity_id = activities[0]['id']
                    activity_title = activities[0]['title']
                    self.log(f"✅ Activité générée avec succès!")
                    self.log(f"   ID: {activity_id}")
                    self.log(f"   Titre: {activity_title}")
                    self.log(f"   Nombre d'activités: {len(activities)}")
                    return activity_id
                else:
                    self.log("❌ Aucune activité générée", "ERROR")
                    return None
            else:
                self.log(f"❌ Erreur lors de la génération: {response.status_code}", "ERROR")
                try:
                    error_data = response.json()
                    self.log(f"   Détails: {error_data}", "ERROR")
                except:
                    self.log(f"   Réponse: {response.text}", "ERROR")
                return None
                
        except Exception as e:
            self.log(f"❌ Exception lors de la génération: {str(e)}", "ERROR")
            return None
    
    def test_activity_structure(self, activity_id):
        """Tester la structure de données de /api/activities/{id}?language=fr"""
        self.log(f"🔍 Test de la structure de données pour l'activité {activity_id}")
        
        try:
            url = f"{self.api_url}/activities/{activity_id}"
            params = {"language": "fr"}
            
            self.log(f"GET {url}?language=fr")
            
            response = requests.get(
                url,
                params=params,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            self.log(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                activity_data = response.json()
                
                self.log("✅ Activité récupérée avec succès!")
                self.log("📋 Vérification de la structure de données...")
                
                # Afficher le JSON complet
                self.log("📄 JSON COMPLET DE LA RÉPONSE:")
                print("=" * 80)
                print(json.dumps(activity_data, indent=2, ensure_ascii=False))
                print("=" * 80)
                
                # Vérifications spécifiques
                results = {}
                
                # 1. Vérifier coordinates (tableau [lat, lng])
                coordinates = activity_data.get('coordinates')
                if coordinates and isinstance(coordinates, list) and len(coordinates) == 2:
                    results['coordinates'] = f"✅ Présent: {coordinates} (tableau [lat, lng])"
                else:
                    results['coordinates'] = f"❌ Manquant ou incorrect: {coordinates}"
                
                # 2. Vérifier lat et lng séparément
                lat = activity_data.get('lat')
                lng = activity_data.get('lng')
                if lat is not None and lng is not None:
                    results['lat_lng_separate'] = f"✅ Présents: lat={lat}, lng={lng}"
                else:
                    results['lat_lng_separate'] = f"❌ Manquants: lat={lat}, lng={lng}"
                
                # 3. Vérifier distance_from_center
                distance = activity_data.get('distance_from_center')
                if distance is not None and isinstance(distance, (int, float)):
                    results['distance_from_center'] = f"✅ Présent: {distance} km"
                else:
                    results['distance_from_center'] = f"❌ Manquant ou incorrect: {distance}"
                
                # 4. Vérifier duration_minutes
                duration = activity_data.get('duration_minutes')
                if duration is not None and isinstance(duration, (int, float)):
                    results['duration_minutes'] = f"✅ Présent: {duration} minutes"
                else:
                    results['duration_minutes'] = f"❌ Manquant ou incorrect: {duration}"
                
                # 5. Vérifier city et country
                city = activity_data.get('city')
                country = activity_data.get('country')
                if city and country:
                    results['city_country'] = f"✅ Présents: city='{city}', country='{country}'"
                else:
                    results['city_country'] = f"❌ Manquants: city='{city}', country='{country}'"
                
                # 6. Vérifier les champs de contact
                contact_fields = {
                    'full_address': activity_data.get('full_address'),
                    'phone': activity_data.get('phone'),
                    'website': activity_data.get('website'),
                    'email': activity_data.get('email'),
                    'district': activity_data.get('district'),
                    'neighborhood': activity_data.get('neighborhood')
                }
                
                contact_present = []
                contact_missing = []
                
                for field, value in contact_fields.items():
                    if value is not None and value != "":
                        contact_present.append(f"{field}='{value}'")
                    else:
                        contact_missing.append(field)
                
                if contact_present:
                    results['contact_fields_present'] = f"✅ Champs de contact présents: {', '.join(contact_present)}"
                else:
                    results['contact_fields_present'] = "⚠️ Aucun champ de contact présent"
                
                if contact_missing:
                    results['contact_fields_missing'] = f"⚠️ Champs de contact manquants: {', '.join(contact_missing)}"
                
                # Afficher les résultats de vérification
                self.log("\n📊 RÉSULTATS DE LA VÉRIFICATION:")
                print("=" * 60)
                for key, result in results.items():
                    print(f"{result}")
                print("=" * 60)
                
                # Compter les succès
                success_count = sum(1 for result in results.values() if result.startswith("✅"))
                total_checks = len([k for k in results.keys() if not k.endswith('_missing')])
                
                self.log(f"📈 Score: {success_count}/{total_checks} vérifications réussies")
                
                return activity_data, results
                
            else:
                self.log(f"❌ Erreur lors de la récupération: {response.status_code}", "ERROR")
                try:
                    error_data = response.json()
                    self.log(f"   Détails: {error_data}", "ERROR")
                except:
                    self.log(f"   Réponse: {response.text}", "ERROR")
                return None, {}
                
        except Exception as e:
            self.log(f"❌ Exception lors du test: {str(e)}", "ERROR")
            return None, {}
    
    def run_complete_test(self):
        """Exécuter le test complet selon les spécifications"""
        self.log("🚀 DÉBUT DU TEST DE STRUCTURE DE DONNÉES /api/activities/{id}")
        self.log("=" * 80)
        
        # Étape 1: Générer une activité pour Paris, France
        self.log("📍 ÉTAPE 1: Génération d'activité pour Paris, France")
        activity_id = self.generate_activity_for_paris()
        
        if not activity_id:
            self.log("❌ ÉCHEC: Impossible de générer une activité", "ERROR")
            return False
        
        # Petite pause pour s'assurer que l'activité est sauvegardée
        time.sleep(2)
        
        # Étape 2: Vérifier la structure de données
        self.log("\n📋 ÉTAPE 2: Vérification de la structure de données")
        activity_data, results = self.test_activity_structure(activity_id)
        
        if not activity_data:
            self.log("❌ ÉCHEC: Impossible de récupérer l'activité", "ERROR")
            return False
        
        # Étape 3: Résumé final
        self.log("\n🎯 RÉSUMÉ FINAL")
        self.log("=" * 80)
        
        success_count = sum(1 for result in results.values() if result.startswith("✅"))
        total_checks = len([k for k in results.keys() if not k.endswith('_missing')])
        
        if success_count >= 4:  # Au moins 4 vérifications sur 5 principales
            self.log("🎉 TEST RÉUSSI: La structure de données est conforme!")
            self.log(f"   ✅ {success_count}/{total_checks} vérifications réussies")
            self.log(f"   📄 JSON complet affiché ci-dessus pour vérification visuelle")
            return True
        else:
            self.log("⚠️ TEST PARTIELLEMENT RÉUSSI: Certains champs manquent")
            self.log(f"   📊 {success_count}/{total_checks} vérifications réussies")
            self.log(f"   📄 JSON complet affiché ci-dessus pour vérification visuelle")
            return False

def main():
    """Point d'entrée principal"""
    print("🧪 TEST DE STRUCTURE DE DONNÉES - /api/activities/{id}")
    print("Demande de révision: Test des champs coordinates, distance_from_center, duration_minutes, etc.")
    print("=" * 100)
    
    tester = ActivityStructureTester()
    success = tester.run_complete_test()
    
    print("\n" + "=" * 100)
    if success:
        print("✅ TEST TERMINÉ AVEC SUCCÈS")
        sys.exit(0)
    else:
        print("⚠️ TEST TERMINÉ AVEC DES PROBLÈMES")
        sys.exit(1)

if __name__ == "__main__":
    main()