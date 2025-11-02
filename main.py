"""
Main Application for MongoDB AI Agent
This is the main entry point for the MongoDB CRUD AI agent using ReAct and LangGraph.
"""

import os
import sys
from typing import Optional
from react_agent import create_react_agent
from mongodb_tools import mongodb_conn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class MongoDBAIAgent:
    """Main class for the MongoDB AI Agent application"""
    
    def __init__(self):
        self.agent = None
        self.is_initialized = False
    
    def initialize(self) -> bool:
        """Initialize the agent and test MongoDB connection"""
        try:
            print("Initializing MongoDB AI Agent...")
            
            # Test MongoDB connection
            print("Testing MongoDB connection...")
            test_collection = mongodb_conn.get_collection("test")
            mongodb_conn.db.list_collection_names()  # Test database access
            print("MongoDB connection successful!")
            
            # Initialize the ReAct agent
            print("Initializing ReAct agent...")
            self.agent = create_react_agent()
            print("ReAct agent initialized successfully!")
            
            self.is_initialized = True
            return True
            
        except Exception as e:
            print(f"Initialization failed: {str(e)}")
            return False
    
    def run_interactive(self):
        """Run the agent in interactive mode"""
        if not self.is_initialized:
            print("Agent not initialized. Please run initialize() first.")
            return
        
        print("\n" + "="*60)
        print("MongoDB AI Agent - Interactive Mode")
        print("="*60)
        print("Available commands:")
        print("- Type your MongoDB operation request")
        print("- Type 'help' for available operations")
        print("- Type 'tools' to see available tools")
        print("- Type 'quit' or 'exit' to stop")
        print("="*60)
        
        while True:
            try:
                user_input = input("\nYour request: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break
                elif user_input.lower() == 'help':
                    self._show_help()
                elif user_input.lower() == 'tools':
                    self._show_tools()
                elif user_input:
                    print("\nProcessing your request...")
                    response = self.agent.run(user_input)
                    print(f"\nAgent Response:\n{response}")
                else:
                    print("Please enter a valid request or 'help' for assistance.")
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {str(e)}")
    
    def run_single_query(self, query: str) -> str:
        """Run a single query and return the response"""
        if not self.is_initialized:
            return "Agent not initialized. Please run initialize() first."
        
        try:
            return self.agent.run(query)
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    def _show_help(self):
        """Show help information"""
        help_text = """
Available Operations:

CREATE Operations:
- "Create a new product with name 'iPhone' and price 999 in products collection"
- "Add a user with name 'John Doe' and email 'john@example.com' to users collection"

READ Operations:
- "Show all products from products collection"
- "Find users with age greater than 25"
- "Get the first 5 products from products collection"

UPDATE Operations:
- "Update product with name 'iPhone' to have price 1099"
- "Change user email from 'john@example.com' to 'john.doe@example.com'"

DELETE Operations:
- "Delete product with name 'iPhone'"
- "Remove all users with age less than 18"

UTILITY Operations:
- "List all collections in the database"
- "Count how many products are in products collection"
- "Show database statistics"

Tips:
- Be specific about collection names
- Use clear field names and values
- Ask for clarification if needed
        """
        print(help_text)
    
    def _show_tools(self):
        """Show available tools"""
        if self.agent:
            tools = self.agent.get_available_tools()
            print(f"\nAvailable Tools: {', '.join(tools)}")
        else:
            print("Agent not initialized")

def main():
    """Main function"""
    print("Starting MongoDB AI Agent...")
    
    # Check environment variables
    required_vars = ["MONGODB_URI", "MONGODB_NAME", "OPENROUTER_API"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file.")
        return
    
    # Create and initialize the agent
    app = MongoDBAIAgent()
    
    if not app.initialize():
        print("Failed to initialize the agent. Exiting.")
        return
    
    # Check if command line arguments are provided
    if len(sys.argv) > 1:
        # Run single query from command line
        query = " ".join(sys.argv[1:])
        print(f"Running query: {query}")
        response = app.run_single_query(query)
        print(f"\nResponse: {response}")
    else:
        # Run in interactive mode
        app.run_interactive()
    
    # Close MongoDB connection
    try:
        mongodb_conn.close()
        print("MongoDB connection closed.")
    except:
        pass

if __name__ == "__main__":
    main()
