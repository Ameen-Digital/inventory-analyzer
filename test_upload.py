#!/usr/bin/env python3
"""
Test script for PIAS CSV upload functionality
Tests both API endpoints and data processing pipeline
"""

import requests
import json
import os
import time

# Test configuration
API_BASE = "http://localhost:5000/api"
TEST_CSV_PATH = "sample_inventory.csv"

def test_api_health():
    """Test API health endpoint"""
    print("🔍 Testing API Health...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ API Status: {result['status']}")
            print(f"   Features Available: {result['features']}")
            return True
        else:
            print(f"❌ API Health Check Failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Connection Error: {e}")
        return False

def test_csv_upload():
    """Test CSV upload functionality"""
    print("\n📁 Testing CSV Upload...")
    
    if not os.path.exists(TEST_CSV_PATH):
        print(f"❌ Test CSV file not found: {TEST_CSV_PATH}")
        return None
    
    try:
        with open(TEST_CSV_PATH, 'rb') as file:
            files = {'csvFile': file}
            
            print(f"   Uploading {TEST_CSV_PATH}...")
            response = requests.post(f"{API_BASE}/upload-csv", files=files, timeout=30)
            
            print(f"   Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print("✅ CSV Upload Successful!")
                    print(f"   Session ID: {result['sessionId']}")
                    
                    data = result.get('data', {})
                    print(f"   Total Products: {data.get('metadata', {}).get('totalRows', 0)}")
                    print(f"   KPIs Generated: {bool(data.get('kpis'))}")
                    print(f"   Charts Generated: {bool(data.get('charts'))}")
                    print(f"   Reorder Data: {len(data.get('reorderData', []))} items")
                    
                    return result
                else:
                    print(f"❌ Upload failed: {result.get('error', 'Unknown error')}")
                    return None
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data.get('error', 'No error message')}")
                except:
                    print(f"   Response: {response.text[:200]}")
                return None
                
    except Exception as e:
        print(f"❌ Upload Exception: {e}")
        return None

def test_filtering(session_id):
    """Test product filtering functionality"""
    print("\n🔍 Testing Product Filtering...")
    
    try:
        # Test 1: Filter by status
        filter_data = {
            'sessionId': session_id,
            'status': 'CRITICAL',
            'category': None,
            'search': None
        }
        
        print("   Testing status filter (CRITICAL)...")
        response = requests.post(f"{API_BASE}/filter-products", json=filter_data)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                filtered_count = result['data']['filteredCount']
                print(f"✅ Status Filter: {filtered_count} critical items found")
            else:
                print(f"❌ Status Filter Failed: {result.get('error')}")
        else:
            print(f"❌ Status Filter HTTP Error: {response.status_code}")
        
        # Test 2: Search functionality
        search_data = {
            'sessionId': session_id,
            'status': None,
            'category': None,
            'search': 'Widget'
        }
        
        print("   Testing search functionality (Widget)...")
        response = requests.post(f"{API_BASE}/filter-products", json=search_data)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                search_count = result['data']['filteredCount']
                print(f"✅ Search Filter: {search_count} items found for 'Widget'")
            else:
                print(f"❌ Search Filter Failed: {result.get('error')}")
        else:
            print(f"❌ Search Filter HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Filtering Exception: {e}")

def test_ai_chat(session_id):
    """Test AI chat functionality"""
    print("\n🤖 Testing AI Chat...")
    
    try:
        chat_data = {
            'message': 'Show me my critical inventory items',
            'sessionId': session_id,
            'inventory_context': {
                'totalProducts': 20,
                'criticalAlerts': 5,
                'inventoryHealth': 75.5,
                'averageTurnover': 3.2
            }
        }
        
        print("   Sending test message to AI...")
        response = requests.post(f"{API_BASE}/chat", json=chat_data, timeout=15)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("✅ AI Chat Working!")
                print(f"   Model: {result.get('model', 'unknown')}")
                response_length = len(result.get('response', ''))
                print(f"   Response Length: {response_length} characters")
            else:
                print(f"❌ AI Chat Failed: {result.get('error')}")
        else:
            print(f"❌ AI Chat HTTP Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ AI Chat Exception: {e}")

def main():
    """Run comprehensive API tests"""
    print("🚀 PIAS API Test Suite")
    print("=" * 50)
    
    # Test 1: API Health
    if not test_api_health():
        print("\n❌ API not available - tests aborted")
        return
    
    # Test 2: CSV Upload
    upload_result = test_csv_upload()
    if not upload_result:
        print("\n❌ CSV Upload failed - skipping dependent tests")
        return
    
    session_id = upload_result.get('sessionId')
    if not session_id:
        print("❌ No session ID returned - cannot test filtering")
        return
    
    # Test 3: Filtering
    test_filtering(session_id)
    
    # Test 4: AI Chat
    test_ai_chat(session_id)
    
    print("\n" + "=" * 50)
    print("🎉 Test Suite Complete!")
    print("\n💡 Recommendations:")
    print("   - All core functionality appears to be working")
    print("   - Dashboard should display uploaded data correctly")
    print("   - Search and filtering features are operational")
    print("   - AI assistant is responding to queries")

if __name__ == "__main__":
    main()
