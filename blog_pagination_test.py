#!/usr/bin/env python3
"""
Blog Pagination Test - TTT Community Blog
Tests the pagination fix for published articles API endpoint
"""

import requests
import json
import sys
from datetime import datetime

class BlogPaginationTester:
    def __init__(self, base_url="https://seo-travel-content.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        if params:
            print(f"   Params: {params}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_french_articles_pagination(self):
        """Test French articles pagination - should return 50 articles"""
        print(f"\n🇫🇷 Testing French Articles Pagination")
        print("=" * 50)
        
        success, response = self.run_test(
            "French Articles (FR) - 50 articles expected",
            "GET",
            "blog/published",
            200,
            params={"language": "fr"}
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify count is 50
            if count == 50:
                print(f"   ✅ Correct count: 50 articles")
            else:
                print(f"   ❌ Wrong count: {count} instead of 50")
                return False
            
            # Verify language is 'fr'
            if language == 'fr':
                print(f"   ✅ Correct language: fr")
            else:
                print(f"   ❌ Wrong language: {language}")
                return False
            
            # Verify all articles have language 'fr'
            wrong_language_count = 0
            for post in posts:
                if post.get('language') != 'fr':
                    wrong_language_count += 1
            
            if wrong_language_count == 0:
                print(f"   ✅ All articles have language 'fr'")
            else:
                print(f"   ❌ {wrong_language_count} articles have wrong language")
                return False
            
            # Verify posts array length matches count
            if len(posts) == count:
                print(f"   ✅ Posts array length matches count")
            else:
                print(f"   ❌ Posts array length ({len(posts)}) doesn't match count ({count})")
                return False
            
            return True
        
        return False

    def test_english_articles_pagination(self):
        """Test English articles pagination - should return 50 articles"""
        print(f"\n🇬🇧 Testing English Articles Pagination")
        print("=" * 50)
        
        success, response = self.run_test(
            "English Articles (EN) - 50 articles expected",
            "GET",
            "blog/published",
            200,
            params={"language": "en"}
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify count is 50
            if count == 50:
                print(f"   ✅ Correct count: 50 articles")
            else:
                print(f"   ❌ Wrong count: {count} instead of 50")
                return False
            
            # Verify language is 'en'
            if language == 'en':
                print(f"   ✅ Correct language: en")
            else:
                print(f"   ❌ Wrong language: {language}")
                return False
            
            # Verify all articles have language 'en'
            wrong_language_count = 0
            for post in posts:
                if post.get('language') != 'en':
                    wrong_language_count += 1
            
            if wrong_language_count == 0:
                print(f"   ✅ All articles have language 'en'")
            else:
                print(f"   ❌ {wrong_language_count} articles have wrong language")
                return False
            
            return True
        
        return False

    def test_spanish_articles_pagination(self):
        """Test Spanish articles pagination - should return 50 articles"""
        print(f"\n🇪🇸 Testing Spanish Articles Pagination")
        print("=" * 50)
        
        success, response = self.run_test(
            "Spanish Articles (ES) - 50 articles expected",
            "GET",
            "blog/published",
            200,
            params={"language": "es"}
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify count is 50
            if count == 50:
                print(f"   ✅ Correct count: 50 articles")
            else:
                print(f"   ❌ Wrong count: {count} instead of 50")
                return False
            
            # Verify language is 'es'
            if language == 'es':
                print(f"   ✅ Correct language: es")
            else:
                print(f"   ❌ Wrong language: {language}")
                return False
            
            # Verify all articles have language 'es'
            wrong_language_count = 0
            for post in posts:
                if post.get('language') != 'es':
                    wrong_language_count += 1
            
            if wrong_language_count == 0:
                print(f"   ✅ All articles have language 'es'")
            else:
                print(f"   ❌ {wrong_language_count} articles have wrong language")
                return False
            
            return True
        
        return False

    def test_german_articles_pagination(self):
        """Test German articles pagination - should return 50 articles"""
        print(f"\n🇩🇪 Testing German Articles Pagination")
        print("=" * 50)
        
        success, response = self.run_test(
            "German Articles (DE) - 50 articles expected",
            "GET",
            "blog/published",
            200,
            params={"language": "de"}
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify count is 50
            if count == 50:
                print(f"   ✅ Correct count: 50 articles")
            else:
                print(f"   ❌ Wrong count: {count} instead of 50")
                return False
            
            # Verify language is 'de'
            if language == 'de':
                print(f"   ✅ Correct language: de")
            else:
                print(f"   ❌ Wrong language: {language}")
                return False
            
            # Verify all articles have language 'de'
            wrong_language_count = 0
            for post in posts:
                if post.get('language') != 'de':
                    wrong_language_count += 1
            
            if wrong_language_count == 0:
                print(f"   ✅ All articles have language 'de'")
            else:
                print(f"   ❌ {wrong_language_count} articles have wrong language")
                return False
            
            return True
        
        return False

    def test_custom_limit_pagination(self):
        """Test custom limit parameter - should respect limit=30"""
        print(f"\n🔢 Testing Custom Limit Pagination")
        print("=" * 50)
        
        success, response = self.run_test(
            "French Articles with limit=30",
            "GET",
            "blog/published",
            200,
            params={"language": "fr", "limit": 30}
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify count is 30 (or less if not enough articles)
            if count <= 30:
                print(f"   ✅ Count respects limit: {count} <= 30")
            else:
                print(f"   ❌ Count exceeds limit: {count} > 30")
                return False
            
            # Verify posts array length matches count
            if len(posts) == count:
                print(f"   ✅ Posts array length matches count")
            else:
                print(f"   ❌ Posts array length ({len(posts)}) doesn't match count ({count})")
                return False
            
            return True
        
        return False

    def test_default_language_behavior(self):
        """Test default language behavior - should use 'fr' by default"""
        print(f"\n🌐 Testing Default Language Behavior")
        print("=" * 50)
        
        success, response = self.run_test(
            "Published articles without language parameter",
            "GET",
            "blog/published",
            200
        )
        
        if success:
            count = response.get('count', 0)
            language = response.get('language', '')
            posts = response.get('posts', [])
            
            print(f"   Count: {count}")
            print(f"   Language: {language}")
            print(f"   Posts array length: {len(posts)}")
            
            # Verify language defaults to 'fr'
            if language == 'fr':
                print(f"   ✅ Default language is 'fr'")
            else:
                print(f"   ❌ Default language is '{language}' instead of 'fr'")
                return False
            
            # Verify articles are returned
            if count > 0:
                print(f"   ✅ Articles returned: {count}")
            else:
                print(f"   ❌ No articles returned")
                return False
            
            return True
        
        return False

    def test_response_structure(self):
        """Test response structure - should have success, count, language, posts fields"""
        print(f"\n📋 Testing Response Structure")
        print("=" * 50)
        
        success, response = self.run_test(
            "Response structure validation",
            "GET",
            "blog/published",
            200,
            params={"language": "fr"}
        )
        
        if success:
            required_fields = ['success', 'count', 'language', 'posts']
            missing_fields = [field for field in required_fields if field not in response]
            
            if not missing_fields:
                print(f"   ✅ All required fields present: {required_fields}")
            else:
                print(f"   ❌ Missing fields: {missing_fields}")
                return False
            
            # Verify success is True
            if response.get('success') is True:
                print(f"   ✅ Success field is True")
            else:
                print(f"   ❌ Success field is not True")
                return False
            
            # Verify posts is a list
            posts = response.get('posts', [])
            if isinstance(posts, list):
                print(f"   ✅ Posts field is a list")
            else:
                print(f"   ❌ Posts field is not a list")
                return False
            
            # Verify count is a number
            count = response.get('count', 0)
            if isinstance(count, int):
                print(f"   ✅ Count field is an integer")
            else:
                print(f"   ❌ Count field is not an integer")
                return False
            
            return True
        
        return False

    def run_all_pagination_tests(self):
        """Run all blog pagination tests"""
        print("🚀 STARTING BLOG PAGINATION TESTING")
        print("=" * 80)
        print("Testing the pagination fix for TTT Community Blog")
        print("Expected: 50 articles per language (FR, EN, ES, DE)")
        print("Database: 200 total articles (50 per language)")
        print("=" * 80)
        
        tests = [
            ("Response Structure Validation", self.test_response_structure),
            ("French Articles Pagination (FR)", self.test_french_articles_pagination),
            ("English Articles Pagination (EN)", self.test_english_articles_pagination),
            ("Spanish Articles Pagination (ES)", self.test_spanish_articles_pagination),
            ("German Articles Pagination (DE)", self.test_german_articles_pagination),
            ("Custom Limit Pagination", self.test_custom_limit_pagination),
            ("Default Language Behavior", self.test_default_language_behavior)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed_tests += 1
                    print(f"✅ {test_name} - PASSED")
                    self.test_results.append({"test": test_name, "status": "PASSED"})
                else:
                    print(f"❌ {test_name} - FAILED")
                    self.test_results.append({"test": test_name, "status": "FAILED"})
            except Exception as e:
                print(f"❌ {test_name} - ERROR: {str(e)}")
                self.test_results.append({"test": test_name, "status": "ERROR", "error": str(e)})
        
        print(f"\n📊 BLOG PAGINATION TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL BLOG PAGINATION TESTS PASSED!")
            print("✅ Pagination limit fix working correctly")
            print("✅ All 4 languages return 50 articles each")
            print("✅ Language filtering working properly")
            print("✅ Custom limit parameter respected")
            print("✅ Response structure is correct")
            return True
        else:
            print("❌ SOME BLOG PAGINATION TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            
            # Show failed tests
            failed_tests = [result for result in self.test_results if result["status"] != "PASSED"]
            if failed_tests:
                print("\n❌ Failed Tests:")
                for failed_test in failed_tests:
                    print(f"   - {failed_test['test']}: {failed_test['status']}")
                    if 'error' in failed_test:
                        print(f"     Error: {failed_test['error']}")
            
            return False

if __name__ == "__main__":
    tester = BlogPaginationTester()
    success = tester.run_all_pagination_tests()
    sys.exit(0 if success else 1)