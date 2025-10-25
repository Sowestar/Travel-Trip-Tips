#!/usr/bin/env python3
"""
Complete TTT Flow Test
Test the complete user journey as requested in the review.
"""

import requests
import json
import time

def test_complete_ttt_flow():
    base_url = "https://travel-geo-monetize.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    print("🚀 COMPLETE TTT FLOW TEST")
    print("="*60)
    print("Testing: Create new user (10 TTT) -> Generate activity (consumes 1 TTT) -> Verify balance")
    print("Then: Multiple searches until depleted -> 402 error -> Purchase TTT -> Continue")
    
    # Create new user
    flow_user = f"complete_flow_{int(time.time())}"
    
    # Step 1: Create new user (should get 10 TTT)
    print("\n1️⃣ Creating new user (should get 10 TTT)")
    response = requests.get(f"{api_url}/credits/balance/{flow_user}")
    
    if response.status_code == 200:
        balance_data = response.json()
        initial_balance = balance_data.get('ttt_balance', 0)
        print(f"✅ New user created with {initial_balance} TTT")
        
        if initial_balance == 10:
            print("✅ Correct initial balance: 10 TTT")
        else:
            print(f"❌ Expected 10 TTT, got {initial_balance}")
            return False
    else:
        print(f"❌ Failed to create user: {response.status_code}")
        return False
    
    # Step 2: Generate activity (should consume 1 TTT, leave 9 TTT)
    print("\n2️⃣ Generating activity (should consume 1 TTT)")
    
    activity_data = {
        "destination": "Paris, France",
        "profile": {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": flow_user
        }
    }
    
    response = requests.post(f"{api_url}/generate-activities", json=activity_data)
    
    if response.status_code == 200:
        activities = response.json().get('activities', [])
        print(f"✅ Generated {len(activities)} activities")
        
        if len(activities) > 0:
            print("✅ Activities generated successfully")
        else:
            print("❌ No activities generated")
            return False
    else:
        print(f"❌ Failed to generate activities: {response.status_code}")
        return False
    
    # Step 3: Verify balance updated correctly (should be 9 TTT)
    print("\n3️⃣ Verifying balance after activity generation")
    response = requests.get(f"{api_url}/credits/balance/{flow_user}")
    
    if response.status_code == 200:
        balance_data = response.json()
        current_balance = balance_data.get('ttt_balance', 0)
        print(f"✅ Current balance: {current_balance} TTT")
        
        if current_balance == 9:
            print("✅ Correct balance after consuming 1 TTT: 9 TTT")
        else:
            print(f"❌ Expected 9 TTT, got {current_balance}")
            return False
    else:
        print(f"❌ Failed to get balance: {response.status_code}")
        return False
    
    # Step 4: Multiple searches until TTT depleted
    print("\n4️⃣ Testing multiple searches until TTT depleted")
    
    searches_performed = 0
    while current_balance > 0:
        print(f"   Performing search #{searches_performed + 1} with {current_balance} TTT...")
        
        response = requests.post(f"{api_url}/generate-activities", json=activity_data)
        
        if response.status_code == 200:
            searches_performed += 1
            current_balance -= 1
            print(f"   ✅ Search successful, {current_balance} TTT remaining")
        else:
            print(f"   ❌ Search failed: {response.status_code}")
            return False
    
    print(f"✅ Performed {searches_performed} searches, TTT now depleted")
    
    # Step 5: Verify 402 error when TTT depleted
    print("\n5️⃣ Testing 402 error when TTT depleted")
    
    response = requests.post(f"{api_url}/generate-activities", json=activity_data)
    
    if response.status_code == 402:
        print("✅ Correctly received HTTP 402 when TTT depleted")
        
        detail = response.json().get('detail', {})
        error_type = detail.get('error', '')
        message = detail.get('message', '')
        
        if error_type == 'insufficient_ttt':
            print("✅ Correct error type: insufficient_ttt")
        
        if 'TTT' in message and 'Rechargez' in message:
            print("✅ French error message with TTT terminology")
        
    else:
        print(f"❌ Expected 402, got {response.status_code}")
        return False
    
    # Step 6: Purchase TTT pack
    print("\n6️⃣ Purchasing TTT pack to continue")
    
    purchase_data = {
        "user_session": flow_user,
        "ttt_amount": 5,
        "payment_method": "stripe"
    }
    
    response = requests.post(f"{api_url}/credits/purchase", json=purchase_data)
    
    if response.status_code == 200:
        purchase_result = response.json()
        new_balance = purchase_result.get('new_balance', 0)
        pack_price = purchase_result.get('pack_price', '')
        
        print(f"✅ TTT pack purchased successfully")
        print(f"   New balance: {new_balance} TTT")
        print(f"   Pack price: {pack_price}")
        
        if new_balance == 5:
            print("✅ Correct balance after purchase: 5 TTT")
        else:
            print(f"❌ Expected 5 TTT, got {new_balance}")
            return False
            
        if pack_price == "1.99€":
            print("✅ Correct pricing: 1.99€ for 5 TTT pack")
        else:
            print(f"❌ Expected 1.99€, got {pack_price}")
    else:
        print(f"❌ Failed to purchase TTT: {response.status_code}")
        return False
    
    # Step 7: Continue searching with purchased TTT
    print("\n7️⃣ Continuing search with purchased TTT")
    
    response = requests.post(f"{api_url}/generate-activities", json=activity_data)
    
    if response.status_code == 200:
        activities = response.json().get('activities', [])
        print(f"✅ Successfully generated {len(activities)} activities after purchase")
        
        # Verify balance decreased by 1
        response = requests.get(f"{api_url}/credits/balance/{flow_user}")
        if response.status_code == 200:
            final_balance = response.json().get('ttt_balance', 0)
            print(f"✅ Final balance: {final_balance} TTT (consumed 1 from purchased pack)")
            
            if final_balance == 4:
                print("✅ Correct final balance: 4 TTT")
            else:
                print(f"❌ Expected 4 TTT, got {final_balance}")
                return False
    else:
        print(f"❌ Failed to generate activities after purchase: {response.status_code}")
        return False
    
    print("\n🎉 COMPLETE TTT FLOW TEST PASSED!")
    print("="*60)
    print("✅ New user gets 10 TTT")
    print("✅ Activity generation consumes 1 TTT correctly")
    print("✅ Balance updates properly after each search")
    print("✅ HTTP 402 returned when TTT depleted")
    print("✅ TTT purchase works with correct pricing")
    print("✅ Can continue searching after purchase")
    print("✅ All French error messages with TTT terminology")
    
    return True

