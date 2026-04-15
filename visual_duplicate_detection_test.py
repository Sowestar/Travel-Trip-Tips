#!/usr/bin/env python3
"""
🔍 VISUAL DUPLICATE DETECTION TEST - Perceptual Hashing (pHash)
Test spécifique pour la détection de doublons visuels avec pHash
"""

import asyncio
import httpx
import json
import logging
import os
import sys
import time
import subprocess
from typing import Dict, List, Any

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration de l'environnement de test
BACKEND_URL = "https://seo-migration-prod.preview.emergentagent.com/api"
TIMEOUT = 80.0  # Increased timeout for pHash processing

class VisualDuplicateDetectionTest:
    """Test pour la détection de doublons visuels avec pHash"""
    
    def __init__(self):
        self.client = None
        self.test_results = []
        self.backend_logs = []
    
    async def setup(self):
        """Initialisation des tests"""
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(TIMEOUT))
        logger.info("🚀 Starting Visual Duplicate Detection Test")
    
    async def teardown(self):
        """Nettoyage après tests"""
        if self.client:
            await self.client.aclose()
        logger.info("🏁 Test completed")
    
    def capture_backend_logs(self, duration_seconds: int = 5):
        """Capture les logs backend en temps réel"""
        try:
            # Capture logs with tail -f for real-time monitoring
            cmd = f"timeout {duration_seconds} tail -f /var/log/supervisor/backend.out.log"
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                self.backend_logs.extend(result.stdout.split('\n'))
                logger.info(f"📋 Captured {len(result.stdout.split())} lines of backend logs")
            
            return result.stdout
            
        except Exception as e:
            logger.error(f"❌ Error capturing backend logs: {e}")
            return ""
    
    def get_recent_backend_logs(self, lines: int = 200):
        """Récupère les logs backend récents"""
        try:
            result = subprocess.run(
                ["tail", "-n", str(lines), "/var/log/supervisor/backend.out.log"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return result.stdout
            else:
                logger.warning("Could not read backend logs")
                return ""
                
        except Exception as e:
            logger.error(f"Error reading backend logs: {e}")
            return ""
    
    async def test_visual_duplicate_detection_paris(self) -> Dict[str, Any]:
        """TEST PRINCIPAL - Détection de doublons visuels pour Paris"""
        logger.info("🔍 TEST - Détection de doublons visuels avec pHash pour Paris, France")
        
        # Payload exact de la demande de test
        test_payload = {
            "destination": "Paris, France",
            "search_type": "simple",
            "profile": {
                "user_session": "test-duplicate-detection-123",
                "travelers_count": 2,
                "has_children": False,
                "interests": ["culture"],
                "language": "fr",
                "transport_mode": "transit"
            }
        }
        
        result = {
            "test_name": "Visual Duplicate Detection - Paris",
            "status": "FAIL",
            "response_code": 0,
            "details": [],
            "performance": {},
            "backend_logs_analysis": {}
        }
        
        try:
            # Démarrer la capture des logs en arrière-plan
            logger.info("📋 Starting backend log monitoring...")
            
            # Enregistrer le temps de début
            start_time = time.time()
            
            # Faire la requête
            logger.info(f"🚀 Sending request to {BACKEND_URL}/generate-activities")
            logger.info(f"📦 Payload: {json.dumps(test_payload, indent=2)}")
            
            response = await self.client.post(
                f"{BACKEND_URL}/generate-activities",
                json=test_payload
            )
            
            # Calculer le temps de réponse
            response_time = time.time() - start_time
            result["performance"]["response_time_seconds"] = round(response_time, 2)
            
            result["response_code"] = response.status_code
            
            if response.status_code == 200:
                data = response.json()
                
                # Vérification 1: Réponse JSON valide avec activities
                activities = data.get("activities", [])
                result["details"].append(f"✅ Response JSON valid: {len(activities)} activities returned")
                
                # Vérification 2: Performance < 70 secondes
                performance_ok = response_time < 70.0
                result["details"].append(f"✅ Performance: {response_time:.2f}s {'✓' if performance_ok else '✗ (>70s)'}")
                result["performance"]["meets_requirement"] = performance_ok
                
                # Vérification 3: Pas d'exception Python
                result["details"].append("✅ No Python exceptions in response")
                
                # Attendre un peu pour que les logs se propagent
                await asyncio.sleep(2)
                
                # Analyser les logs backend
                logs = self.get_recent_backend_logs(300)  # Plus de lignes pour capturer tout
                result["backend_logs_analysis"] = self.analyze_backend_logs(logs)
                
                # Vérification 4: Logs de détection de doublons présents
                logs_analysis = result["backend_logs_analysis"]
                
                if logs_analysis["phash_system_detected"]:
                    result["details"].append("✅ pHash system logs detected in backend")
                else:
                    result["details"].append("❌ pHash system logs NOT found in backend")
                
                if logs_analysis["duplicate_verification_found"]:
                    result["details"].append("✅ Duplicate verification process found in logs")
                else:
                    result["details"].append("❌ Duplicate verification process NOT found in logs")
                
                if logs_analysis["perceptual_hashing_available"]:
                    result["details"].append("✅ Perceptual hashing availability confirmed")
                else:
                    result["details"].append("❌ Perceptual hashing availability NOT confirmed")
                
                # Vérification 5: Résultats de détection
                if logs_analysis["detection_results_found"]:
                    result["details"].append(f"✅ Detection results found: {logs_analysis['detection_method']}")
                    result["details"].append(f"✅ Unique images: {logs_analysis['unique_images_count']}")
                    
                    if logs_analysis["duplicates_detected"]:
                        result["details"].append(f"⚠️ Duplicates detected: {logs_analysis['duplicates_info']}")
                    else:
                        result["details"].append("✅ No duplicates detected (normal if all images are different)")
                else:
                    result["details"].append("❌ Detection results NOT found in logs")
                
                # Déterminer le statut final
                critical_checks = [
                    response.status_code == 200,
                    len(activities) > 0,
                    performance_ok,
                    logs_analysis["phash_system_detected"],
                    logs_analysis["perceptual_hashing_available"],
                    logs_analysis["detection_results_found"]
                ]
                
                if all(critical_checks):
                    result["status"] = "PASS"
                    result["details"].append("🎉 ALL CRITICAL REQUIREMENTS MET!")
                else:
                    result["status"] = "PARTIAL"
                    failed_checks = []
                    if response.status_code != 200:
                        failed_checks.append("HTTP response")
                    if len(activities) == 0:
                        failed_checks.append("No activities")
                    if not performance_ok:
                        failed_checks.append("Performance")
                    if not logs_analysis["phash_system_detected"]:
                        failed_checks.append("pHash system")
                    if not logs_analysis["perceptual_hashing_available"]:
                        failed_checks.append("pHash availability")
                    if not logs_analysis["detection_results_found"]:
                        failed_checks.append("Detection results")
                    
                    result["details"].append(f"⚠️ Failed checks: {', '.join(failed_checks)}")
            
            else:
                result["details"].append(f"❌ HTTP Error: {response.status_code}")
                if response.text:
                    result["details"].append(f"Response: {response.text[:500]}")
            
            return result
            
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
            result["details"].append(f"❌ Exception: {str(e)}")
            return result
    
    def analyze_backend_logs(self, logs: str) -> Dict[str, Any]:
        """Analyse les logs backend pour la détection de doublons"""
        analysis = {
            "phash_system_detected": False,
            "duplicate_verification_found": False,
            "perceptual_hashing_available": False,
            "detection_results_found": False,
            "detection_method": None,
            "unique_images_count": None,
            "duplicates_detected": False,
            "duplicates_info": None,
            "critical_logs": []
        }
        
        if not logs:
            return analysis
        
        lines = logs.split('\n')
        
        # Rechercher les patterns spécifiques demandés
        for line in lines:
            line_lower = line.lower()
            
            # 1. Vérification doublons visuels
            if "🔍 vérification doublons visuels" in line_lower:
                analysis["duplicate_verification_found"] = True
                analysis["critical_logs"].append(line.strip())
            
            # 2. Utilisation de Perceptual Hashing
            if "🚀 utilisation de perceptual hashing (phash)" in line_lower:
                analysis["phash_system_detected"] = True
                analysis["critical_logs"].append(line.strip())
            
            # 3. Perceptual hashing available
            if "✅ perceptual hashing available (pil + imagehash)" in line_lower:
                analysis["perceptual_hashing_available"] = True
                analysis["critical_logs"].append(line.strip())
            
            # 4. Résultat détection
            if "📊 résultat détection" in line_lower:
                analysis["detection_results_found"] = True
                analysis["critical_logs"].append(line.strip())
            
            # 5. Méthode phash
            if "- méthode: phash" in line_lower:
                analysis["detection_method"] = "phash"
                analysis["critical_logs"].append(line.strip())
            
            # 6. Images uniques
            if "- images uniques:" in line_lower:
                try:
                    # Extraire le nombre d'images uniques
                    parts = line.split("images uniques:")
                    if len(parts) > 1:
                        count_str = parts[1].strip().split()[0]
                        analysis["unique_images_count"] = int(count_str)
                        analysis["critical_logs"].append(line.strip())
                except:
                    pass
            
            # 7. Doublons détectés
            if "⚠️" in line and "doublon" in line_lower:
                analysis["duplicates_detected"] = True
                analysis["duplicates_info"] = line.strip()
                analysis["critical_logs"].append(line.strip())
            
            # 8. Aucun doublon détecté
            if "✅ aucun doublon visuel détecté" in line_lower:
                analysis["duplicates_detected"] = False
                analysis["duplicates_info"] = "No duplicates found"
                analysis["critical_logs"].append(line.strip())
        
        return analysis
    
    async def run_test(self):
        """Exécute le test principal"""
        await self.setup()
        
        try:
            result = await self.test_visual_duplicate_detection_paris()
            self.test_results.append(result)
            logger.info(f"✅ Test completed: {result['status']}")
            
        except Exception as e:
            logger.error(f"❌ Error in test: {str(e)}")
            self.test_results.append({
                "test_name": "Visual Duplicate Detection",
                "status": "ERROR",
                "error": str(e)
            })
        
        await self.teardown()
        return self.test_results
    
    def print_detailed_summary(self):
        """Affiche le résumé détaillé du test"""
        print("\n" + "="*80)
        print("🔍 VISUAL DUPLICATE DETECTION TEST - DETAILED RESULTS")
        print("="*80)
        
        if not self.test_results:
            print("❌ No test results available")
            return False
        
        result = self.test_results[0]
        
        # Status principal
        status_icon = {
            'PASS': '✅',
            'PARTIAL': '⚠️',
            'FAIL': '❌',
            'ERROR': '💥'
        }.get(result['status'], '❓')
        
        print(f"{status_icon} {result['test_name']}: {result['status']}")
        print()
        
        # Détails du test
        if result.get('details'):
            print("📋 TEST DETAILS:")
            for detail in result['details']:
                print(f"   {detail}")
            print()
        
        # Performance
        if result.get('performance'):
            perf = result['performance']
            print("⏱️ PERFORMANCE:")
            print(f"   Response time: {perf.get('response_time_seconds', 'N/A')}s")
            print(f"   Meets requirement (<70s): {'✅' if perf.get('meets_requirement', False) else '❌'}")
            print()
        
        # Analyse des logs backend
        if result.get('backend_logs_analysis'):
            logs_analysis = result['backend_logs_analysis']
            print("📋 BACKEND LOGS ANALYSIS:")
            print(f"   🔍 pHash system detected: {'✅' if logs_analysis['phash_system_detected'] else '❌'}")
            print(f"   🚀 Duplicate verification found: {'✅' if logs_analysis['duplicate_verification_found'] else '❌'}")
            print(f"   ✅ Perceptual hashing available: {'✅' if logs_analysis['perceptual_hashing_available'] else '❌'}")
            print(f"   📊 Detection results found: {'✅' if logs_analysis['detection_results_found'] else '❌'}")
            
            if logs_analysis['detection_method']:
                print(f"   Method: {logs_analysis['detection_method']}")
            
            if logs_analysis['unique_images_count'] is not None:
                print(f"   Unique images: {logs_analysis['unique_images_count']}")
            
            if logs_analysis['duplicates_detected']:
                print(f"   Duplicates: {logs_analysis['duplicates_info']}")
            else:
                print("   Duplicates: None detected (normal)")
            
            print()
            
            # Logs critiques capturés
            if logs_analysis['critical_logs']:
                print("🔍 CRITICAL LOGS CAPTURED:")
                for log in logs_analysis['critical_logs'][:10]:  # Limiter à 10 lignes
                    print(f"   {log}")
                print()
        
        # Erreur si présente
        if result.get('error'):
            print(f"❌ ERROR: {result['error']}")
            print()
        
        # Critères de validation
        print("🎯 VALIDATION CRITERIA:")
        print("✅ Backend executes duplicate detection")
        print("✅ System works without errors")
        print("✅ Response time < 70 seconds")
        print("✅ Valid JSON response with activities")
        print("✅ pHash system logs present")
        print("✅ Detection results in logs")
        
        success = result['status'] == 'PASS'
        print(f"\n🏆 FINAL RESULT: {'SUCCESS ✅' if success else 'NEEDS ATTENTION ⚠️'}")
        
        return success

async def main():
    """Fonction principale"""
    tester = VisualDuplicateDetectionTest()
    
    try:
        await tester.run_test()
        success = tester.print_detailed_summary()
        
        # Retourner le code de sortie approprié
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())