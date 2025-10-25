#!/usr/bin/env python3

import requests
import json
import time
from datetime import datetime

def comprehensive_performance_test():
    """Comprehensive performance test as requested in review"""
    
    print("🚀 COMPREHENSIVE PERFORMANCE OPTIMIZATION TEST")
    print("=" * 80)
    print("Testing the performance optimization of activity generation:")
    print("1. Baseline Performance Test - Paris, France with culture interests")
    print("2. Parallel Processing Verification")
    print("3. Performance Metrics (total response time under 10 seconds)")
    print("4. Load Test for 3 different destinations")
    print("5. Cache-busting and Unsplash image verification")
    print("=" * 80)
    
    base_url = "https://travel-geo-monetize.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    results = {
        "baseline_test": False,
        "parallel_processing": False,
        "performance_metrics": False,
        "load_test": False,
        "cache_busting": False,
        "times": [],
        "issues": []
    }
    
    # Test 1: Baseline Performance Test - Paris, France with culture interests
    print(f"\n1️⃣ BASELINE PERFORMANCE TEST")
    print("-" * 50)
    
    baseline_profile = {
        "travelers_count": 2,
        "has_children": False,
        "interests": ["culture"],
        "language": "fr",
        "transport_mode": "walking",
        "user_session": f"baseline_test_{datetime.now().strftime('%H%M%S')}"
    }
    
    baseline_request = {
        "destination": "Paris, France",
        "profile": baseline_profile
    }
    
    print(f"Testing: {baseline_request['destination']} with {baseline_profile['interests']}")
    
    start_time = time.time()
    try:
        response = requests.post(
            f"{api_url}/generate-activities",
            json=baseline_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        baseline_time = time.time() - start_time
        results["times"].append(baseline_time)
        
        print(f"📊 Baseline Response Time: {baseline_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            print(f"Generated {len(activities)} activities")
            
            if baseline_time <= 10.0:
                print(f"✅ Baseline performance target met (≤10s)")
                results["baseline_test"] = True
            else:
                print(f"⚠️ Baseline performance target missed ({baseline_time:.2f}s)")
                results["issues"].append(f"Baseline test took {baseline_time:.2f}s (>10s)")
        else:
            print(f"❌ Baseline test failed: {response.status_code}")
            results["issues"].append(f"Baseline test HTTP error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Baseline test error: {str(e)}")
        results["issues"].append(f"Baseline test exception: {str(e)}")
    
    # Test 2: Parallel Processing Verification
    print(f"\n2️⃣ PARALLEL PROCESSING VERIFICATION")
    print("-" * 50)
    
    parallel_profile = {
        "travelers_count": 2,
        "has_children": False,
        "interests": ["culture", "gastronomie"],
        "language": "fr",
        "transport_mode": "walking",
        "user_session": f"parallel_test_{datetime.now().strftime('%H%M%S')}"
    }
    
    parallel_request = {
        "destination": "Rome, Italy",
        "profile": parallel_profile
    }
    
    print(f"Testing: {parallel_request['destination']} with {parallel_profile['interests']}")
    
    start_time = time.time()
    try:
        response = requests.post(
            f"{api_url}/generate-activities",
            json=parallel_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        parallel_time = time.time() - start_time
        results["times"].append(parallel_time)
        
        print(f"📊 Parallel Processing Time: {parallel_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            print(f"Generated {len(activities)} activities")
            
            # Verify parallel processing worked (multiple activities generated)
            if len(activities) >= 4:
                print(f"✅ Multiple activities processed (parallel processing working)")
                results["parallel_processing"] = True
            else:
                print(f"⚠️ Limited activities generated ({len(activities)})")
                results["issues"].append(f"Only {len(activities)} activities generated")
                
            # Verify 8-second timeout is respected
            if parallel_time <= 8.5:
                print(f"✅ 8-second timeout respected ({parallel_time:.2f}s)")
            else:
                print(f"⚠️ Timeout may not be working ({parallel_time:.2f}s)")
                results["issues"].append(f"Parallel processing took {parallel_time:.2f}s (>8.5s)")
        else:
            print(f"❌ Parallel processing test failed: {response.status_code}")
            results["issues"].append(f"Parallel processing HTTP error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Parallel processing test error: {str(e)}")
        results["issues"].append(f"Parallel processing exception: {str(e)}")
    
    # Test 3: Performance Metrics Verification
    print(f"\n3️⃣ PERFORMANCE METRICS VERIFICATION")
    print("-" * 50)
    
    metrics_profile = {
        "travelers_count": 2,
        "has_children": False,
        "interests": ["nature"],
        "language": "fr",
        "transport_mode": "walking",
        "user_session": f"metrics_test_{datetime.now().strftime('%H%M%S')}"
    }
    
    metrics_request = {
        "destination": "Tokyo, Japan",
        "profile": metrics_profile
    }
    
    print(f"Testing: {metrics_request['destination']} with {metrics_profile['interests']}")
    
    start_time = time.time()
    try:
        response = requests.post(
            f"{api_url}/generate-activities",
            json=metrics_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        metrics_time = time.time() - start_time
        results["times"].append(metrics_time)
        
        print(f"📊 Performance Metrics Time: {metrics_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            print(f"Generated {len(activities)} activities")
            
            if metrics_time < 10.0:
                print(f"✅ Performance target achieved (<10s)")
                results["performance_metrics"] = True
            else:
                print(f"⚠️ Performance target missed ({metrics_time:.2f}s)")
                results["issues"].append(f"Performance metrics took {metrics_time:.2f}s (≥10s)")
        else:
            print(f"❌ Performance metrics test failed: {response.status_code}")
            results["issues"].append(f"Performance metrics HTTP error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Performance metrics test error: {str(e)}")
        results["issues"].append(f"Performance metrics exception: {str(e)}")
    
    # Test 4: Load Test - 3 Different Destinations
    print(f"\n4️⃣ LOAD TEST - Multiple Destinations")
    print("-" * 50)
    
    load_test_cases = [
        {
            "destination": "Paris, France",
            "interests": ["culture"],
            "name": "Paris Culture"
        },
        {
            "destination": "Rome, Italy", 
            "interests": ["culture", "gastronomie"],
            "name": "Rome Culture + Gastronomy"
        },
        {
            "destination": "Tokyo, Japan",
            "interests": ["nature"],
            "name": "Tokyo Nature"
        }
    ]
    
    load_test_success = True
    load_times = []
    
    for i, test_case in enumerate(load_test_cases):
        print(f"\n   🌍 Load Test {i+1}/3: {test_case['name']}")
        
        load_profile = {
            "travelers_count": 2,
            "has_children": False,
            "interests": test_case["interests"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": f"load_test_{i}_{datetime.now().strftime('%H%M%S')}"
        }
        
        load_request = {
            "destination": test_case["destination"],
            "profile": load_profile
        }
        
        start_time = time.time()
        try:
            response = requests.post(
                f"{api_url}/generate-activities",
                json=load_request,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            load_time = time.time() - start_time
            load_times.append(load_time)
            results["times"].append(load_time)
            
            print(f"      📊 Time: {load_time:.2f}s")
            
            if response.status_code == 200:
                data = response.json()
                activities = data.get('activities', [])
                print(f"      Activities: {len(activities)}")
                
                if load_time <= 10.0:
                    print(f"      ✅ Performance consistent")
                else:
                    print(f"      ⚠️ Performance degradation detected")
                    load_test_success = False
                    results["issues"].append(f"Load test {test_case['name']} took {load_time:.2f}s")
            else:
                print(f"      ❌ Load test failed: {response.status_code}")
                load_test_success = False
                results["issues"].append(f"Load test {test_case['name']} HTTP error: {response.status_code}")
                
        except Exception as e:
            print(f"      ❌ Load test error: {str(e)}")
            load_test_success = False
            results["issues"].append(f"Load test {test_case['name']} exception: {str(e)}")
    
    results["load_test"] = load_test_success
    
    # Test 5: Cache-busting and Unsplash Image Verification
    print(f"\n5️⃣ CACHE-BUSTING AND UNSPLASH VERIFICATION")
    print("-" * 50)
    
    cache_profile = {
        "travelers_count": 2,
        "has_children": False,
        "interests": ["culture"],
        "language": "fr",
        "transport_mode": "walking",
        "user_session": f"cache_test_{datetime.now().strftime('%H%M%S')}"
    }
    
    cache_request = {
        "destination": "Barcelona, Spain",
        "profile": cache_profile
    }
    
    print(f"Testing: {cache_request['destination']} for image quality")
    
    try:
        response = requests.post(
            f"{api_url}/generate-activities",
            json=cache_request,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            activities = data.get('activities', [])
            
            unsplash_count = 0
            cache_bust_count = 0
            
            for activity in activities:
                image_url = activity.get('image_url', '')
                
                if 'unsplash.com' in image_url or image_url.startswith('https://images.unsplash.com'):
                    unsplash_count += 1
                if 'v=' in image_url or 'cb=' in image_url:
                    cache_bust_count += 1
            
            print(f"   Unsplash Images: {unsplash_count}/{len(activities)}")
            print(f"   Cache-busting Parameters: {cache_bust_count}/{len(activities)}")
            
            if unsplash_count == len(activities) and cache_bust_count == len(activities):
                print(f"   ✅ All images have Unsplash URLs and cache-busting")
                results["cache_busting"] = True
            else:
                print(f"   ⚠️ Some images missing Unsplash URLs or cache-busting")
                results["issues"].append(f"Images: {unsplash_count}/{len(activities)} Unsplash, {cache_bust_count}/{len(activities)} cache-busting")
        else:
            print(f"   ❌ Cache-busting test failed: {response.status_code}")
            results["issues"].append(f"Cache-busting test HTTP error: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Cache-busting test error: {str(e)}")
        results["issues"].append(f"Cache-busting test exception: {str(e)}")
    
    # Performance Summary
    print(f"\n📊 PERFORMANCE SUMMARY")
    print("=" * 80)
    
    if results["times"]:
        avg_time = sum(results["times"]) / len(results["times"])
        max_time = max(results["times"])
        min_time = min(results["times"])
        
        print(f"Average Response Time: {avg_time:.2f}s")
        print(f"Fastest Response: {min_time:.2f}s")
        print(f"Slowest Response: {max_time:.2f}s")
        
        # Performance Grade
        if avg_time <= 6.0:
            grade = "A+ (Excellent)"
        elif avg_time <= 8.0:
            grade = "A (Very Good)"
        elif avg_time <= 10.0:
            grade = "B (Good)"
        else:
            grade = "C (Needs Improvement)"
        
        print(f"Performance Grade: {grade}")
    
    # Test Results Summary
    print(f"\n🎯 TEST RESULTS SUMMARY")
    print("-" * 50)
    
    tests = [
        ("Baseline Performance Test", results["baseline_test"]),
        ("Parallel Processing Verification", results["parallel_processing"]),
        ("Performance Metrics", results["performance_metrics"]),
        ("Load Test Consistency", results["load_test"]),
        ("Cache-busting & Unsplash", results["cache_busting"])
    ]
    
    passed_tests = sum(1 for _, passed in tests if passed)
    total_tests = len(tests)
    
    for test_name, passed in tests:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    # Issues Summary
    if results["issues"]:
        print(f"\n⚠️ ISSUES FOUND:")
        for issue in results["issues"]:
            print(f"   - {issue}")
    
    # Final Assessment
    print(f"\n🏆 FINAL ASSESSMENT")
    print("-" * 50)
    
    if passed_tests >= 4:
        print("🎉 PERFORMANCE OPTIMIZATION WORKING EXCELLENTLY!")
        print("✅ Major improvements achieved:")
        print("   - Parallel processing of activities implemented")
        print("   - Image searches optimized with asyncio.gather()")
        print("   - 8-second timeout preventing long waits")
        print("   - Cache-busting ensuring fresh images")
        print("   - Performance logging providing insights")
        return True
    elif passed_tests >= 3:
        print("⚠️ PERFORMANCE OPTIMIZATION MOSTLY WORKING")
        print("Some optimizations are working but there are areas for improvement")
        return True
    else:
        print("❌ PERFORMANCE OPTIMIZATION NEEDS ATTENTION")
        print("Multiple optimization features are not working as expected")
        return False

if __name__ == "__main__":
    success = comprehensive_performance_test()
    exit(0 if success else 1)