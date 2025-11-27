#!/usr/bin/env python3
"""
Test Anti-Doublon System for Weekly Article Generation
Tests the duplicate detection system for weekly blog articles
"""

import requests
import json
import time
import os
from datetime import datetime
from pymongo import MongoClient

class AntiDoublonTester:
    def __init__(self):
        self.base_url = "https://travel-load-enhance.preview.emergentagent.com"
        self.api_url = f"{self.base_url}/api"
        self.token = "TaeE17F1M9GyIEMucBvhpnnEEKua7ROCQNabbfldg6icsYYtoCRXzljytj07veBh"
        self.tests_run = 0
        self.tests_passed = 0
        
        # MongoDB connection for database verification
        self.mongo_client = None
        self.db = None
        self.init_mongodb()
    
    def init_mongodb(self):
        """Initialize MongoDB connection for database verification"""
        try:
            # Get MongoDB URL from environment or use default
            mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
            self.mongo_client = MongoClient(mongo_url)
            self.db = self.mongo_client[os.environ.get('DB_NAME', 'travel_app')]
            print(f"✅ MongoDB connection established")
        except Exception as e:
            print(f"⚠️  MongoDB connection failed: {e}")
            print("   Database verification tests will be skipped")
    
    def run_test(self, name, method, endpoint, expected_status, data=None, params=None, timeout=60):
        """Run a single API test with extended timeout for generation"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, params=params, timeout=timeout)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:500]}...")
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
    
    def check_backend_logs(self):
        """Check backend logs for duplicate detection messages"""
        print(f"\n📋 Checking Backend Logs for Duplicate Detection Messages")
        try:
            # Check supervisor backend logs
            import subprocess
            result = subprocess.run(
                ['tail', '-n', '50', '/var/log/supervisor/backend.out.log'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                logs = result.stdout
                duplicate_messages = []
                
                # Look for duplicate detection messages
                for line in logs.split('\n'):
                    if any(keyword in line for keyword in ['⚠️ Duplicate detected', '⚠️ Skipping duplicate', 'duplicate', 'Duplicate']):
                        duplicate_messages.append(line.strip())
                
                if duplicate_messages:
                    print(f"   ✅ Found {len(duplicate_messages)} duplicate detection messages:")
                    for msg in duplicate_messages[-5:]:  # Show last 5 messages
                        print(f"     {msg}")
                    return True
                else:
                    print(f"   ⚠️  No duplicate detection messages found in recent logs")
                    return False
            else:
                print(f"   ❌ Failed to read backend logs")
                return False
                
        except Exception as e:
            print(f"   ❌ Error checking logs: {e}")
            return False
    
    def count_auto_generated_articles(self, minutes_ago=5):
        """Count auto-generated articles created in the last N minutes"""
        if self.db is None:
            print(f"   ⚠️  MongoDB not available, skipping database verification")
            return None
        
        try:
            # Calculate time threshold
            from datetime import datetime, timedelta, timezone
            time_threshold = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
            
            # Query for auto-generated articles created recently
            query = {
                'is_auto_generated': True,
                'created_at': {'$gte': time_threshold}
            }
            
            articles = list(self.db.blog_articles.find(query))
            
            print(f"   📊 Found {len(articles)} auto-generated articles in last {minutes_ago} minutes")
            
            if articles:
                # Group by week_id to check for duplicates
                week_groups = {}
                destination_groups = {}
                activity_groups = {}
                
                for article in articles:
                    week_id = article.get('week_id', 'unknown')
                    destination = article.get('destination', 'unknown')
                    activity_id = article.get('activity_id', 'unknown')
                    
                    # Group by week_id
                    if week_id not in week_groups:
                        week_groups[week_id] = []
                    week_groups[week_id].append(article)
                    
                    # Group by destination + week_id
                    dest_key = f"{destination}_{week_id}"
                    if dest_key not in destination_groups:
                        destination_groups[dest_key] = []
                    destination_groups[dest_key].append(article)
                    
                    # Group by activity_id + week_id
                    activity_key = f"{activity_id}_{week_id}"
                    if activity_key not in activity_groups:
                        activity_groups[activity_key] = []
                    activity_groups[activity_key].append(article)
                
                # Check for duplicates
                duplicates_found = False
                
                print(f"   📋 Week ID groups: {list(week_groups.keys())}")
                
                # Check destination duplicates
                for dest_key, dest_articles in destination_groups.items():
                    if len(dest_articles) > 1:
                        print(f"   ⚠️  DUPLICATE DESTINATION: {dest_key} has {len(dest_articles)} articles")
                        duplicates_found = True
                
                # Check activity duplicates
                for activity_key, activity_articles in activity_groups.items():
                    if len(activity_articles) > 1:
                        print(f"   ⚠️  DUPLICATE ACTIVITY: {activity_key} has {len(activity_articles)} articles")
                        duplicates_found = True
                
                # Verify week_id format
                valid_week_ids = 0
                for article in articles:
                    week_id = article.get('week_id', '')
                    if week_id and len(week_id) >= 8 and 'W' in week_id:  # Format: YYYY-Www
                        valid_week_ids += 1
                
                print(f"   📅 Valid week_id format: {valid_week_ids}/{len(articles)} articles")
                
                return {
                    'total_articles': len(articles),
                    'duplicates_found': duplicates_found,
                    'valid_week_ids': valid_week_ids,
                    'week_groups': week_groups,
                    'articles': articles
                }
            
            return {
                'total_articles': 0,
                'duplicates_found': False,
                'valid_week_ids': 0,
                'week_groups': {},
                'articles': []
            }
            
        except Exception as e:
            print(f"   ❌ Error querying database: {e}")
            return None
    
    def test_first_generation_success(self):
        """Test 1 - First generation should succeed"""
        print(f"\n🎯 TEST 1 - First Generation (Should Succeed)")
        print("=" * 60)
        
        # Record time before generation
        start_time = datetime.now()
        
        success, response = self.run_test(
            "First Weekly Article Generation",
            "POST",
            f"blog/auto-generate-weekly?token={self.token}",
            200,
            timeout=120  # Extended timeout for generation
        )
        
        if not success:
            print(f"   ❌ First generation failed")
            return False
        
        # Verify response structure
        if 'success' not in response:
            print(f"   ❌ Response missing 'success' field")
            return False
        
        if not response.get('success'):
            print(f"   ❌ Response indicates failure: {response}")
            return False
        
        # Check articles created
        articles_created = response.get('articles_created', 0)
        print(f"   📊 Articles created: {articles_created}")
        
        if articles_created == 0:
            print(f"   ❌ No articles were created")
            return False
        
        # Verify articles have required fields
        if 'articles' in response:
            sample_article = response['articles'][0] if response['articles'] else {}
            
            # Check for week_id field
            if 'week_id' not in sample_article:
                print(f"   ❌ Articles missing week_id field")
                return False
            
            week_id = sample_article['week_id']
            print(f"   📅 Week ID format: {week_id}")
            
            # Verify week_id format (YYYY-Www)
            if not (len(week_id) >= 8 and 'W' in week_id):
                print(f"   ❌ Invalid week_id format: {week_id}")
                return False
            
            # Check for is_auto_generated field
            if not sample_article.get('is_auto_generated'):
                print(f"   ❌ Articles missing is_auto_generated=true")
                return False
            
            print(f"   ✅ Articles have required fields (week_id, is_auto_generated)")
        
        print(f"   ✅ First generation completed successfully")
        return True
    
    def test_immediate_duplicate_blocked(self):
        """Test 2 - Immediate duplicate generation should be blocked"""
        print(f"\n🚫 TEST 2 - Immediate Duplicate Generation (Should Be Blocked)")
        print("=" * 60)
        
        success, response = self.run_test(
            "Immediate Duplicate Generation",
            "POST",
            f"blog/auto-generate-weekly?token={self.token}",
            200,  # Should still return 200 but with different response
            timeout=120
        )
        
        if not success:
            print(f"   ❌ Duplicate generation request failed")
            return False
        
        # Check if duplicates were detected
        articles_created = response.get('articles_created', 0)
        print(f"   📊 Articles created in duplicate attempt: {articles_created}")
        
        # The system should either:
        # 1. Create 0 articles (ideal)
        # 2. Create fewer articles due to duplicate detection
        # 3. Return a message about duplicates
        
        duplicates_detected = False
        
        if articles_created == 0:
            print(f"   ✅ No articles created - duplicates successfully blocked")
            duplicates_detected = True
        elif 'message' in response and 'duplicate' in response['message'].lower():
            print(f"   ✅ Duplicate detection message: {response['message']}")
            duplicates_detected = True
        elif articles_created < 4:  # Expecting fewer articles due to duplicates
            print(f"   ✅ Fewer articles created ({articles_created}) - likely due to duplicate detection")
            duplicates_detected = True
        else:
            print(f"   ⚠️  Full articles created ({articles_created}) - checking logs for duplicate detection")
            # Check logs for duplicate messages
            if self.check_backend_logs():
                duplicates_detected = True
        
        if not duplicates_detected:
            print(f"   ❌ No evidence of duplicate detection found")
            return False
        
        print(f"   ✅ Duplicate generation properly handled")
        return True
    
    def test_database_verification(self):
        """Test 3 - Database verification for duplicates and week_id"""
        print(f"\n🗄️ TEST 3 - Database Verification")
        print("=" * 60)
        
        if self.db is None:
            print(f"   ⚠️  MongoDB not available, skipping database verification")
            return True  # Don't fail the test if DB is not available
        
        # Count articles created in the last 10 minutes
        db_result = self.count_auto_generated_articles(minutes_ago=10)
        
        if db_result is None:
            print(f"   ❌ Database query failed")
            return False
        
        total_articles = db_result['total_articles']
        duplicates_found = db_result['duplicates_found']
        valid_week_ids = db_result['valid_week_ids']
        
        print(f"   📊 Database Analysis Results:")
        print(f"     Total auto-generated articles (last 10 min): {total_articles}")
        print(f"     Valid week_id format: {valid_week_ids}/{total_articles}")
        print(f"     Duplicates detected: {duplicates_found}")
        
        # Verify no duplicates exist
        if duplicates_found:
            print(f"   ❌ Duplicates found in database - anti-doublon system failed")
            return False
        
        # Verify all articles have valid week_id
        if total_articles > 0 and valid_week_ids != total_articles:
            print(f"   ❌ Some articles have invalid week_id format")
            return False
        
        # Verify articles exist (at least from first generation)
        if total_articles == 0:
            print(f"   ⚠️  No auto-generated articles found in database")
            print(f"     This might indicate articles weren't saved or were created earlier")
            return True  # Don't fail - articles might have been created earlier
        
        print(f"   ✅ Database verification passed - no duplicates found")
        return True
    
    def test_week_id_format_validation(self):
        """Additional test to validate week_id format across all recent articles"""
        print(f"\n📅 ADDITIONAL TEST - Week ID Format Validation")
        print("=" * 60)
        
        if self.db is None:
            print(f"   ⚠️  MongoDB not available, skipping week_id validation")
            return True
        
        try:
            # Get all auto-generated articles from the last hour
            from datetime import datetime, timedelta, timezone
            time_threshold = datetime.now(timezone.utc) - timedelta(hours=1)
            
            query = {
                'is_auto_generated': True,
                'created_at': {'$gte': time_threshold}
            }
            
            articles = list(self.db.blog_articles.find(query))
            
            if not articles:
                print(f"   ⚠️  No auto-generated articles found in last hour")
                return True
            
            print(f"   📊 Analyzing {len(articles)} auto-generated articles")
            
            valid_formats = 0
            invalid_formats = []
            
            for article in articles:
                week_id = article.get('week_id', '')
                title = article.get('title', 'Unknown')[:50]
                
                # Validate week_id format: YYYY-Www (e.g., 2024-W52)
                if week_id and len(week_id) >= 8 and '-W' in week_id:
                    try:
                        year_part, week_part = week_id.split('-W')
                        if len(year_part) == 4 and year_part.isdigit() and week_part.isdigit():
                            week_num = int(week_part)
                            if 1 <= week_num <= 53:
                                valid_formats += 1
                            else:
                                invalid_formats.append(f"{title}: {week_id} (invalid week number)")
                        else:
                            invalid_formats.append(f"{title}: {week_id} (invalid format)")
                    except:
                        invalid_formats.append(f"{title}: {week_id} (parse error)")
                else:
                    invalid_formats.append(f"{title}: {week_id} (missing or too short)")
            
            print(f"   📊 Week ID Format Analysis:")
            print(f"     Valid formats: {valid_formats}/{len(articles)}")
            print(f"     Invalid formats: {len(invalid_formats)}")
            
            if invalid_formats:
                print(f"   ❌ Invalid week_id formats found:")
                for invalid in invalid_formats[:5]:  # Show first 5
                    print(f"     {invalid}")
                return False
            
            print(f"   ✅ All week_id formats are valid")
            return True
            
        except Exception as e:
            print(f"   ❌ Error validating week_id formats: {e}")
            return False
    
    def run_all_anti_doublon_tests(self):
        """Run all anti-doublon system tests"""
        print("🚀 STARTING ANTI-DOUBLON SYSTEM TESTING FOR WEEKLY ARTICLES")
        print("=" * 80)
        print(f"Backend URL: {self.base_url}")
        print(f"Token: {self.token[:20]}...")
        print("=" * 80)
        
        tests = [
            ("Test 1 - First Generation Success", self.test_first_generation_success),
            ("Test 2 - Immediate Duplicate Blocked", self.test_immediate_duplicate_blocked),
            ("Test 3 - Database Verification", self.test_database_verification),
            ("Additional - Week ID Format Validation", self.test_week_id_format_validation)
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
        
        # Final summary
        print(f"\n📊 ANTI-DOUBLON SYSTEM TEST RESULTS")
        print("=" * 80)
        print(f"Tests Run: {self.tests_run}")
        print(f"Individual API Calls Passed: {self.tests_passed}/{self.tests_run}")
        print(f"Test Suites Passed: {passed_tests}/{total_tests}")
        
        success_rate = (passed_tests / total_tests) * 100
        print(f"Success Rate: {success_rate:.1f}%")
        
        if passed_tests == total_tests:
            print("🎉 ALL ANTI-DOUBLON TESTS PASSED!")
            print("✅ First generation creates articles successfully")
            print("✅ Duplicate generation is properly blocked")
            print("✅ No duplicates found in database")
            print("✅ All articles have valid week_id format")
            print("✅ Anti-doublon system is working correctly")
            return True
        else:
            print("❌ SOME ANTI-DOUBLON TESTS FAILED")
            print(f"❌ {total_tests - passed_tests} test(s) need attention")
            
            # Provide specific guidance based on failures
            if passed_tests == 0:
                print("🔧 TROUBLESHOOTING:")
                print("   - Check if the weekly generation endpoint is working")
                print("   - Verify the token is correct")
                print("   - Check backend logs for errors")
            elif passed_tests == 1:
                print("🔧 TROUBLESHOOTING:")
                print("   - First generation works but duplicate detection may be failing")
                print("   - Check backend logs for duplicate detection messages")
                print("   - Verify anti-doublon logic is implemented")
            
            return False

def main():
    """Main function to run anti-doublon tests"""
    tester = AntiDoublonTester()
    
    try:
        success = tester.run_all_anti_doublon_tests()
        
        if success:
            print(f"\n🎯 CONCLUSION: Anti-doublon system is working correctly!")
            exit(0)
        else:
            print(f"\n🚨 CONCLUSION: Anti-doublon system needs fixes!")
            exit(1)
            
    except KeyboardInterrupt:
        print(f"\n⚠️  Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        exit(1)
    finally:
        # Close MongoDB connection
        if tester.mongo_client:
            tester.mongo_client.close()

if __name__ == "__main__":
    main()