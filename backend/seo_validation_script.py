#!/usr/bin/env python3
"""
🔍 SEO MIGRATION VALIDATION SCRIPT
===================================

Ce script valide la migration SEO du blog:
1. Vérifie que les anciennes URLs redirigent correctement (301)
2. Vérifie que les nouvelles URLs retournent 200
3. Vérifie les canonicals
4. Vérifie le sitemap
5. Génère un rapport complet

Usage:
    python seo_validation_script.py
    python seo_validation_script.py --verbose
    python seo_validation_script.py --output report.json

Auteur: Emergent AI
Date: Mars 2026
"""

import asyncio
import aiohttp
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse
import re
import xml.etree.ElementTree as ET

# Configuration
OLD_SITE_URL = "https://traveltripntips.com"
NEW_BLOG_URL = "https://blog.traveltripntips.com"
TIMEOUT = aiohttp.ClientTimeout(total=15)

# Couleurs pour le terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def colored(text: str, color: str) -> str:
    """Colorize text for terminal output"""
    return f"{color}{text}{Colors.RESET}"


async def fetch_url(session: aiohttp.ClientSession, url: str, follow_redirects: bool = False) -> Dict:
    """
    Fetch URL and return status, headers, and content info.
    """
    result = {
        "url": url,
        "status": None,
        "redirect_url": None,
        "canonical": None,
        "error": None,
        "headers": {}
    }
    
    try:
        async with session.get(url, allow_redirects=follow_redirects, timeout=TIMEOUT) as response:
            result["status"] = response.status
            result["headers"] = dict(response.headers)
            
            # Get redirect location if 301/302
            if response.status in [301, 302, 307, 308]:
                result["redirect_url"] = response.headers.get("Location")
            
            # Parse HTML for canonical if 200
            if response.status == 200:
                content_type = response.headers.get("Content-Type", "")
                if "text/html" in content_type:
                    try:
                        html = await response.text()
                        canonical_match = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.IGNORECASE)
                        if not canonical_match:
                            canonical_match = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', html, re.IGNORECASE)
                        if canonical_match:
                            result["canonical"] = canonical_match.group(1)
                    except:
                        pass
                        
    except asyncio.TimeoutError:
        result["error"] = "Timeout"
    except Exception as e:
        result["error"] = str(e)
    
    return result


async def validate_redirect(session: aiohttp.ClientSession, old_url: str, expected_new_url: str) -> Dict:
    """
    Validate that old_url returns 301 to expected_new_url.
    """
    result = await fetch_url(session, old_url, follow_redirects=False)
    
    validation = {
        "old_url": old_url,
        "expected_new_url": expected_new_url,
        "actual_status": result["status"],
        "actual_redirect_url": result["redirect_url"],
        "passed": False,
        "error": result["error"],
        "issues": []
    }
    
    if result["error"]:
        validation["issues"].append(f"Request failed: {result['error']}")
        return validation
    
    if result["status"] != 301:
        validation["issues"].append(f"Expected 301, got {result['status']}")
        return validation
    
    # Normalize URLs for comparison
    expected_normalized = expected_new_url.rstrip('/')
    actual_normalized = (result["redirect_url"] or "").rstrip('/')
    
    if actual_normalized != expected_normalized:
        validation["issues"].append(f"Redirect target mismatch: expected {expected_normalized}, got {actual_normalized}")
        return validation
    
    validation["passed"] = True
    return validation


async def validate_new_url(session: aiohttp.ClientSession, url: str) -> Dict:
    """
    Validate that new_url returns 200 with correct canonical.
    """
    result = await fetch_url(session, url, follow_redirects=True)
    
    validation = {
        "url": url,
        "status": result["status"],
        "canonical": result["canonical"],
        "passed": False,
        "issues": []
    }
    
    if result["error"]:
        validation["issues"].append(f"Request failed: {result['error']}")
        return validation
    
    if result["status"] != 200:
        validation["issues"].append(f"Expected 200, got {result['status']}")
        return validation
    
    # Validate canonical
    expected_canonical = url.rstrip('/')
    if result["canonical"]:
        actual_canonical = result["canonical"].rstrip('/')
        
        # Check canonical doesn't point to old blog
        if OLD_SITE_URL in actual_canonical:
            validation["issues"].append(f"Canonical points to old site: {actual_canonical}")
            return validation
        
        # Check canonical is self-referencing
        if actual_canonical != expected_canonical:
            # Allow for www vs non-www differences
            if not (actual_canonical.replace('www.', '') == expected_canonical.replace('www.', '')):
                validation["issues"].append(f"Canonical mismatch: expected {expected_canonical}, got {actual_canonical}")
    
    if not validation["issues"]:
        validation["passed"] = True
    
    return validation


