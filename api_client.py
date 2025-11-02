"""
API Client for MongoDB AI Agent
This script demonstrates how to use the FastAPI endpoints.
"""

import requests
import json
from typing import Dict, Any

class MongoDBAIAgentClient:
    """Client for MongoDB AI Agent API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        return response.json()
    
    def list_collections(self) -> Dict[str, Any]:
        """List all collections"""
        response = self.session.get(f"{self.base_url}/collections")
        return response.json()
    
    def execute_query(self, query: str) -> Dict[str, Any]:
        """Execute a natural language query"""
        payload = {"query": query}
        response = self.session.post(f"{self.base_url}/query", json=payload)
        return response.json()
    
    def get_available_tools(self) -> Dict[str, Any]:
        """Get available tools"""
        response = self.session.get(f"{self.base_url}/tools")
        return response.json()
    
    def get_examples(self) -> Dict[str, Any]:
        """Get example queries"""
        response = self.session.get(f"{self.base_url}/examples")
        return response.json()

def test_api():
    """Test the API endpoints"""
    client = MongoDBAIAgentClient()
    
    print("="*60)
    print("MongoDB AI Agent API - Client Test")
    print("="*60)
    
    try:
        # Health check
        print("\n1. Health Check:")
        health = client.health_check()
        print(f"Status: {health['status']}")
        print(f"MongoDB Connected: {health['mongodb_connected']}")
        print(f"Agent Initialized: {health['agent_initialized']}")
        
        # List collections
        print("\n2. List Collections:")
        collections = client.list_collections()
        print(f"Collections: {collections['collections']}")
        print(f"Count: {collections['count']}")
        
        # Get available tools
        print("\n3. Available Tools:")
        tools = client.get_available_tools()
        print(f"Tools: {tools['tools']}")
        
        # Get examples
        print("\n4. Example Queries:")
        examples = client.get_examples()
        for category, queries in examples['examples'].items():
            print(f"\n{category.replace('_', ' ').title()}:")
            for query in queries:
                print(f"  - {query}")
        
        # Test a query
        print("\n5. Test Query:")
        test_query = "List all collections in the database"
        result = client.execute_query(test_query)
        print(f"Query: {test_query}")
        print(f"Response: {result['response']}")
        print(f"Success: {result['success']}")
        
    except Exception as e:
        print(f"Error testing API: {str(e)}")
        print("Make sure the API server is running on http://localhost:8000")

if __name__ == "__main__":
    test_api()
