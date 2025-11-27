#!/usr/bin/env python3
"""
Diagnostic Test for ActivityCards Image and Title System
Based on French review request for Rome, Italy destination
"""

import requests
import json
import time
import re
from datetime import datetime
import os

class ImageDiagnosticTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_session = "diagnostic_images_001"
        
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
    
    def extract_photo_id(self, image_url):
        """Extract Photo ID from Unsplash URL"""
        if not image_url:
            return None
        
        # Pattern: photo-XXXXXXXXX or similar
        match = re.search(r'photo-([a-zA-Z0-9_-]+)', image_url)
        if match:
            return match.group(1)
        
        # Alternative pattern for Unsplash IDs
        match = re.search(r'/([a-zA-Z0-9_-]{11})/', image_url)
        if match:
            return match.group(1)
        
        return "unknown"
    
    def test_generate_activities_rome(self):
        """Test 1: Generate activities for Rome with detailed analysis"""
        self.log("🎯 TEST 1: Génération d'activités avec analyse détaillée", "TEST")
        self.log("=" * 60)
        
        # Exact payload from review request
        payload = {
            "destination": "Rome, Italie",
            "profile": {
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture"],
                "language": "fr",
                "transport_mode": "walking",
                "user_session": self.test_session
            },
            "search_type": "simple"
        }
        
        self.log(f"Sending request to: {self.api_url}/generate-activities")
        self.log(f"Payload: {json.dumps(payload, indent=2)}")
        
        try:
            response = requests.post(
                f"{self.api_url}/generate-activities",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=60
            )
            
            self.log(f"Response Status: {response.status_code}")
            
            if response.status_code != 200:
                self.log(f"❌ ERREUR: Status {response.status_code}", "ERROR")
                try:
                    error_data = response.json()
                    self.log(f"Error details: {error_data}", "ERROR")
                except:
                    self.log(f"Error text: {response.text}", "ERROR")
                return False, {}
            
            data = response.json()
            activities = data.get('activities', [])
            
            self.log(f"✅ Activités générées: {len(activities)}")
            
            if len(activities) < 3:
                self.log(f"❌ Pas assez d'activités générées: {len(activities)}", "ERROR")
                return False, {}
            
            # Analyze first 3 activities as requested
            analysis_results = {
                'activities': [],
                'photo_ids': [],
                'titles': [],
                'image_urls': [],
                'images_arrays': []
            }
            
            self.log("\n📋 ANALYSE DES 3 PREMIÈRES ACTIVITÉS:")
            self.log("-" * 50)
            
            for i, activity in enumerate(activities[:3]):
                activity_num = i + 1
                
                # Extract required fields
                title = activity.get('title', 'NO TITLE')
                image_url = activity.get('image_url', '')
                images_array = activity.get('images', [])
                
                # Extract Photo ID
                photo_id = self.extract_photo_id(image_url)
                
                self.log(f"\n🔍 ACTIVITÉ {activity_num}:")
                self.log(f"   Title: {title}")
                self.log(f"   Image URL: {image_url}")
                self.log(f"   Images Array: {images_array}")
                self.log(f"   Photo ID: photo-{photo_id}")
                
                # Store for comparison
                analysis_results['activities'].append(activity)
                analysis_results['photo_ids'].append(photo_id)
                analysis_results['titles'].append(title)
                analysis_results['image_urls'].append(image_url)
                analysis_results['images_arrays'].append(images_array)
                
                # Check if title is visible (not empty/null)
                if title and title != 'NO TITLE' and len(title.strip()) > 0:
                    self.log(f"   ✅ Titre visible: '{title}'")
                else:
                    self.log(f"   ❌ Titre non visible ou vide")
            
            return True, analysis_results
            
        except Exception as e:
            self.log(f"❌ EXCEPTION: {str(e)}", "ERROR")
            return False, {}
    
    def analyze_photo_ids(self, analysis_results):
        """Test 2: Verify Photo IDs are different"""
        self.log("\n🔍 TEST 2: Vérification des Photo IDs", "TEST")
        self.log("=" * 60)
        
        photo_ids = analysis_results.get('photo_ids', [])
        
        if len(photo_ids) < 3:
            self.log("❌ Pas assez de Photo IDs à analyser", "ERROR")
            return False
        
        self.log("📊 ANALYSE DES PHOTO IDs:")
        for i, photo_id in enumerate(photo_ids):
            self.log(f"   Activité {i+1}: photo-{photo_id}")
        
        # Check for duplicates
        unique_ids = set(photo_ids)
        
        self.log(f"\n📈 RÉSULTATS:")
        self.log(f"   Total Photo IDs: {len(photo_ids)}")
        self.log(f"   Photo IDs uniques: {len(unique_ids)}")
        
        if len(unique_ids) == len(photo_ids):
            self.log("   ✅ SUCCÈS: Tous les Photo IDs sont DIFFÉRENTS")
            return True
        else:
            self.log("   ❌ PROBLÈME: Des Photo IDs sont IDENTIQUES")
            
            # Find duplicates
            duplicates = []
            for photo_id in photo_ids:
                if photo_ids.count(photo_id) > 1 and photo_id not in duplicates:
                    duplicates.append(photo_id)
            
            self.log(f"   🚨 Photo IDs dupliqués: {duplicates}")
            return False
    
    def test_unsplash_urls(self, analysis_results):
        """Test 3: Test Unsplash URLs accessibility"""
        self.log("\n🌐 TEST 3: Vérification des URLs Unsplash", "TEST")
        self.log("=" * 60)
        
        image_urls = analysis_results.get('image_urls', [])
        
        if not image_urls:
            self.log("❌ Aucune URL d'image à tester", "ERROR")
            return False
        
        all_accessible = True
        
        for i, url in enumerate(image_urls):
            if not url:
                self.log(f"   Activité {i+1}: URL vide")
                all_accessible = False
                continue
            
            self.log(f"   🔗 Test URL {i+1}: {url[:80]}...")
            
            try:
                response = requests.head(url, timeout=10, allow_redirects=True)
                
                if response.status_code == 200:
                    self.log(f"   ✅ Activité {i+1}: HTTP 200 - Image accessible")
                elif 300 <= response.status_code < 400:
                    self.log(f"   ⚠️  Activité {i+1}: HTTP {response.status_code} - Redirection")
                    final_url = response.headers.get('Location', 'Unknown')
                    self.log(f"      Redirigé vers: {final_url[:80]}...")
                else:
                    self.log(f"   ❌ Activité {i+1}: HTTP {response.status_code} - Erreur")
                    all_accessible = False
                    
            except Exception as e:
                self.log(f"   ❌ Activité {i+1}: Exception - {str(e)}")
                all_accessible = False
        
        return all_accessible
    
    def check_backend_logs(self):
        """Test 4: Check backend logs for image generation issues"""
        self.log("\n📋 TEST 4: Vérification des logs backend", "TEST")
        self.log("=" * 60)
        
        # Check supervisor logs for backend
        log_patterns = [
            "Using fallback with hash",
            "validated images", 
            "Image search failed",
            "🔍 Enhanced image search for:",
            "✅ Selected X validated images",
            "Built N search queries"
        ]
        
        try:
            # Try to read supervisor logs
            import subprocess
            
            self.log("🔍 Recherche dans les logs supervisor...")
            
            # Get backend logs
            result = subprocess.run(
                ['tail', '-n', '100', '/var/log/supervisor/backend.err.log'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logs = result.stdout
                log_lines = logs.split('\n')
                self.log(f"📄 Logs récupérés: {len(log_lines)} lignes")
                
                found_patterns = {}
                for pattern in log_patterns:
                    count = logs.count(pattern)
                    found_patterns[pattern] = count
                    if count > 0:
                        self.log(f"   ✅ Trouvé '{pattern}': {count} fois")
                    else:
                        self.log(f"   ❌ Non trouvé: '{pattern}'")
                
                return found_patterns
            else:
                self.log(f"❌ Erreur lecture logs: {result.stderr}", "ERROR")
                return {}
                
        except Exception as e:
            self.log(f"❌ Exception lors de la lecture des logs: {str(e)}", "ERROR")
            return {}
    
    def diagnose_problem(self, analysis_results, photo_ids_ok, urls_ok, log_patterns):
        """Provide diagnostic of the root cause"""
        self.log("\n🔬 DIAGNOSTIC DU PROBLÈME", "DIAGNOSTIC")
        self.log("=" * 60)
        
        photo_ids = analysis_results.get('photo_ids', [])
        titles = analysis_results.get('titles', [])
        
        # Check titles visibility
        visible_titles = [t for t in titles if t and t.strip() and t != 'NO TITLE']
        titles_ok = len(visible_titles) == len(titles)
        
        self.log("📊 RÉSUMÉ DES TESTS:")
        self.log(f"   ✅ Titres visibles: {len(visible_titles)}/{len(titles)}")
        self.log(f"   {'✅' if photo_ids_ok else '❌'} Photo IDs différents: {photo_ids_ok}")
        self.log(f"   {'✅' if urls_ok else '❌'} URLs accessibles: {urls_ok}")
        
        # Diagnostic logic
        if not photo_ids_ok:
            # All images have same ID - backend hash problem
            unique_ids = set(photo_ids)
            if len(unique_ids) == 1:
                self.log("\n🚨 CAUSE RACINE IDENTIFIÉE:")
                self.log("   ❌ PROBLÈME: Toutes les images ont le MÊME Photo ID")
                self.log("   🔧 CAUSE: Problème dans la fonction hash backend")
                self.log("   💡 SOLUTIONS POSSIBLES:")
                self.log("      - Le hash n'est pas calculé correctement")
                self.log("      - Le code de génération d'images n'est pas exécuté")
                self.log("      - Problème dans l'API Unsplash ou la clé API")
                
                # Check for fallback usage
                if log_patterns.get("Using fallback with hash", 0) > 0:
                    self.log("   ⚠️  DÉTECTÉ: Utilisation du fallback hash")
                    self.log("      - Le système utilise des images de fallback")
                    self.log("      - L'API Unsplash pourrait être indisponible")
                
        elif photo_ids_ok and not urls_ok:
            self.log("\n🚨 CAUSE RACINE IDENTIFIÉE:")
            self.log("   ❌ PROBLÈME: Photo IDs différents mais URLs inaccessibles")
            self.log("   🔧 CAUSE: Problème de connectivité ou URLs invalides")
            self.log("   💡 SOLUTIONS POSSIBLES:")
            self.log("      - Vérifier la connectivité réseau")
            self.log("      - Vérifier la validité des URLs Unsplash")
            
        elif not titles_ok:
            self.log("\n🚨 CAUSE RACINE IDENTIFIÉE:")
            self.log("   ❌ PROBLÈME: Titres non visibles")
            self.log("   🔧 CAUSE: Problème dans la génération ou l'affichage des titres")
            self.log("   💡 SOLUTIONS POSSIBLES:")
            self.log("      - Vérifier la génération AI des titres")
            self.log("      - Vérifier l'affichage frontend des titres")
            
        elif photo_ids_ok and urls_ok and titles_ok:
            self.log("\n✅ DIAGNOSTIC POSITIF:")
            self.log("   ✅ Tous les tests sont RÉUSSIS")
            self.log("   ✅ Le système d'images et titres fonctionne correctement")
            self.log("   💡 Le problème rapporté pourrait être:")
            self.log("      - Un problème temporaire résolu")
            self.log("      - Un problème de cache navigateur")
            self.log("      - Un problème spécifique à certaines conditions")
        
        # Additional diagnostics based on logs
        if log_patterns:
            self.log("\n📋 ANALYSE DES LOGS:")
            enhanced_search_count = log_patterns.get("🔍 Enhanced image search for:", 0)
            if enhanced_search_count > 0:
                self.log(f"   ✅ Recherche d'images améliorée active: {enhanced_search_count} fois")
            else:
                self.log("   ❌ Recherche d'images améliorée non détectée")
            
            validated_images = log_patterns.get("validated images", 0)
            if validated_images > 0:
                self.log(f"   ✅ Images validées: {validated_images} fois")
            else:
                self.log("   ❌ Validation d'images non détectée")
    
    def run_full_diagnostic(self):
        """Run complete diagnostic test suite"""
        self.log("🚀 DÉMARRAGE DU DIAGNOSTIC COMPLET", "START")
        self.log("Diagnostic du système d'images et titres des ActivityCards")
        self.log("Objectif: Identifier pourquoi les images sont identiques et les titres pas visibles")
        self.log("=" * 80)
        
        # Test 1: Generate activities
        success, analysis_results = self.test_generate_activities_rome()
        if not success:
            self.log("❌ ÉCHEC: Impossible de générer les activités", "FATAL")
            return False
        
        # Test 2: Analyze Photo IDs
        photo_ids_ok = self.analyze_photo_ids(analysis_results)
        
        # Test 3: Test Unsplash URLs
        urls_ok = self.test_unsplash_urls(analysis_results)
        
        # Test 4: Check backend logs
        log_patterns = self.check_backend_logs()
        
        # Final diagnostic
        self.diagnose_problem(analysis_results, photo_ids_ok, urls_ok, log_patterns)
        
        self.log("\n🏁 DIAGNOSTIC TERMINÉ", "END")
        self.log("=" * 80)
        
        return True

if __name__ == "__main__":
    tester = ImageDiagnosticTester()
    tester.run_full_diagnostic()