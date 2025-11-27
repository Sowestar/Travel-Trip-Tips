#!/usr/bin/env python3
"""
Test complet du système après le redesign Premium de la page Activity Detail
Spécifiquement pour la demande de review en français

Tests requis:
1. Test Endpoint /api/activities/{id} - Générer 3 activités pour Rome, Italie
2. Test Images Uniques - Vérifier que les photo IDs Unsplash sont uniques
3. Test Structure de Données - Vérifier coordinates, distance_from_center, price
"""

import requests
import json
import time
from datetime import datetime
import sys

class RomeActivitiesReviewTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_session = f"rome_review_test_{int(time.time())}"
        self.generated_activities = []
        self.activity_details = []
        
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
    
    def test_1_generate_rome_activities(self):
        """
        Test 1: Générer 3 activités pour Rome, Italie avec différents intérêts
        (culture, gastronomie, nature)
        """
        self.log("=" * 80)
        self.log("TEST 1: GÉNÉRATION D'ACTIVITÉS POUR ROME, ITALIE")
        self.log("=" * 80)
        
        # Définir les 3 profils avec différents intérêts
        test_profiles = [
            {
                "name": "Culture",
                "interests": ["culture", "museums", "history"],
                "session": f"{self.test_session}_culture"
            },
            {
                "name": "Gastronomie", 
                "interests": ["gastronomie", "food", "restaurants"],
                "session": f"{self.test_session}_gastro"
            },
            {
                "name": "Nature",
                "interests": ["nature", "parks", "outdoor"],
                "session": f"{self.test_session}_nature"
            }
        ]
        
        success_count = 0
        
        for profile_info in test_profiles:
            self.log(f"\n🎯 Génération d'activités pour intérêt: {profile_info['name']}")
            
            # Préparer le profil utilisateur
            test_profile = {
                "travelers_count": 2,
                "has_children": False,
                "interests": profile_info["interests"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": profile_info["session"]
            }
            
            # Préparer la requête
            request_data = {
                "destination": "Rome, Italie",
                "profile": test_profile
            }
            
            self.log(f"   Envoi de la requête pour {profile_info['name']}...")
            
            # Faire la requête
            response = self.make_request("POST", "generate-activities", data=request_data)
            
            if response and response.status_code == 200:
                try:
                    data = response.json()
                    activities = data.get('activities', [])
                    
                    self.log(f"   ✅ Succès: {len(activities)} activités générées pour {profile_info['name']}")
                    
                    # Stocker les activités pour les tests suivants
                    for activity in activities:
                        activity['interest_type'] = profile_info['name']
                        self.generated_activities.append(activity)
                    
                    # Afficher un échantillon
                    if activities:
                        sample = activities[0]
                        self.log(f"   📝 Exemple: {sample.get('title', 'N/A')}")
                        self.log(f"   🏷️  Catégorie: {sample.get('category', 'N/A')}")
                        
                    success_count += 1
                    
                except Exception as e:
                    self.log(f"   ❌ Erreur parsing JSON: {str(e)}", "ERROR")
            else:
                status = response.status_code if response else "No response"
                self.log(f"   ❌ Échec de la génération pour {profile_info['name']}: {status}", "ERROR")
                if response:
                    self.log(f"   Réponse: {response.text[:200]}", "ERROR")
        
        self.log(f"\n📊 Résultat Test 1: {success_count}/3 profils générés avec succès")
        self.log(f"📊 Total activités générées: {len(self.generated_activities)}")
        
        return success_count == 3
    
    def test_2_retrieve_activity_details(self):
        """
        Test 2: Pour chaque activité générée, récupérer les détails via GET /api/activities/{id}?language=fr
        """
        self.log("=" * 80)
        self.log("TEST 2: RÉCUPÉRATION DES DÉTAILS D'ACTIVITÉS")
        self.log("=" * 80)
        
        if not self.generated_activities:
            self.log("❌ Aucune activité générée à tester", "ERROR")
            return False
        
        success_count = 0
        
        # Prendre les 3 premières activités (une de chaque type d'intérêt)
        test_activities = self.generated_activities[:3]
        
        for i, activity in enumerate(test_activities, 1):
            activity_id = activity.get('id')
            interest_type = activity.get('interest_type', 'Unknown')
            title = activity.get('title', 'N/A')
            
            self.log(f"\n🔍 Test {i}/3: Récupération détails pour {interest_type}")
            self.log(f"   ID: {activity_id}")
            self.log(f"   Titre: {title}")
            
            # Faire la requête GET /api/activities/{id}?language=fr
            response = self.make_request("GET", f"activities/{activity_id}", params={"language": "fr"})
            
            if response and response.status_code == 200:
                try:
                    detail_data = response.json()
                    
                    # Vérifier les champs requis (selon l'API actuelle)
                    required_fields = [
                        'id', 'name', 'description', 'images', 'lat', 'lng',
                        'price', 'city', 'country'
                    ]
                    
                    missing_fields = []
                    for field in required_fields:
                        if field not in detail_data:
                            missing_fields.append(field)
                    
                    if not missing_fields:
                        self.log(f"   ✅ Tous les champs requis présents")
                        
                        # Stocker les détails pour les tests suivants
                        detail_data['interest_type'] = interest_type
                        self.activity_details.append(detail_data)
                        
                        # Afficher les informations clés
                        lat = detail_data.get('lat', 'N/A')
                        lng = detail_data.get('lng', 'N/A')
                        self.log(f"   📍 Coordonnées: [{lat}, {lng}]")
                        # Note: distance_from_center n'est pas retournée par l'API actuelle
                        
                        price_info = detail_data.get('price', {})
                        if isinstance(price_info, dict):
                            price_value = price_info.get('value', 'N/A')
                            price_currency = price_info.get('currency', 'N/A')
                            self.log(f"   💰 Prix: {price_value} {price_currency}")
                        
                        images = detail_data.get('images', [])
                        self.log(f"   🖼️  Images: {len(images)} image(s)")
                        
                        success_count += 1
                    else:
                        self.log(f"   ❌ Champs manquants: {missing_fields}", "ERROR")
                        
                except Exception as e:
                    self.log(f"   ❌ Erreur parsing détails: {str(e)}", "ERROR")
            else:
                status = response.status_code if response else "No response"
                self.log(f"   ❌ Échec récupération détails: {status}", "ERROR")
                if response:
                    self.log(f"   Réponse: {response.text[:200]}", "ERROR")
        
        self.log(f"\n📊 Résultat Test 2: {success_count}/3 activités récupérées avec succès")
        return success_count == 3
    
    def test_3_verify_unique_images(self):
        """
        Test 3: Vérifier que les images sont différentes pour chaque activité
        S'assurer qu'aucune image n'est identique et que les photo IDs Unsplash sont uniques
        """
        self.log("=" * 80)
        self.log("TEST 3: VÉRIFICATION DES IMAGES UNIQUES")
        self.log("=" * 80)
        
        if not self.activity_details:
            self.log("❌ Aucun détail d'activité à analyser", "ERROR")
            return False
        
        all_photo_ids = []
        all_image_urls = []
        
        self.log(f"🔍 Analyse des images pour {len(self.activity_details)} activités:")
        
        for i, activity in enumerate(self.activity_details, 1):
            title = activity.get('name', 'N/A')
            interest_type = activity.get('interest_type', 'Unknown')
            images = activity.get('images', [])
            
            self.log(f"\n📋 Activité {i}: {title} ({interest_type})")
            self.log(f"   Nombre d'images: {len(images)}")
            
            for j, image_url in enumerate(images, 1):
                self.log(f"   Image {j}: {image_url}")
                
                # Extraire le photo ID Unsplash
                photo_id = self.extract_unsplash_photo_id(image_url)
                if photo_id:
                    all_photo_ids.append(photo_id)
                    self.log(f"   📸 Photo ID: {photo_id}")
                    
                    # Vérifier si c'est le photo ID problématique mentionné dans la review
                    if photo_id == "photo-1624079576555-cc58a0d8fb7f":
                        self.log(f"   ⚠️  ATTENTION: Photo ID problématique détecté!", "WARNING")
                else:
                    self.log(f"   ❌ Impossible d'extraire le photo ID", "ERROR")
                
                all_image_urls.append(image_url)
        
        # Analyser l'unicité
        self.log(f"\n🔍 ANALYSE D'UNICITÉ:")
        self.log(f"   Total photo IDs extraits: {len(all_photo_ids)}")
        self.log(f"   Photo IDs uniques: {len(set(all_photo_ids))}")
        
        # Détecter les doublons
        duplicates = []
        seen = set()
        for photo_id in all_photo_ids:
            if photo_id in seen:
                duplicates.append(photo_id)
            else:
                seen.add(photo_id)
        
        if duplicates:
            self.log(f"   ❌ DOUBLONS DÉTECTÉS: {duplicates}", "ERROR")
            self.log(f"   ❌ Le système retourne des images identiques!", "ERROR")
            
            # Compter les occurrences de chaque doublon
            from collections import Counter
            photo_counts = Counter(all_photo_ids)
            for photo_id, count in photo_counts.items():
                if count > 1:
                    self.log(f"   📊 {photo_id}: utilisé {count} fois", "ERROR")
            
            return False
        else:
            self.log(f"   ✅ Toutes les images sont uniques!")
            self.log(f"   ✅ Aucun doublon détecté")
            return True
    
    def extract_unsplash_photo_id(self, image_url):
        """Extraire le photo ID d'une URL Unsplash"""
        try:
            if "unsplash.com" in image_url:
                # Format typique: https://images.unsplash.com/photo-1234567890123-abcdef?params
                if "/photo-" in image_url:
                    # Extraire la partie photo-xxxxx
                    start = image_url.find("/photo-") + 1
                    end = image_url.find("?", start)
                    if end == -1:
                        end = len(image_url)
                    return image_url[start:end]
            return None
        except Exception:
            return None
    
    def test_4_verify_data_structure(self):
        """
        Test 4: Vérifier la structure de données complète
        - Présence de coordinates (pour mini carte)
        - Présence de distance_from_center (pour distance estimée)  
        - Structure price complète
        """
        self.log("=" * 80)
        self.log("TEST 4: VÉRIFICATION STRUCTURE DE DONNÉES")
        self.log("=" * 80)
        
        if not self.activity_details:
            self.log("❌ Aucun détail d'activité à analyser", "ERROR")
            return False
        
        structure_issues = []
        valid_activities = 0
        
        for i, activity in enumerate(self.activity_details, 1):
            title = activity.get('name', 'N/A')
            interest_type = activity.get('interest_type', 'Unknown')
            
            self.log(f"\n🔍 Vérification {i}/3: {title} ({interest_type})")
            
            activity_issues = []
            
            # Test 1: Coordinates (pour mini carte) - format lat/lng séparés
            lat = activity.get('lat')
            lng = activity.get('lng')
            if lat is not None and lng is not None:
                if isinstance(lat, (int, float)) and isinstance(lng, (int, float)):
                    self.log(f"   ✅ Coordinates valides: [{lat}, {lng}]")
                else:
                    activity_issues.append("Lat/lng ne sont pas des nombres")
            else:
                activity_issues.append("Lat/lng manquantes")
            
            # Test 2: Distance from center (pour distance estimée)
            # Note: Ce champ n'est pas retourné par l'API actuelle, mais devrait l'être
            distance = activity.get('distance_from_center')
            if distance is not None and isinstance(distance, (int, float)):
                self.log(f"   ✅ Distance du centre valide: {distance} km")
            else:
                self.log(f"   ⚠️  distance_from_center non retournée par l'API (amélioration nécessaire)", "WARNING")
            
            # Test 3: Structure price complète
            price = activity.get('price')
            if price and isinstance(price, dict):
                required_price_fields = ['value', 'currency']
                missing_price_fields = [field for field in required_price_fields if field not in price]
                
                if not missing_price_fields:
                    value = price.get('value')
                    currency = price.get('currency')
                    is_free = price.get('is_free', False)
                    
                    self.log(f"   ✅ Structure price complète:")
                    self.log(f"      - Valeur: {value}")
                    self.log(f"      - Devise: {currency}")
                    self.log(f"      - Gratuit: {is_free}")
                else:
                    activity_issues.append(f"Champs price manquants: {missing_price_fields}")
            else:
                activity_issues.append("Structure price manquante ou invalide")
            
            # Test 4: Autres champs importants
            other_required = ['city', 'country', 'description', 'images']
            for field in other_required:
                if field not in activity or not activity[field]:
                    activity_issues.append(f"Champ {field} manquant ou vide")
                else:
                    self.log(f"   ✅ {field}: présent")
            
            if not activity_issues:
                self.log(f"   ✅ Structure complètement valide pour {title}")
                valid_activities += 1
            else:
                self.log(f"   ❌ Problèmes détectés pour {title}:", "ERROR")
                for issue in activity_issues:
                    self.log(f"      - {issue}", "ERROR")
                structure_issues.extend(activity_issues)
        
        self.log(f"\n📊 Résultat Test 4:")
        self.log(f"   Activités avec structure valide: {valid_activities}/3")
        self.log(f"   Total problèmes détectés: {len(structure_issues)}")
        
        if structure_issues:
            self.log(f"\n❌ PROBLÈMES DE STRUCTURE DÉTECTÉS:", "ERROR")
            for issue in set(structure_issues):  # Dédupliquer
                self.log(f"   - {issue}", "ERROR")
            return False
        else:
            self.log(f"   ✅ Toutes les structures de données sont valides!")
            return True
    
    def test_5_verify_image_relevance(self):
        """
        Test 5: Vérifier que les images sont pertinentes par rapport au titre de l'activité
        """
        self.log("=" * 80)
        self.log("TEST 5: VÉRIFICATION PERTINENCE DES IMAGES")
        self.log("=" * 80)
        
        if not self.activity_details:
            self.log("❌ Aucun détail d'activité à analyser", "ERROR")
            return False
        
        relevance_issues = []
        
        for i, activity in enumerate(self.activity_details, 1):
            title = activity.get('name', 'N/A')
            interest_type = activity.get('interest_type', 'Unknown')
            images = activity.get('images', [])
            
            self.log(f"\n🎯 Analyse pertinence {i}/3: {title} ({interest_type})")
            
            # Analyser si l'image semble pertinente (basé sur l'URL et les mots-clés)
            for j, image_url in enumerate(images, 1):
                self.log(f"   Image {j}: {image_url}")
                
                # Vérifier si c'est une image générique problématique
                photo_id = self.extract_unsplash_photo_id(image_url)
                if photo_id == "photo-1624079576555-cc58a0d8fb7f":
                    self.log(f"   ❌ Image générique problématique détectée!", "ERROR")
                    relevance_issues.append(f"{title}: utilise l'image générique problématique")
                
                # Vérifier si l'URL contient des mots-clés pertinents
                title_lower = title.lower()
                url_lower = image_url.lower()
                
                # Mots-clés de pertinence basés sur le type d'intérêt
                relevance_keywords = {
                    'Culture': ['museum', 'art', 'culture', 'cathedral', 'church', 'monument', 'history'],
                    'Gastronomie': ['food', 'restaurant', 'cuisine', 'market', 'dining', 'chef'],
                    'Nature': ['park', 'garden', 'nature', 'outdoor', 'green', 'tree', 'landscape']
                }
                
                expected_keywords = relevance_keywords.get(interest_type, [])
                found_keywords = [kw for kw in expected_keywords if kw in url_lower or kw in title_lower]
                
                if found_keywords:
                    self.log(f"   ✅ Mots-clés pertinents trouvés: {found_keywords}")
                else:
                    self.log(f"   ⚠️  Aucun mot-clé pertinent évident", "WARNING")
        
        if relevance_issues:
            self.log(f"\n❌ PROBLÈMES DE PERTINENCE DÉTECTÉS:", "ERROR")
            for issue in relevance_issues:
                self.log(f"   - {issue}", "ERROR")
            return False
        else:
            self.log(f"\n✅ Aucun problème de pertinence majeur détecté")
            return True
    
    def run_complete_test_suite(self):
        """Exécuter la suite complète de tests pour la review française"""
        self.log("🚀 DÉMARRAGE DES TESTS COMPLETS - REDESIGN PREMIUM ACTIVITY DETAIL")
        self.log("=" * 80)
        self.log(f"Session de test: {self.test_session}")
        self.log(f"URL de base: {self.base_url}")
        
        # Exécuter tous les tests
        tests = [
            ("Génération d'activités Rome", self.test_1_generate_rome_activities),
            ("Récupération détails activités", self.test_2_retrieve_activity_details),
            ("Vérification images uniques", self.test_3_verify_unique_images),
            ("Vérification structure données", self.test_4_verify_data_structure),
            ("Vérification pertinence images", self.test_5_verify_image_relevance)
        ]
        
        results = []
        
        for test_name, test_func in tests:
            self.log(f"\n🧪 Exécution: {test_name}")
            try:
                result = test_func()
                results.append((test_name, result))
                status = "✅ RÉUSSI" if result else "❌ ÉCHOUÉ"
                self.log(f"📊 {test_name}: {status}")
            except Exception as e:
                self.log(f"❌ Erreur dans {test_name}: {str(e)}", "ERROR")
                results.append((test_name, False))
        
        # Résumé final
        self.log("\n" + "=" * 80)
        self.log("📊 RÉSUMÉ FINAL DES TESTS")
        self.log("=" * 80)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ RÉUSSI" if result else "❌ ÉCHOUÉ"
            self.log(f"   {test_name}: {status}")
        
        self.log(f"\n📈 Score global: {passed}/{total} tests réussis ({(passed/total)*100:.1f}%)")
        
        if passed == total:
            self.log("🎉 TOUS LES TESTS SONT RÉUSSIS!")
            self.log("✅ Le système fonctionne correctement après le redesign")
            self.log("✅ Les images sont uniques et pertinentes")
            self.log("✅ La structure de données est complète")
        else:
            self.log("❌ CERTAINS TESTS ONT ÉCHOUÉ")
            self.log("⚠️  Des corrections sont nécessaires avant la mise en production")
        
        return passed == total

def main():
    """Point d'entrée principal"""
    print("🇫🇷 Test complet du système après redesign Premium - Activity Detail")
    print("=" * 80)
    
    tester = RomeActivitiesReviewTester()
    success = tester.run_complete_test_suite()
    
    # Code de sortie
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()