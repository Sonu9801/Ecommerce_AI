"""
Test script for the MongoDB AI Agent
This script tests the basic functionality of the agent.
"""

import os
from main import MongoDBAIAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_agent():
    """Test the MongoDB AI Agent"""
    print("Testing MongoDB AI Agent...")
    
    # Create and initialize the agent
    app = MongoDBAIAgent()
    
    if not app.initialize():
        print("Failed to initialize agent")
        return False
    
    # Test queries
    test_queries = [
        "List all collections in the database",
        "Create a test product with name 'Test Laptop' and price 1299.99 in products collection",
        "Read all products from products collection",
        "Count documents in products collection",
        "Update the test product price to 1199.99",
        "Delete the test product"
    ]
    
    print("\n" + "="*60)
    print("Running Test Queries")
    print("="*60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nTest {i}: {query}")
        print("-" * 40)
        
        try:
            response = app.run_single_query(query)
            print(f"Response: {response}")
        except Exception as e:
            print(f"Error: {str(e)}")
    
    print("\n" + "="*60)
    print("Test completed!")
    print("="*60)
    
    return True

if __name__ == "__main__":
    test_agent()
