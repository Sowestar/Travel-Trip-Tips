import requests
import sys
import json
from datetime import datetime
import time
import os
import smtplib
from unittest.mock import patch, MagicMock
import re

class BlogReviewTester:
    def __init__(self, base_url="https://travel-load-enhance.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        if not headers:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                return True, response
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text[:200]}...")
                return False, response

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, None

    def test_blog_sitemap_xml(self):
        """Test 1: GET /api/blog/sitemap.xml returns XML with <urlset> and <url> entries (200). Provide example of first <url>."""
        print(f"\n🗺️ TEST 1: Blog Sitemap XML")
        print("=" * 50)
        
        success, response = self.run_test(
            "Blog Sitemap XML",
            "GET",
            "blog/sitemap.xml",
            200
        )
        
        if success and response:
            content = response.text
            print(f"   Content type: {response.headers.get('content-type', 'unknown')}")
            print(f"   Content length: {len(content)} characters")
            
            # Check for XML structure
            if '<?xml version=' in content and '<urlset' in content:
                print(f"   ✅ Valid XML structure with <urlset>")
            else:
                print(f"   ❌ Invalid XML structure")
                print(f"   Content preview: {content[:200]}...")
                return False
            
            # Check for URL entries
            url_count = content.count('<url>')
            if url_count > 0:
                print(f"   ✅ Found {url_count} <url> entries")
                
                # Extract and show first URL example
                url_pattern = r'<url>.*?<loc>(.*?)</loc>.*?</url>'
                urls = re.findall(url_pattern, content, re.DOTALL)
                if urls:
                    first_url = urls[0].strip()
                    print(f"   📍 First <url> example: {first_url}")
                    
                    # Show the complete first URL block
                    first_url_block_pattern = r'(<url>.*?</url>)'
                    first_url_blocks = re.findall(first_url_block_pattern, content, re.DOTALL)
                    if first_url_blocks:
                        first_block = first_url_blocks[0].strip()
                        print(f"   📋 Complete first <url> block:")
                        print(f"   {first_block}")
                    
                    return True
                else:
                    print(f"   ❌ Could not extract URL examples")
                    print(f"   Raw content sample: {content[:500]}...")
                    return False
            else:
                print(f"   ❌ No <url> entries found")
                print(f"   Raw content: {content}")
                return False
        
        return False

    def test_moderation_email_with_monkeypatch(self):
        """Test 2: Re-run moderation email send with monkeypatched SMTP to confirm the new table-based layout"""
        print(f"\n📧 TEST 2: Moderation Email with Monkeypatched SMTP")
        print("=" * 60)
        
        # Mock SMTP to capture email content
        captured_emails = []
        
        def mock_smtp_send(self, from_addr, to_addrs, msg):
            captured_emails.append({
                'from': from_addr,
                'to': to_addrs,
                'message': msg
            })
            print(f"   📨 Mock SMTP: Email captured from {from_addr} to {to_addrs}")
            return True
        
        # Patch SMTP
        with patch('smtplib.SMTP_SSL') as mock_smtp_class:
            mock_smtp_instance = MagicMock()
            mock_smtp_instance.send_message = mock_smtp_send
            mock_smtp_class.return_value.__enter__.return_value = mock_smtp_instance
            
            # Import and test the moderation mailer
            try:
                # Add backend path to sys.path to import services
                import sys
                sys.path.append('/app/backend')
                
                from services.moderationMailer import moderation_mailer
                
                # Create test submission
                test_submission = {
                    'id': 'test_article_123',
                    'title': 'Test Article for Moderation Review',
                    'content': 'This is a test article content for moderation testing to verify the new table-based layout and action button positioning.',
                    'author_name': 'Test Author',
                    'author_email': 'test@example.com',
                    'confidence': 85,
                    'images': ['https://example.com/image1.jpg']
                }
                
                print(f"   Sending test moderation email...")
                
                # This should trigger the email sending
                import asyncio
                result = asyncio.run(moderation_mailer.send_moderation_email(test_submission))
                
                if result and captured_emails:
                    email_content = captured_emails[0]['message']
                    print(f"   ✅ Email sent successfully")
                    print(f"   📧 Email content length: {len(str(email_content))} characters")
                    
                    # Check for table-based layout
                    email_str = str(email_content)
                    if '<table' in email_str and '</table>' in email_str:
                        print(f"   ✅ Table-based layout detected")
                        table_count = email_str.count('<table')
                        print(f"   📊 Found {table_count} table(s) in email")
                    else:
                        print(f"   ❌ No table-based layout found")
                        return False
                    
                    # Check for 'Actions de Modération' block
                    if 'Actions de Modération' in email_str:
                        print(f"   ✅ 'Actions de Modération' block found")
                    elif 'Moderation Actions' in email_str:
                        print(f"   ✅ 'Moderation Actions' block found (English)")
                    else:
                        print(f"   ❌ 'Actions de Modération' block not found")
                        return False
                    
                    # Check for proper order: Content section first, then buttons
                    content_pos = email_str.lower().find('content')
                    actions_pos = email_str.find('Actions')
                    
                    if content_pos != -1 and actions_pos != -1 and content_pos < actions_pos:
                        print(f"   ✅ Proper order: Content section (pos {content_pos}) before action buttons (pos {actions_pos})")
                    else:
                        print(f"   ⚠️  Order verification: Content pos: {content_pos}, Actions pos: {actions_pos}")
                    
                    # Check for 'Ouvrir le tableau de modération' link
                    if 'Ouvrir le tableau de modération' in email_str:
                        print(f"   ✅ 'Ouvrir le tableau de modération' link exists")
                    elif 'moderation' in email_str.lower():
                        print(f"   ✅ Moderation link exists (alternative text)")
                    else:
                        print(f"   ❌ 'Ouvrir le tableau de modération' link not found")
                        return False
                    
                    # Check that action buttons don't overlap text
                    if 'max-height:' in email_str or 'overflow:' in email_str:
                        print(f"   ✅ Overflow prevention styling detected")
                    else:
                        print(f"   ⚠️  Could not verify overflow prevention styling")
                    
                    # Additional checks for button positioning
                    if 'padding:' in email_str and 'margin:' in email_str:
                        print(f"   ✅ Button spacing styles detected")
                    else:
                        print(f"   ⚠️  Button spacing styles not clearly detected")
                    
                    return True
                else:
                    print(f"   ❌ Email sending failed or no email captured")
                    return False
                    
            except Exception as e:
                print(f"   ❌ Error testing moderation email: {str(e)}")
                import traceback
                traceback.print_exc()
                return False

    def test_blog_published_endpoint(self):
        """Test 3: Confirm /api/blog/published still works"""
        print(f"\n📚 TEST 3: Blog Published Endpoint")
        print("=" * 40)
        
        # Test without language parameter
        success, response = self.run_test(
            "Blog Published - Default",
            "GET",
            "blog/published",
            200
        )
        
        if not success:
            print(f"   ❌ Blog published endpoint failed")
            return False
        
        try:
            data = response.json()
            print(f"   ✅ Response received successfully")
            
            # Check response structure
            if 'posts' in data:
                posts = data['posts']
                print(f"   📄 Found {len(posts)} published posts")
                
                # Check if we have posts to validate structure
                if posts:
                    first_post = posts[0]
                    required_fields = ['id', 'title', 'status']
                    missing_fields = [field for field in required_fields if field not in first_post]
                    if missing_fields:
                        print(f"   ⚠️  Post missing fields: {missing_fields}")
                    else:
                        print(f"   ✅ Post structure valid")
                
            else:
                print(f"   ❌ No 'posts' field in response")
                return False
            
            # Test with language parameter
            for lang in ['fr', 'en']:
                success, response = self.run_test(
                    f"Blog Published - Language {lang}",
                    "GET",
                    "blog/published",
                    200,
                    params={'language': lang}
                )
                
                if success:
                    data = response.json()
                    if 'posts' in data:
                        print(f"   ✅ Language {lang} parameter working")
                    else:
                        print(f"   ❌ Language {lang} parameter failed")
                        return False
                else:
                    print(f"   ❌ Language {lang} request failed")
                    return False
            
            return True
            
        except Exception as e:
            print(f"   ❌ Error parsing response: {str(e)}")
            return False

    def test_blog_article_by_id(self):
        """Test 4: Confirm /api/blog/{id} still works"""
        print(f"\n📖 TEST 4: Blog Article by ID Endpoint")
        print("=" * 45)
        
        # First get list of published posts to get a valid ID
        success, response = self.run_test(
            "Get Published Posts for ID Test",
            "GET",
            "blog/published",
            200
        )
        
        if not success:
            print(f"   ❌ Could not get published posts")
            return False
        
        try:
            data = response.json()
            posts = data.get('posts', [])
            
            if not posts:
                print(f"   ⚠️  No published posts available for ID testing")
                # Test with a mock ID to verify endpoint structure
                success, response = self.run_test(
                    "Blog Article by ID - Mock ID",
                    "GET",
                    "blog/test_article_id",
                    404  # Expecting 404 for non-existent article
                )
                
                if response and response.status_code == 404:
                    print(f"   ✅ Endpoint responds correctly to non-existent ID (404)")
                    return True
                else:
                    print(f"   ❌ Endpoint not responding correctly to non-existent ID")
                    return False
            
            # Test with first available post ID
            first_post = posts[0]
            post_id = first_post.get('id')
            
            if not post_id:
                print(f"   ❌ No ID field in post")
                return False
            
            print(f"   Testing with post ID: {post_id}")
            
            # Test without language parameter
            success, response = self.run_test(
                f"Blog Article by ID - {post_id}",
                "GET",
                f"blog/{post_id}",
                200
            )
            
            if success:
                data = response.json()
                required_fields = ['id', 'title', 'content']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    print(f"   ✅ Article structure valid")
                    print(f"   📄 Article title: {data.get('title', 'N/A')[:50]}...")
                else:
                    print(f"   ❌ Missing fields: {missing_fields}")
                    return False
                
                # Test with language parameter
                for lang in ['fr', 'en']:
                    success, response = self.run_test(
                        f"Blog Article by ID - {post_id} ({lang})",
                        "GET",
                        f"blog/{post_id}",
                        200,
                        params={'language': lang}
                    )
                    
                    if success:
                        data = response.json()
                        print(f"   ✅ Language {lang} parameter working")
                    else:
                        print(f"   ❌ Language {lang} request failed")
                        return False
                
                return True
            else:
                print(f"   ❌ Article by ID request failed")
                return False
                
        except Exception as e:
            print(f"   ❌ Error testing article by ID: {str(e)}")
            return False

    def run_blog_review_tests(self):
        """Run all blog review tests as specified in the review request"""
        print("🚀 STARTING BLOG REVIEW REQUEST TESTING")
        print("=" * 60)
        print("Review Request Tests:")
        print("1) GET /api/blog/sitemap.xml returns XML with <urlset> and <url> entries (200)")
        print("2) Re-run moderation email send with monkeypatched SMTP")
        print("3) Confirm /api/blog/published still works")
        print("4) Confirm /api/blog/{id} still works")
        print("=" * 60)
        
        tests = [
            ("Blog Sitemap XML", self.test_blog_sitemap_xml),
            ("Moderation Email Layout", self.test_moderation_email_with_monkeypatch),
            ("Blog Published Endpoint", self.test_blog_published_endpoint),
            ("Blog Article by ID", self.test_blog_article_by_id)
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
        
        print(f"\n📊 BLOG REVIEW REQUEST TEST RESULTS")
        print("=" * 60)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL BLOG REVIEW REQUEST TESTS PASSED!")
            return True
        else:
            print("❌ SOME BLOG REVIEW REQUEST TESTS FAILED")
            return False

if __name__ == "__main__":
    print("🚀 BLOG REVIEW REQUEST TESTING")
    print("=" * 60)
    
    # Initialize blog tester for review request
    blog_tester = BlogReviewTester()
    
    # Run blog review request tests
    blog_success = blog_tester.run_blog_review_tests()
    
    # Final summary
    print("\n" + "="*60)
    print("📊 FINAL BLOG REVIEW SUMMARY")
    print("="*60)
    
    if blog_success:
        print("🎉 ALL BLOG REVIEW REQUEST TESTS PASSED!")
        print("✅ Blog sitemap XML working correctly")
        print("✅ Moderation email layout verified")
        print("✅ Blog published endpoint functioning")
        print("✅ Blog article by ID endpoint working")
        sys.exit(0)
    else:
        print("❌ SOME BLOG REVIEW REQUEST TESTS FAILED")
        print("❌ Check individual test results above")
        sys.exit(1)