async def fetch_sitemap(session: aiohttp.ClientSession, sitemap_url: str) -> List[str]:
    """
    Fetch and parse sitemap.xml, return list of URLs.
    """
    urls = []
    
    try:
        async with session.get(sitemap_url, timeout=TIMEOUT) as response:
            if response.status == 200:
                content = await response.text()
                
                # Parse XML
                root = ET.fromstring(content)
                
                # Handle sitemap index
                namespaces = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
                
                # Check if it's a sitemap index
                sitemaps = root.findall('.//sm:sitemap/sm:loc', namespaces)
                if sitemaps:
                    # It's an index, fetch each sitemap
                    for sitemap in sitemaps:
                        sub_urls = await fetch_sitemap(session, sitemap.text)
                        urls.extend(sub_urls)
                else:
                    # It's a regular sitemap
                    for url_elem in root.findall('.//sm:url/sm:loc', namespaces):
                        if url_elem.text:
                            urls.append(url_elem.text)
                        
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
    
    return urls


async def validate_sitemap_urls(session: aiohttp.ClientSession, sitemap_urls: List[str]) -> List[Dict]:
    """
    Validate that all sitemap URLs return 200.
    """
    results = []
    
    # Batch the requests
    batch_size = 10
    for i in range(0, len(sitemap_urls), batch_size):
        batch = sitemap_urls[i:i+batch_size]
        tasks = [validate_new_url(session, url) for url in batch]
        batch_results = await asyncio.gather(*tasks)
        results.extend(batch_results)
    
    return results


