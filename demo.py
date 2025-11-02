"""
Demo script for MongoDB AI Agent
This script demonstrates the key features of the agent.
"""

from main import MongoDBAIAgent

def run_demo():
    """Run a demonstration of the MongoDB AI Agent"""
    print("="*60)
    print("MongoDB AI Agent - Demo")
    print("="*60)
    
    # Initialize the agent
    app = MongoDBAIAgent()
    if not app.initialize():
        print("Failed to initialize agent")
        return
    
    # Demo queries
    demo_queries = [
        "List all collections in the database",
        "Count how many products are in the products collection",
        "Show me the first 3 products from the products collection"
    ]
    
    print("\nRunning demo queries...\n")
    
    for i, query in enumerate(demo_queries, 1):
        print(f"Demo {i}: {query}")
        print("-" * 40)
        response = app.run_single_query(query)
        print(f"Response: {response}")
        print()
    
    print("="*60)
    print("Demo completed!")
    print("="*60)
    print("\nTo run the agent interactively, use: python main.py")
    print("To run a single query, use: python main.py 'your query here'")

if __name__ == "__main__":
    run_demo()
