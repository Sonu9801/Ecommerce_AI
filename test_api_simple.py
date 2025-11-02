"""
Simple API Test Script
Tests the FastAPI endpoints quickly
"""

import requests
import time

def test_api():
    """Test the API endpoints"""
    base_url = "http://localhost:8000"
    
    print("Testing MongoDB AI Agent API...")
    print("="*50)
    
    # Wait a moment for server to start
    time.sleep(2)
    
    try:
        # Test health endpoint
        print("1. Testing health endpoint...")
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health = response.json()
            print(f"   [OK] Health: {health['status']}")
            print(f"   [OK] MongoDB Connected: {health['mongodb_connected']}")
            print(f"   [OK] Agent Initialized: {health['agent_initialized']}")
        else:
            print(f"   [ERROR] Health check failed: {response.status_code}")
            return
        
        # Test collections endpoint
        print("\n2. Testing collections endpoint...")
        response = requests.get(f"{base_url}/collections")
        if response.status_code == 200:
            collections = response.json()
            print(f"   [OK] Collections: {collections['collections']}")
            print(f"   [OK] Count: {collections['count']}")
        else:
            print(f"   [ERROR] Collections failed: {response.status_code}")
        
        # Test query endpoint
        print("\n3. Testing query endpoint...")
        query_data = {"query": "List all collections in the database"}
        response = requests.post(f"{base_url}/query", json=query_data)
        if response.status_code == 200:
            result = response.json()
            print(f"   [OK] Query: {result['query']}")
            print(f"   [OK] Response: {result['response']}")
            print(f"   [OK] Success: {result['success']}")
        else:
            print(f"   [ERROR] Query failed: {response.status_code}")
        
        # Test root endpoint
        print("\n4. Testing root endpoint...")
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            root = response.json()
            print(f"   [OK] Message: {root['message']}")
            print(f"   [OK] Version: {root['version']}")
        else:
            print(f"   [ERROR] Root failed: {response.status_code}")
        
        print("\n" + "="*50)
        print("API Test Completed Successfully!")
        print("="*50)
        print("\nAPI Documentation available at: http://localhost:8000/docs")
        print("API Root: http://localhost:8000/")
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] Could not connect to API server.")
        print("Make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"[ERROR] Error testing API: {str(e)}")

if __name__ == "__main__":
    test_api()