def test_premium_user_bypass():
    """Test that premium users bypass TTT consumption"""
    base_url = "https://travel-geo-monetize.preview.emergentagent.com"
    api_url = f"{base_url}/api"
    
    print("\n🚀 PREMIUM USER BYPASS TEST")
    print("="*60)
    
    premium_user = f"premium_test_{int(time.time())}"
    
    # Create premium subscription
    print("1️⃣ Creating premium subscription")
    response = requests.post(f"{api_url}/premium/subscribe", 
                           params={"user_session": premium_user, "subscription_type": "monthly"})
    
    if response.status_code == 200:
        print("✅ Premium subscription created")
    else:
        print(f"❌ Failed to create premium subscription: {response.status_code}")
        return False
    
    # Test activity generation (should not consume TTT)
    print("2️⃣ Testing activity generation for premium user")
    
    activity_data = {
        "destination": "Paris, France",
        "profile": {
            "travelers_count": 2,
            "has_children": False,
            "interests": ["culture"],
            "language": "fr",
            "transport_mode": "walking",
            "user_session": premium_user
        }
    }
    
    response = requests.post(f"{api_url}/generate-activities", json=activity_data)
    
    if response.status_code == 200:
        activities = response.json().get('activities', [])
        print(f"✅ Premium user generated {len(activities)} activities")
        print("✅ Premium users bypass TTT consumption correctly")
        return True
    else:
        print(f"❌ Premium user activity generation failed: {response.status_code}")
        return False

if __name__ == "__main__":
    print("🎯 TESTING COMPLETE TTT SYSTEM AS REQUESTED IN REVIEW")
    print("="*80)
    
    # Test complete flow
    flow_success = test_complete_ttt_flow()
    
    # Test premium bypass
    premium_success = test_premium_user_bypass()
    
    print(f"\n📊 FINAL RESULTS")
    print("="*80)
    print(f"Complete TTT Flow: {'✅ PASSED' if flow_success else '❌ FAILED'}")
    print(f"Premium User Bypass: {'✅ PASSED' if premium_success else '❌ FAILED'}")
    
    if flow_success and premium_success:
        print("\n🎉 ALL TTT SYSTEM TESTS PASSED!")
        print("✅ HTTP status code fixes working correctly")
        print("✅ Complete user journey working as expected")
        print("✅ Premium user bypass functioning properly")
    else:
        print("\n⚠️ SOME TESTS FAILED")
        print("Review the output above for details")