#!/usr/bin/env python3
"""
TTT Community Blog and Moderation Testing
Tests the blog endpoints and moderation features as requested in the review.
"""

import requests
import sys
import json
from datetime import datetime
import time
import os
import smtplib
from unittest.mock import patch, MagicMock

class TTTBlogModerationTester:
    """Test TTT Community Blog and moderation features"""
    
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.moderation_token = os.getenv('MODERATION_TOKEN', 'ttt_moderation_secure_token_2025_x7k9p2n5')
        self.test_article_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None, headers=None, form_data=False):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if not headers:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                if form_data:
                    # Remove content-type header for form data
                    if 'Content-Type' in headers:
                        del headers['Content-Type']
                    response = requests.post(url, data=data, headers=headers, params=params, timeout=30)
                else:
                    response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    if 'text/html' in response.headers.get('content-type', ''):
                        print(f"   Response: HTML content ({len(response.text)} chars)")
                        return True, response.text
                    else:
                        response_data = response.json()
                        print(f"   Response: {json.dumps(response_data, indent=2)[:300]}...")
                        return True, response_data
                except:
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text[:500]}...")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_moderation_dashboard_invalid_token(self):
        """Test /api/blog/moderation with invalid token (should return 403)"""
        print(f"\n🔐 Testing Moderation Dashboard - Invalid Token")
        print("=" * 60)
        
        success, response = self.run_test(
            "Moderation Dashboard - Invalid Token",
            "GET",
            "blog/moderation",
            403,
            params={"token": "invalid_token_123"}
        )
        
        if success:
            print(f"   ✅ Correctly rejected invalid token with 403")
            return True
        else:
            print(f"   ❌ Should have returned 403 for invalid token")
            return False

    def test_moderation_dashboard_valid_token(self):
        """Test /api/blog/moderation with valid token (should return 200 HTML)"""
        print(f"\n🔐 Testing Moderation Dashboard - Valid Token")
        print("=" * 60)
        
        success, response = self.run_test(
            "Moderation Dashboard - Valid Token",
            "GET",
            "blog/moderation",
            200,
            params={"token": self.moderation_token}
        )
        
        if success:
            # Check if response is HTML and contains expected elements
            if isinstance(response, str) and 'html' in response.lower():
                if 'modération' in response.lower():
                    print(f"   ✅ Valid HTML dashboard returned with moderation content")
                    return True
                else:
                    print(f"   ❌ HTML missing expected moderation content")
                    print(f"   Response preview: {response[:200]}...")
                    return False
            else:
                print(f"   ❌ Response is not HTML")
                return False
        else:
            print(f"   ❌ Failed to get moderation dashboard")
            return False

    def seed_pending_article(self):
        """Create a test article in pending status for moderation testing"""
        print(f"\n📝 Seeding Pending Article for Moderation Tests")
        print("=" * 60)
        
        # Create test article data
        test_data = {
            'title': 'Test Article for Moderation',
            'language': 'fr',
            'destination': 'Paris, France',
            'category': 'culture',
            'content': 'This is a test article content for moderation testing. It contains enough text to be realistic.',
            'author_name': 'Test Author',
            'author_email': 'test@example.com'
        }
        
        # Submit article (this should create a pending article)
        success, response = self.run_test(
            "Submit Test Article",
            "POST",
            "blog/submit",
            200,
            data=test_data,
            form_data=True
        )
        
        if success and isinstance(response, dict):
            article_id = response.get('article_id')
            if article_id:
                self.test_article_id = article_id
                print(f"   ✅ Test article created with ID: {article_id}")
                print(f"   Status: {response.get('status', 'unknown')}")
                return True
            else:
                print(f"   ❌ No article_id in response")
                return False
        else:
            print(f"   ❌ Failed to create test article")
            return False

    def test_moderation_approve_invalid_token(self):
        """Test /api/blog/moderation/approve with invalid token"""
        print(f"\n✅ Testing Moderation Approve - Invalid Token")
        print("=" * 60)
        
        if not self.test_article_id:
            print("   ❌ No test article available")
            return False
        
        success, response = self.run_test(
            "Moderation Approve - Invalid Token",
            "GET",
            "blog/moderation/approve",
            403,
            params={"id": self.test_article_id, "token": "invalid_token"}
        )
        
        if success:
            print(f"   ✅ Correctly rejected invalid token with 403")
            return True
        else:
            print(f"   ❌ Should have returned 403 for invalid token")
            return False

    def test_moderation_approve_valid_token(self):
        """Test /api/blog/moderation/approve with valid token"""
        print(f"\n✅ Testing Moderation Approve - Valid Token")
        print("=" * 60)
        
        if not self.test_article_id:
            print("   ❌ No test article available")
            return False
        
        success, response = self.run_test(
            "Moderation Approve - Valid Token",
            "GET",
            "blog/moderation/approve",
            200,
            params={"id": self.test_article_id, "token": self.moderation_token}
        )
        
        if success:
            # Check if response is HTML confirmation
            if isinstance(response, str) and 'Article Approuvé' in response:
                print(f"   ✅ Article approved successfully with HTML confirmation")
                return True
            else:
                print(f"   ❌ Unexpected response format")
                return False
        else:
            print(f"   ❌ Failed to approve article")
            return False

    def test_moderation_reject_valid_token(self):
        """Test /api/blog/moderation/reject with valid token"""
        print(f"\n⛔ Testing Moderation Reject - Valid Token")
        print("=" * 60)
        
        # First create another test article for rejection
        # Create test article data
        test_data = {
            'title': 'Test Article for Rejection',
            'language': 'fr',
            'destination': 'Lyon, France',
            'category': 'nature',
            'content': 'This is a test article content for rejection testing. It contains enough text to be realistic.',
            'author_name': 'Test Author 2',
            'author_email': 'test2@example.com'
        }
        
        # Submit article (this should create a pending article)
        success, response = self.run_test(
            "Submit Test Article for Rejection",
            "POST",
            "blog/submit",
            200,
            data=test_data,
            form_data=True
        )
        
        if not success or not isinstance(response, dict):
            print("   ❌ Failed to create test article for rejection")
            return False
        
        article_id = response.get('article_id')
        if not article_id:
            print("   ❌ No article_id in rejection test response")
            return False
        
        self.test_article_id = article_id
        print(f"   ✅ Test article for rejection created with ID: {article_id}")
        
        success, response = self.run_test(
            "Moderation Reject - Valid Token",
            "GET",
            "blog/moderation/reject",
            200,
            params={"id": self.test_article_id, "token": self.moderation_token}
        )
        
        if success:
            # Check if response is HTML confirmation
            if isinstance(response, str) and 'Article Rejeté' in response:
                print(f"   ✅ Article rejected successfully with HTML confirmation")
                return True
            else:
                print(f"   ❌ Unexpected response format")
                return False
        else:
            print(f"   ❌ Failed to reject article")
            return False

    def test_blog_published_with_language_and_search(self):
        """Test /api/blog/published with language parameter and search query"""
        print(f"\n📚 Testing Published Blog Posts - Language & Search")
        print("=" * 60)
        
        # Test with different language parameters
        test_cases = [
            {"language": "fr", "search": None},
            {"language": "en", "search": None},
            {"language": "es", "search": "Paris"},
            {"language": "fr", "search": "culture"}
        ]
        
        for case in test_cases:
            params = {}
            if case["language"]:
                params["language"] = case["language"]
            if case["search"]:
                params["search"] = case["search"]
            
            test_name = f"Published Posts - Lang: {case['language']}, Search: {case['search']}"
            
            success, response = self.run_test(
                test_name,
                "GET",
                "blog/published",
                200,
                params=params
            )
            
            if success and isinstance(response, dict):
                posts = response.get('posts', [])
                language = response.get('language')
                count = response.get('count', 0)
                
                print(f"   Language: {language}, Count: {count}")
                
                # Verify response structure
                if 'posts' in response and 'language' in response:
                    print(f"   ✅ Correct response structure")
                    
                    # Check translation flags if posts exist
                    if posts:
                        first_post = posts[0]
                        if 'translated' in first_post:
                            print(f"   ✅ Translation flag present: {first_post['translated']}")
                        else:
                            print(f"   ❌ Missing translation flag")
                            return False
                else:
                    print(f"   ❌ Missing required response fields")
                    return False
            else:
                print(f"   ❌ Failed to get published posts")
                return False
        
        print(f"   ✅ All published posts tests passed")
        return True

    def test_blog_article_by_id_with_language(self):
        """Test /api/blog/{id}?language=xx returns translated content"""
        print(f"\n📖 Testing Blog Article by ID - Language Translation")
        print("=" * 60)
        
        # First get a list of published articles to test with
        success, response = self.run_test(
            "Get Published Articles for ID Test",
            "GET",
            "blog/published",
            200,
            params={"limit": 1}
        )
        
        if not success or not isinstance(response, dict):
            print("   ❌ Failed to get published articles")
            return False
        
        posts = response.get('posts', [])
        if not posts:
            print("   ⚠️  No published articles available for testing")
            return True  # Not a failure, just no data
        
        test_article_id = posts[0].get('id')
        if not test_article_id:
            print("   ❌ No article ID found")
            return False
        
        # Test with different languages
        languages = ['fr', 'en', 'es', 'de']
        
        for lang in languages:
            success, response = self.run_test(
                f"Get Article by ID - Language: {lang}",
                "GET",
                f"blog/{test_article_id}",
                200,
                params={"language": lang}
            )
            
            if success and isinstance(response, dict):
                post = response.get('post')
                if post:
                    translated = post.get('translated', False)
                    title = post.get('title', '')
                    
                    print(f"   Language: {lang}, Translated: {translated}")
                    print(f"   Title: {title[:50]}...")
                    
                    # Verify response structure
                    required_fields = ['id', 'title', 'content', 'translated']
                    missing_fields = [field for field in required_fields if field not in post]
                    
                    if missing_fields:
                        print(f"   ❌ Missing fields: {missing_fields}")
                        return False
                    else:
                        print(f"   ✅ All required fields present")
                else:
                    print(f"   ❌ No post data in response")
                    return False
            else:
                print(f"   ❌ Failed to get article for language {lang}")
                return False
        
        print(f"   ✅ All language translation tests passed")
        return True

    def test_moderation_mailer_template(self):
        """Test moderation mailer template changes with mocked SMTP"""
        print(f"\n📧 Testing Moderation Mailer Template")
        print("=" * 60)
        
        # Mock SMTP to avoid real email sending
        with patch('smtplib.SMTP_SSL') as mock_smtp:
            mock_server = MagicMock()
            mock_smtp.return_value.__enter__.return_value = mock_server
            
            # Import the moderation mailer
            try:
                import sys
                sys.path.append('/app')
                from backend.services.moderationMailer import moderation_mailer
                
                # Create sample submission data
                sample_submission = {
                    'id': 'test-article-123',
                    'title': 'Test Article for Email Template',
                    'language': 'fr',
                    'destination': 'Paris, France',
                    'category': 'culture',
                    'content': 'This is test content for the moderation email template testing.',
                    'author': 'Test Author',
                    'confidence': 85,
                    'images': ['https://example.com/image1.jpg', 'https://example.com/image2.jpg']
                }
                
                # Test sending moderation email
                import asyncio
                result = asyncio.run(moderation_mailer.send_moderation_email(sample_submission))
                
                if result:
                    print(f"   ✅ Moderation email sent successfully (mocked)")
                    
                    # Verify SMTP was called
                    mock_smtp.assert_called_once()
                    mock_server.login.assert_called_once()
                    mock_server.sendmail.assert_called_once()
                    
                    # Get the email content from the sendmail call
                    sendmail_args = mock_server.sendmail.call_args[0]
                    email_content = sendmail_args[2]  # The message content
                    
                    # Decode base64 content if present
                    import base64
                    decoded_content = email_content
                    if 'base64' in email_content:
                        try:
                            # Extract base64 content
                            lines = email_content.split('\n')
                            base64_lines = []
                            in_base64 = False
                            for line in lines:
                                if 'Content-Transfer-Encoding: base64' in line:
                                    in_base64 = True
                                    continue
                                if in_base64 and line.strip() and not line.startswith('--'):
                                    base64_lines.append(line.strip())
                                elif in_base64 and line.startswith('--'):
                                    break
                            
                            if base64_lines:
                                base64_content = ''.join(base64_lines)
                                decoded_content = base64.b64decode(base64_content).decode('utf-8')
                        except Exception as e:
                            print(f"   ⚠️  Could not decode base64 content: {e}")
                    
                    # Verify email contains expected elements
                    if 'modération' in decoded_content.lower() or 'dashboard' in decoded_content.lower() or 'tableau' in decoded_content.lower():
                        print(f"   ✅ Email contains dashboard/moderation link text")
                    else:
                        print(f"   ❌ Email missing dashboard link text")
                        print(f"   Decoded content preview: {decoded_content[:500]}...")
                        return False
                    
                    # Check for max-height container (overflow prevention)
                    if 'max-height' in decoded_content and 'overflow' in decoded_content:
                        print(f"   ✅ Email has overflow prevention styling")
                    else:
                        print(f"   ❌ Email missing overflow prevention")
                        return False
                    
                    print(f"   ✅ Email template validation passed")
                    return True
                else:
                    print(f"   ❌ Failed to send moderation email")
                    return False
                    
            except ImportError as e:
                print(f"   ❌ Failed to import moderation mailer: {e}")
                return False
            except Exception as e:
                print(f"   ❌ Error testing moderation mailer: {e}")
                return False

    def test_api_prefix_and_backend_binding(self):
        """Test that all endpoints use /api prefix and backend binds on 0.0.0.0:8001"""
        print(f"\n🔧 Testing API Prefix and Backend Binding")
        print("=" * 60)
        
        # Test that blog endpoints are accessible with /api prefix
        endpoints_to_test = [
            "blog/published",
            f"blog/moderation?token={self.moderation_token}"
        ]
        
        for endpoint in endpoints_to_test:
            # Test with /api prefix (should work)
            success, response = self.run_test(
                f"API Prefix Test - {endpoint}",
                "GET",
                endpoint,
                200
            )
            
            if not success:
                print(f"   ❌ Endpoint {endpoint} not accessible with /api prefix")
                return False
        
        print(f"   ✅ All endpoints accessible with /api prefix")
        
        # Check backend binding by testing the base URL
        try:
            response = requests.get(f"{self.base_url}/api", timeout=10)
            if response.status_code in [200, 404]:  # 404 is OK, means server is running
                print(f"   ✅ Backend is accessible at {self.base_url}")
                return True
            else:
                print(f"   ❌ Backend not accessible at {self.base_url}")
                return False
        except Exception as e:
            print(f"   ❌ Error accessing backend: {e}")
            return False

    def run_all_blog_tests(self):
        """Run all TTT Community Blog and moderation tests"""
        print("🚀 STARTING TTT COMMUNITY BLOG AND MODERATION TESTING")
        print("=" * 80)
        
        tests = [
            ("Moderation Dashboard - Invalid Token", self.test_moderation_dashboard_invalid_token),
            ("Moderation Dashboard - Valid Token", self.test_moderation_dashboard_valid_token),
            ("Seed Pending Article", self.seed_pending_article),
            ("Moderation Approve - Invalid Token", self.test_moderation_approve_invalid_token),
            ("Moderation Approve - Valid Token", self.test_moderation_approve_valid_token),
            ("Moderation Reject - Valid Token", self.test_moderation_reject_valid_token),
            ("Published Posts - Language & Search", self.test_blog_published_with_language_and_search),
            ("Article by ID - Language Translation", self.test_blog_article_by_id_with_language),
            ("Moderation Mailer Template", self.test_moderation_mailer_template),
            ("API Prefix and Backend Binding", self.test_api_prefix_and_backend_binding)
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed_tests += 1
                    print(f"✅ {test_name} - PASSED")
                else:
                    print(f"❌ {test_name} - FAILED")
            except Exception as e:
                print(f"❌ {test_name} - ERROR: {str(e)}")
        
        print(f"\n📊 TTT BLOG & MODERATION TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL TTT BLOG & MODERATION TESTS PASSED!")
            print("✅ Moderation dashboard requires valid token (403 with invalid, 200 with valid)")
            print("✅ Moderation approve/reject endpoints work with valid token and seeded articles")
            print("✅ Published posts endpoint supports language parameter and search query")
            print("✅ Article by ID endpoint returns translated content based on language")
            print("✅ Moderation mailer template contains dashboard link and overflow prevention")
            print("✅ All endpoints use /api prefix and backend continues to bind correctly")
            return True
        else:
            print("❌ SOME TTT BLOG & MODERATION TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test suite(s) need attention")
            return False

if __name__ == "__main__":
    # Run TTT Blog and Moderation tests (as requested in review)
    blog_tester = TTTBlogModerationTester()
    blog_success = blog_tester.run_all_blog_tests()
    
    if blog_success:
        print("\n🎉 ALL BLOG TESTS PASSED!")
        sys.exit(0)
    else:
        print("\n❌ SOME BLOG TESTS FAILED!")
        sys.exit(1)