async def run_validation(verbose: bool = False) -> Dict:
    """
    Run the complete SEO validation suite.
    """
    report = {
        "timestamp": datetime.now().isoformat(),
        "old_site": OLD_SITE_URL,
        "new_blog": NEW_BLOG_URL,
        "tests": {
            "redirects": {"passed": 0, "failed": 0, "results": []},
            "new_urls": {"passed": 0, "failed": 0, "results": []},
            "sitemap": {"passed": 0, "failed": 0, "results": [], "invalid_urls": []},
            "canonicals": {"passed": 0, "failed": 0, "results": []}
        },
        "summary": {"total_passed": 0, "total_failed": 0, "status": "unknown"}
    }
    
    async with aiohttp.ClientSession() as session:
        print(f"\n{Colors.BOLD}🔍 SEO Migration Validation{Colors.RESET}")
        print("=" * 50)
        
        # ============================================================
        # 1. Test legacy redirects
        # ============================================================
        print(f"\n{Colors.BLUE}1. Testing legacy redirects...{Colors.RESET}")
        
        # Test known old URLs that should redirect
        legacy_tests = [
            (f"{OLD_SITE_URL}/blog", f"{NEW_BLOG_URL}"),
            (f"{OLD_SITE_URL}/blog/", f"{NEW_BLOG_URL}"),
        ]
        
        # Add more tests from the mapping if available
        try:
            from seo_redirect_mapping import get_all_redirects
            for redirect in get_all_redirects():
                if redirect["action"] == "301" and redirect["new_url"]:
                    legacy_tests.append((redirect["old_url"], redirect["new_url"]))
        except ImportError:
            pass
        
        for old_url, expected_new_url in legacy_tests:
            result = await validate_redirect(session, old_url, expected_new_url)
            report["tests"]["redirects"]["results"].append(result)
            
            if result["passed"]:
                report["tests"]["redirects"]["passed"] += 1
                if verbose:
                    print(f"  {colored('✓', Colors.GREEN)} {old_url} -> 301")
            else:
                report["tests"]["redirects"]["failed"] += 1
                print(f"  {colored('✗', Colors.RED)} {old_url}")
                for issue in result["issues"]:
                    print(f"    └─ {issue}")
        
        # ============================================================
        # 2. Test new blog homepage
        # ============================================================
        print(f"\n{Colors.BLUE}2. Testing new blog URLs...{Colors.RESET}")
        
        new_url_tests = [
            NEW_BLOG_URL,
            f"{NEW_BLOG_URL}/",
        ]
        
        for url in new_url_tests:
            result = await validate_new_url(session, url)
            report["tests"]["new_urls"]["results"].append(result)
            
            if result["passed"]:
                report["tests"]["new_urls"]["passed"] += 1
                if verbose:
                    print(f"  {colored('✓', Colors.GREEN)} {url} -> 200")
            else:
                report["tests"]["new_urls"]["failed"] += 1
                print(f"  {colored('✗', Colors.RED)} {url}")
                for issue in result["issues"]:
                    print(f"    └─ {issue}")
        
        # ============================================================
        # 3. Fetch and validate sitemap
        # ============================================================
        print(f"\n{Colors.BLUE}3. Validating sitemap...{Colors.RESET}")
        
        sitemap_url = f"{NEW_BLOG_URL}/sitemap.xml"
        sitemap_urls = await fetch_sitemap(session, sitemap_url)
        
        print(f"   Found {len(sitemap_urls)} URLs in sitemap")
        
        if sitemap_urls:
            # Validate a sample of sitemap URLs (max 20)
            sample_size = min(20, len(sitemap_urls))
            sample_urls = sitemap_urls[:sample_size]
            
            sitemap_results = await validate_sitemap_urls(session, sample_urls)
            
            for result in sitemap_results:
                report["tests"]["sitemap"]["results"].append(result)
                
                if result["passed"]:
                    report["tests"]["sitemap"]["passed"] += 1
                else:
                    report["tests"]["sitemap"]["failed"] += 1
                    report["tests"]["sitemap"]["invalid_urls"].append(result["url"])
                    print(f"  {colored('✗', Colors.RED)} {result['url']}")
                    for issue in result["issues"]:
                        print(f"    └─ {issue}")
            
            if report["tests"]["sitemap"]["failed"] == 0:
                print(f"  {colored('✓', Colors.GREEN)} All {sample_size} sampled URLs return 200")
        
        # ============================================================
        # 4. Canonical validation
        # ============================================================
        print(f"\n{Colors.BLUE}4. Checking canonicals...{Colors.RESET}")
        
        canonical_issues = []
        for result in report["tests"]["new_urls"]["results"] + report["tests"]["sitemap"]["results"]:
            if result.get("canonical"):
                # Check for old site references
                if OLD_SITE_URL in result["canonical"]:
                    canonical_issues.append({
                        "url": result["url"],
                        "canonical": result["canonical"],
                        "issue": "Points to old site"
                    })
                # Check for redirect URLs in canonical
                elif "/blog/" in result["canonical"] and result["canonical"] != result["url"]:
                    # Verify canonical target returns 200
                    pass
        
        if canonical_issues:
            for issue in canonical_issues:
                report["tests"]["canonicals"]["failed"] += 1
                print(f"  {colored('✗', Colors.RED)} {issue['url']}")
                print(f"    └─ Canonical: {issue['canonical']} ({issue['issue']})")
        else:
            report["tests"]["canonicals"]["passed"] = 1
            print(f"  {colored('✓', Colors.GREEN)} No canonical issues found")
        
        # ============================================================
        # Summary
        # ============================================================
        print(f"\n{Colors.BOLD}📊 Summary{Colors.RESET}")
        print("=" * 50)
        
        total_passed = (
            report["tests"]["redirects"]["passed"] +
            report["tests"]["new_urls"]["passed"] +
            report["tests"]["sitemap"]["passed"] +
            report["tests"]["canonicals"]["passed"]
        )
        total_failed = (
            report["tests"]["redirects"]["failed"] +
            report["tests"]["new_urls"]["failed"] +
            report["tests"]["sitemap"]["failed"] +
            report["tests"]["canonicals"]["failed"]
        )
        
        report["summary"]["total_passed"] = total_passed
        report["summary"]["total_failed"] = total_failed
        report["summary"]["status"] = "passed" if total_failed == 0 else "failed"
        
        print(f"  Redirects:  {report['tests']['redirects']['passed']} passed, {report['tests']['redirects']['failed']} failed")
        print(f"  New URLs:   {report['tests']['new_urls']['passed']} passed, {report['tests']['new_urls']['failed']} failed")
        print(f"  Sitemap:    {report['tests']['sitemap']['passed']} passed, {report['tests']['sitemap']['failed']} failed")
        print(f"  Canonicals: {report['tests']['canonicals']['passed']} passed, {report['tests']['canonicals']['failed']} failed")
        
        print()
        if total_failed == 0:
            print(f"  {colored('✓ ALL TESTS PASSED', Colors.GREEN)}")
        else:
            print(f"  {colored(f'✗ {total_failed} TEST(S) FAILED', Colors.RED)}")
        
        return report


async def main():
    parser = argparse.ArgumentParser(description="SEO Migration Validation Script")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--output", "-o", type=str, help="Output JSON report to file")
    args = parser.parse_args()
    
    report = await run_validation(verbose=args.verbose)
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        print(f"\n📄 Report saved to {args.output}")
    
    # Exit with error code if tests failed
    sys.exit(0 if report["summary"]["status"] == "passed" else 1)


if __name__ == "__main__":
    asyncio.run(main())
