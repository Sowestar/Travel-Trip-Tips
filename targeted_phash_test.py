#!/usr/bin/env python3
"""
🎯 TARGETED pHash TEST - Capture exact logs
Test ciblé pour capturer les logs spécifiques du système pHash
"""

import asyncio
import httpx
import json
import logging
import subprocess
import time
import re

# Configuration des logs
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BACKEND_URL = "https://intelligent-images.preview.emergentagent.com/api"

async def test_with_log_capture():
    """Test avec capture ciblée des logs pHash"""
    
    # Payload exact de la demande
    test_payload = {
        "destination": "Paris, France",
        "search_type": "simple",
        "profile": {
            "user_session": "test-duplicate-detection-789",
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "transit"
        }
    }
    
    print("🚀 Starting targeted pHash test...")
    print(f"📦 Payload: {json.dumps(test_payload, indent=2)}")
    
    # Démarrer la capture des logs en arrière-plan
    log_process = subprocess.Popen(
        ["tail", "-f", "/var/log/supervisor/backend.out.log"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        universal_newlines=True
    )
    
    try:
        # Faire la requête
        start_time = time.time()
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(80.0)) as client:
            response = await client.post(
                f"{BACKEND_URL}/generate-activities",
                json=test_payload
            )
        
        response_time = time.time() - start_time
        
        print(f"✅ Response received: {response.status_code} in {response_time:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get("activities", [])
            print(f"✅ Activities returned: {len(activities)}")
        
        # Attendre que les logs se propagent
        await asyncio.sleep(3)
        
        # Arrêter la capture des logs
        log_process.terminate()
        
        # Lire les logs capturés
        try:
            stdout, stderr = log_process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            log_process.kill()
            stdout, stderr = log_process.communicate()
        
        # Analyser les logs capturés
        print("\n" + "="*80)
        print("📋 LOGS ANALYSIS")
        print("="*80)
        
        if stdout:
            lines = stdout.split('\n')
            
            # Rechercher les patterns spécifiques
            phash_logs = []
            duplicate_logs = []
            stats_logs = []
            
            for line in lines:
                line_clean = line.strip()
                if not line_clean:
                    continue
                
                # Logs pHash
                if any(keyword in line.lower() for keyword in [
                    'perceptual hashing', 'phash', 'utilisation de perceptual',
                    'vérification doublons visuels', 'détection doublons batch'
                ]):
                    phash_logs.append(line_clean)
                
                # Logs de doublons détectés
                if any(keyword in line.lower() for keyword in [
                    'groupe de doublons', 'doublon détecté', 'conservée', 'à remplacer'
                ]):
                    duplicate_logs.append(line_clean)
                
                # Logs de statistiques
                if any(keyword in line.lower() for keyword in [
                    'résultat détection', 'méthode:', 'images uniques:', 'statistiques'
                ]):
                    stats_logs.append(line_clean)
            
            print(f"🔍 pHash System Logs ({len(phash_logs)} found):")
            for log in phash_logs[-10:]:  # Derniers 10
                print(f"   {log}")
            
            print(f"\n⚠️ Duplicate Detection Logs ({len(duplicate_logs)} found):")
            for log in duplicate_logs[-10:]:  # Derniers 10
                print(f"   {log}")
            
            print(f"\n📊 Statistics Logs ({len(stats_logs)} found):")
            for log in stats_logs[-10:]:  # Derniers 10
                print(f"   {log}")
            
            # Rechercher les logs spécifiques demandés dans la review
            required_patterns = [
                r"🔍.*vérification.*doublons.*visuels.*activités",
                r"🚀.*utilisation.*perceptual.*hashing.*phash",
                r"✅.*perceptual.*hashing.*available.*pil.*imagehash",
                r"📊.*résultat.*détection",
                r"méthode.*phash",
                r"images.*uniques"
            ]
            
            print(f"\n🎯 REQUIRED PATTERNS CHECK:")
            for i, pattern in enumerate(required_patterns, 1):
                found = False
                for line in lines:
                    if re.search(pattern, line, re.IGNORECASE):
                        print(f"   ✅ Pattern {i}: FOUND - {line.strip()}")
                        found = True
                        break
                if not found:
                    print(f"   ❌ Pattern {i}: NOT FOUND - {pattern}")
        
        else:
            print("❌ No logs captured")
        
        # Vérifier les logs récents dans le fichier
        print(f"\n📋 RECENT BACKEND LOGS:")
        recent_logs = subprocess.run(
            ["tail", "-n", "50", "/var/log/supervisor/backend.out.log"],
            capture_output=True,
            text=True
        )
        
        if recent_logs.returncode == 0:
            recent_lines = recent_logs.stdout.split('\n')
            for line in recent_lines[-20:]:  # Dernières 20 lignes
                if any(keyword in line.lower() for keyword in [
                    'phash', 'perceptual', 'doublons', 'duplicate', 'vérification'
                ]):
                    print(f"   {line.strip()}")
        
        print("\n🏆 TEST COMPLETED")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        log_process.terminate()

if __name__ == "__main__":
    asyncio.run(test_with_log_capture())