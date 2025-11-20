#!/usr/bin/env python3
"""
Google AdSense Health Check Script
Vérifie la conformité AdSense de l'application TTT
"""

import os
import re
import json
from pathlib import Path

class AdSenseHealthCheck:
    def __init__(self, frontend_path="/app/frontend"):
        self.frontend_path = frontend_path
        self.src_path = f"{frontend_path}/src"
        self.public_path = f"{frontend_path}/public"
        
        # Configuration AdSense
        self.correct_ad_client = "ca-pub-9482993566608598"
        self.min_content_words = 250
        
        # Pages interdites (pas de pub)
        self.forbidden_pages = [
            "LoadingScreen",
            "Modal",
            "Login",
            "Terms",
            "Privacy",
            "Mentions",
            "Settings",
            "Feedback",
            "Premium"
        ]
        
        # Pages autorisées (avec pub)
        self.allowed_pages = [
            "HomePage",
            "App.js",  # Page d'accueil
            "ActivityDetailPage",
            "BlogPage",
            "BlogDetailPage",
            "EditorialSection"
        ]
        
        self.results = {
            "errors": [],
            "warnings": [],
            "success": [],
            "adsense_blocks": [],
            "forbidden_ads": [],
            "allowed_ads": []
        }
    
    def check_global_script(self):
        """Vérifier le tag global AdSense dans index.html"""
        print("\n🔍 Vérification du tag global AdSense...")
        
        index_html_path = f"{self.public_path}/index.html"
        
        if not os.path.exists(index_html_path):
            self.results["errors"].append("❌ index.html non trouvé")
            return False
        
        with open(index_html_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Vérifier présence du script
        script_pattern = r'<script[^>]*src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-\d+"[^>]*>'
        matches = re.findall(script_pattern, content)
        
        if not matches:
            self.results["errors"].append("❌ Tag global AdSense manquant dans <head>")
            return False
        
        if len(matches) > 1:
            self.results["warnings"].append(f"⚠️ Tag global AdSense dupliqué ({len(matches)} fois)")
        
        # Vérifier emplacement dans <head>
        head_section = re.search(r'<head>(.*?)</head>', content, re.DOTALL)
        if head_section:
            if self.correct_ad_client in head_section.group(1):
                self.results["success"].append(f"✅ Tag global AdSense correctement placé dans <head>")
            else:
                self.results["warnings"].append("⚠️ Tag AdSense trouvé mais peut-être pas dans <head>")
        
        # Vérifier la clé client
        if self.correct_ad_client in content:
            self.results["success"].append(f"✅ Clé client correcte: {self.correct_ad_client}")
        else:
            self.results["errors"].append(f"❌ Clé client incorrecte ou absente")
        
        # Vérifier absence de script dans body
        body_section = re.search(r'<body>(.*?)</body>', content, re.DOTALL)
        if body_section and 'adsbygoogle.js' in body_section.group(1):
            self.results["warnings"].append("⚠️ Script AdSense trouvé dans <body>, devrait être dans <head>")
        
        return True
    
    def find_adsense_blocks(self):
        """Trouver tous les blocs AdSense dans le code"""
        print("\n🔍 Recherche des blocs AdSense...")
        
        for root, dirs, files in os.walk(self.src_path):
            for file in files:
                if file.endswith(('.jsx', '.js')):
                    file_path = os.path.join(root, file)
                    relative_path = file_path.replace(self.src_path + '/', '')
                    
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Chercher AdSenseBlock
                    if '<AdSenseBlock' in content or 'adsbygoogle' in content.lower():
                        # Compter les blocs
                        block_count = content.count('<AdSenseBlock')
                        if block_count == 0:
                            block_count = content.count('class="adsbygoogle"')
                        
                        block_info = {
                            "file": relative_path,
                            "count": block_count,
                            "is_forbidden": any(forbidden in file for forbidden in self.forbidden_pages),
                            "is_allowed": any(allowed in file for allowed in self.allowed_pages)
                        }
                        
                        self.results["adsense_blocks"].append(block_info)
                        
                        # Catégoriser
                        if block_info["is_forbidden"]:
                            self.results["forbidden_ads"].append(block_info)
                            self.results["warnings"].append(
                                f"⚠️ Pub sur page interdite: {relative_path} ({block_count} blocs)"
                            )
                        elif block_info["is_allowed"]:
                            self.results["allowed_ads"].append(block_info)
                            self.results["success"].append(
                                f"✅ Pub sur page autorisée: {relative_path} ({block_count} blocs)"
                            )
        
        return len(self.results["adsense_blocks"])
    
    def check_react_spa_push(self):
        """Vérifier la gestion SPA React avec push()"""
        print("\n🔍 Vérification du push() React pour SPA...")
        
        # Chercher dans App.js ou Layout
        app_files = ["App.js", "Layout.jsx", "index.js"]
        found_push_handler = False
        
        for app_file in app_files:
            file_path = f"{self.src_path}/{app_file}"
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Chercher AdSenseRouteHandler component
                if 'AdSenseRouteHandler' in content:
                    found_push_handler = True
                    self.results["success"].append(f"✅ Gestion SPA React trouvée dans {app_file} (AdSenseRouteHandler)")
                    break
                
                # Chercher useEffect avec adsbygoogle.push
                if 'adsbygoogle' in content and 'push' in content:
                    # Vérifier si c'est lié à la navigation
                    if 'useLocation' in content or 'useNavigate' in content or 'pathname' in content:
                        found_push_handler = True
                        self.results["success"].append(f"✅ Gestion SPA React trouvée dans {app_file}")
                        break
        
        # Chercher également AdSenseRouteHandler.jsx
        route_handler_path = f"{self.src_path}/components/ui/AdSenseRouteHandler.jsx"
        if os.path.exists(route_handler_path):
            found_push_handler = True
            self.results["success"].append("✅ Composant AdSenseRouteHandler.jsx trouvé (gestion SPA)")
        
        if not found_push_handler:
            self.results["warnings"].append(
                "⚠️ Pas de gestion SPA React détectée (push() à chaque changement de page)"
            )
        
        return found_push_handler
    
    def check_block_structure(self):
        """Vérifier la structure des blocs AdSense"""
        print("\n🔍 Vérification de la structure des blocs...")
        
        adsense_block_path = f"{self.src_path}/components/ui/AdSenseBlock.jsx"
        
        if not os.path.exists(adsense_block_path):
            self.results["errors"].append("❌ AdSenseBlock.jsx non trouvé")
            return False
        
        with open(adsense_block_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_attributes = [
            'data-ad-client',
            'data-ad-slot',
            'data-ad-format',
            'data-full-width-responsive'
        ]
        
        for attr in required_attributes:
            if attr in content:
                self.results["success"].append(f"✅ Attribut {attr} présent dans AdSenseBlock")
            else:
                self.results["warnings"].append(f"⚠️ Attribut {attr} peut-être manquant")
        
        # Vérifier push()
        if '.push({})' in content:
            self.results["success"].append("✅ push() présent dans AdSenseBlock")
        else:
            self.results["errors"].append("❌ push() manquant dans AdSenseBlock")
        
        return True
    
    def generate_report(self):
        """Générer le rapport final"""
        print("\n" + "="*60)
        print("📊 RAPPORT DE CONFORMITÉ ADSENSE")
        print("="*60)
        
        # Résumé
        total_errors = len(self.results["errors"])
        total_warnings = len(self.results["warnings"])
        total_success = len(self.results["success"])
        
        print(f"\n📈 Résumé:")
        print(f"   ✅ Réussites: {total_success}")
        print(f"   ⚠️  Avertissements: {total_warnings}")
        print(f"   ❌ Erreurs: {total_errors}")
        
        # Blocs AdSense
        print(f"\n📍 Blocs AdSense trouvés: {len(self.results['adsense_blocks'])}")
        print(f"   ✅ Pages autorisées: {len(self.results['allowed_ads'])}")
        print(f"   ⚠️  Pages interdites: {len(self.results['forbidden_ads'])}")
        
        # Succès
        if self.results["success"]:
            print("\n✅ Succès:")
            for success in self.results["success"]:
                print(f"   {success}")
        
        # Avertissements
        if self.results["warnings"]:
            print("\n⚠️  Avertissements:")
            for warning in self.results["warnings"]:
                print(f"   {warning}")
        
        # Erreurs
        if self.results["errors"]:
            print("\n❌ Erreurs:")
            for error in self.results["errors"]:
                print(f"   {error}")
        
        # Conformité globale
        print("\n" + "="*60)
        if total_errors == 0 and total_warnings == 0:
            print("🎉 APPLICATION 100% CONFORME ADSENSE")
        elif total_errors == 0:
            print(f"⚠️  APPLICATION CONFORME AVEC {total_warnings} AVERTISSEMENT(S)")
        else:
            print(f"❌ APPLICATION NON CONFORME - {total_errors} ERREUR(S) À CORRIGER")
        print("="*60)
        
        # Sauvegarder le rapport
        report_path = "/app/adsense_health_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Rapport sauvegardé: {report_path}")
        
        return total_errors == 0
    
    def run_full_check(self):
        """Exécuter toutes les vérifications"""
        print("\n🚀 Démarrage de la vérification AdSense...")
        
        self.check_global_script()
        self.find_adsense_blocks()
        self.check_react_spa_push()
        self.check_block_structure()
        
        is_compliant = self.generate_report()
        
        return is_compliant

if __name__ == "__main__":
    checker = AdSenseHealthCheck()
    is_compliant = checker.run_full_check()
    
    exit(0 if is_compliant else 1)
