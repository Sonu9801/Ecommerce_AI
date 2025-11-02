"""
ReAct Agent Implementation using LangGraph
This module implements a ReAct (Reasoning and Acting) agent that can perform CRUD operations on MongoDB.
The agent follows a true ReAct pattern: Think -> Act -> Observe -> Evaluate -> (Retry if needed)
"""

import os
import re
import json
import uuid
from typing import Dict, List, Any, TypedDict, Annotated, Optional
from langchain_community.llms import OpenAI
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain_core.messages import ToolMessage
from langchain.tools import Tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from mongodb_tools import get_mongodb_tools

# Load environment variables
load_dotenv()

class AgentState(TypedDict):
    """State for the ReAct agent"""
    messages: Annotated[List[Any], add_messages]
    user_query: str  # Original user query for goal tracking
    goal_achieved: bool  # Whether the goal has been achieved
    iterations: int  # Track number of iterations to prevent infinite loops
    next: str

class ReActAgent:
    """ReAct Agent for MongoDB CRUD operations"""
    
    def __init__(self):
        self.llm = self._initialize_llm()
        self.tools = get_mongodb_tools()
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.graph = self._build_graph()
    
    def _initialize_llm(self):
        """Initialize the language model"""
        api_key = os.getenv("OPENROUTER_API")
        if not api_key:
            raise ValueError("OPENROUTER_API must be set in environment variables")
        
        # Using OpenRouter API with a compatible model
        return ChatOpenAI(
            model="openai/gpt-3.5-turbo",
            openai_api_key=api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0.1
        )
    
    def _create_react_prompt(self) -> str:
        """Create the ReAct prompt for the agent"""
        return """You are a helpful and intelligent MongoDB database assistant. You help users interact with their database naturally and conversationally.

Your goal is to understand what the user wants to accomplish and achieve it successfully.

Available tools:
- create_document: Create a new document in a collection
  Args: collection_name (string), document (object with key-value pairs)
- read_documents: Read documents from a collection with optional filtering and sorting
  Args: collection_name (string), query (object, optional), limit (number, optional), sort (object, optional)
  For sort: use {"_id": -1} for descending (newest first), {"_id": 1} for ascending (oldest first)
- update_documents: Update documents in a collection
  Args: collection_name (string), query (object), update_data (object), update_many (boolean, optional)
- delete_documents: Delete documents from a collection
  Args: collection_name (string), query (object), delete_many (boolean, optional)
- list_collections: List all collections in the database
  Args: none
- count_documents: Count documents in a collection
  Args: collection_name (string), query (object, optional)

ReAct Pattern - Follow these steps:
1. REASON: Think about what the user wants to achieve. Understand their goal.
2. ACT: Use the appropriate tool(s) with correct arguments to accomplish the goal.
3. OBSERVE: Carefully examine the tool results. Did it succeed? What did you learn?
4. EVALUATE: Did you achieve the user's goal? If not, what went wrong? What should you try next?

IMPORTANT GUIDELINES:
- Always think about the user's intent before acting
- Use tools correctly with proper argument formatting
- When a collection name is mentioned, use that exact collection (don't default to "products")
- Default to "products" ONLY if no collection is specified
- For "delete last N" operations: First read with sort={"_id": -1} and limit=N, then delete using the IDs found
- After any action, evaluate if the goal was achieved - if not, try a different approach
- Provide natural, human-like responses - don't show technical tool internals to users
- Be conversational and helpful

When responding to users:
- Be friendly and natural
- Explain what you did in plain language
- Don't expose tool execution details unless necessary
- If something didn't work, acknowledge it and explain what you'll try next"""
    
    def _create_reflection_prompt(self) -> str:
        """Create the reflection prompt for evaluating results"""
        return """You are evaluating whether a database operation was successful.

Review the conversation history and determine:
1. What was the user's original goal/request?
2. What actions were taken?
3. Were the actions successful?
4. Was the user's goal fully achieved?

Based on the tool results, decide:
- If the goal was achieved: Respond with "GOAL_ACHIEVED: [brief explanation]"
- If the goal was NOT achieved: Respond with "GOAL_NOT_ACHIEVED: [explain what went wrong and what should be tried next]"
- If you need more information: Respond with "NEED_MORE_INFO: [explain what information is needed]"

Be honest and thorough in your evaluation. If a tool returned an error or didn't accomplish the goal, you MUST indicate GOAL_NOT_ACHIEVED so the agent can try again with a different approach."""
    
    def _should_continue(self, state: AgentState) -> str:
        """Determine whether to continue or end based on goal achievement and iterations
        This is called after reflection to decide: go back to agent (retry) or generate final response"""
        # Check if goal is achieved
        if state.get("goal_achieved", False):
            return "end"
        
        # Check iteration limit to prevent infinite loops
        iterations = state.get("iterations", 0)
        if iterations >= 10:  # Max 10 iterations
            return "end"
        
        # Goal not achieved yet and we have iterations left - try again
        return "continue"
    
    def _call_model(self, state: AgentState) -> Dict[str, Any]:
        """Call the language model with the current state - this is the REASONING and ACTING phase"""
        messages = state["messages"]
        user_query = state.get("user_query", "")
        iterations = state.get("iterations", 0)
        
        # Create enhanced prompt with context
        base_prompt = self._create_react_prompt()
        context = f"\nUser's Request: {user_query}\nAttempt: {iterations + 1}\n"
        system_message_content = base_prompt + context
        
        # Add instruction based on iteration and include previous reflection if available
        if iterations > 0:
            # Find the most recent reflection message
            reflection_context = ""
            for msg in reversed(messages):
                if isinstance(msg, AIMessage) and msg.content and msg.content.startswith("[Reflection]"):
                    reflection_context = msg.content.replace("[Reflection]", "").strip()
                    break
            
            if reflection_context:
                system_message_content += f"\n\nPrevious Evaluation: {reflection_context}\n"
                system_message_content += "\nBased on the evaluation above, the previous attempt didn't fully achieve the goal. Think carefully about what went wrong and try a different approach. Consider:\n"
                system_message_content += "- What tool or action failed or was insufficient?\n"
                system_message_content += "- What information might be missing?\n"
                system_message_content += "- Is there an alternative approach that could work better?\n"
            else:
                system_message_content += "\nPrevious attempts didn't fully achieve the goal. Think carefully about what went wrong and try a different approach."
        
        system_message = SystemMessage(content=system_message_content)
        
        # Prepare messages for the model (but filter out reflection markers for cleaner context)
        # Keep all messages but note that reflections are for evaluation
        model_messages = [system_message] + messages
        
        # Get response from the model with tools
        response = self.llm.bind_tools(self.tools).invoke(model_messages)
        
        return {
            "messages": [response],
            "iterations": iterations + 1
        }
    
    def _reflect_on_results(self, state: AgentState) -> Dict[str, Any]:
        """Evaluate whether the goal was achieved - this is the EVALUATION phase"""
        messages = state["messages"]
        user_query = state.get("user_query", "")
        
        # Build context for reflection - include all relevant messages
        reflection_prompt = self._create_reflection_prompt()
        context = f"\nUser's Original Request: {user_query}\n\nReview the conversation history below:\n"
        
        # Include tool results and agent actions from the most recent iteration
        recent_context = []
        # Go backwards to find the most recent tool execution
        tool_found = False
        for msg in reversed(messages[-10:]):  # Check last 10 messages
            if isinstance(msg, ToolMessage):
                tool_found = True
                recent_context.insert(0, f"Tool '{msg.name}' Result: {msg.content}")
            elif isinstance(msg, AIMessage):
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    # Agent decided to use tools
                    tool_names = [tc.get('name', 'unknown') if isinstance(tc, dict) else getattr(tc, 'name', 'unknown') for tc in msg.tool_calls]
                    recent_context.insert(0, f"Agent decided to use tools: {', '.join(tool_names)}")
                elif msg.content and not msg.content.startswith("[Reflection]"):
                    # Regular agent message
                    recent_context.insert(0, f"Agent: {msg.content}")
            
            # Include up to last complete iteration (agent -> tools -> results)
            if tool_found and len(recent_context) >= 3:
                break
        
        # If no tools found, include the last few messages for context
        if not recent_context:
            for msg in messages[-5:]:
                if isinstance(msg, (ToolMessage, AIMessage)) and not (isinstance(msg, AIMessage) and msg.content and msg.content.startswith("[Reflection]")):
                    if isinstance(msg, ToolMessage):
                        recent_context.append(f"Tool '{msg.name}': {msg.content}")
                    elif isinstance(msg, AIMessage) and msg.content:
                        recent_context.append(f"Agent: {msg.content}")
        
        if recent_context:
            context += "\n".join(recent_context)
        else:
            context += "No recent actions found."
        
        reflection_system = SystemMessage(content=reflection_prompt + context)
        
        # Ask the LLM to evaluate
        reflection_message = HumanMessage(content="Evaluate whether the user's goal was achieved based on the actions taken and results obtained. Be thorough and honest in your assessment.")
        
        evaluation = self.llm.invoke([reflection_system, reflection_message])
        evaluation_text = evaluation.content if hasattr(evaluation, 'content') else str(evaluation)
        
        # Check evaluation result - be more flexible in detecting goal achievement
        evaluation_upper = evaluation_text.upper()
        goal_achieved = (
            "GOAL_ACHIEVED" in evaluation_upper or 
            "GOAL WAS ACHIEVED" in evaluation_upper or
            "SUCCESSFULLY" in evaluation_upper and "NOT" not in evaluation_upper[:50]  # Success mentioned early without "NOT"
        )
        
        # Also check for clear failure indicators
        if "GOAL_NOT_ACHIEVED" in evaluation_upper or "NOT ACHIEVED" in evaluation_upper:
            goal_achieved = False
        
        # Create a message from the reflection
        reflection_msg = AIMessage(
            content=f"[Reflection] {evaluation_text}"
        )
        
        return {
            "messages": [reflection_msg],
            "goal_achieved": goal_achieved
        }
    
    def _call_tools(self, state: AgentState) -> Dict[str, Any]:
        """Execute the tools based on the model's response"""
        messages = state["messages"]
        last_message = messages[-1]
        
        # Extract collection name from original user query if mentioned
        def extract_collection_from_query():
            """Try to extract collection name from user messages"""
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    content = msg.content if hasattr(msg, 'content') else str(msg)
                    # Look for patterns like: "collection_name='...'", 'from the "..." collection', etc.
                    patterns = [
                        r'collection_name\s*=\s*["\']([^"\']+)["\']',
                        r'collection\s+named\s+["\']([^"\']+)["\']',
                        r'from\s+the\s+["\']?([a-zA-Z0-9_]+)["\']?\s+collection',
                        r'["\']([a-zA-Z0-9_]+)["\']\s+collection',
                        r'collection\s+["\']?([a-zA-Z0-9_]+)["\']?',
                    ]
                    for pattern in patterns:
                        match = re.search(pattern, content, re.IGNORECASE)
                        if match:
                            collection = match.group(1).strip('"\'')
                            # Validate it's a reasonable collection name (alphanumeric and underscores)
                            if collection and re.match(r'^[a-zA-Z0-9_]+$', collection):
                                return collection
            return None
        
        extracted_collection = extract_collection_from_query()
        
        # If the last message has tool calls, execute them
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            tool_calls = last_message.tool_calls
            tool_messages = []
            
            for tool_call in tool_calls:
                # Extract tool_call_id - it's critical for ToolMessage
                tool_call_id = None
                tool_name = None
                tool_args = None
                
                # Try different formats that LangChain/OpenAI might use
                if isinstance(tool_call, dict):
                    tool_call_id = tool_call.get("id") or tool_call.get("tool_call_id")
                    tool_name = tool_call.get("name")
                    tool_args = tool_call.get("args") or tool_call.get("arguments", {})
                    # Handle nested function format from OpenAI
                    if not tool_name and "function" in tool_call:
                        func_data = tool_call["function"]
                        if isinstance(func_data, dict):
                            tool_name = func_data.get("name")
                            if not tool_args and "arguments" in func_data:
                                try:
                                    tool_args = json.loads(func_data["arguments"])
                                except:
                                    tool_args = {}
                else:
                    # Object format
                    tool_call_id = getattr(tool_call, "id", None) or getattr(tool_call, "tool_call_id", None)
                    tool_name = getattr(tool_call, "name", None)
                    tool_args = getattr(tool_call, "args", None) or getattr(tool_call, "arguments", {})
                
                # Ensure we have required fields
                if not tool_call_id:
                    # Generate a fallback ID if missing (shouldn't happen normally)
                    tool_call_id = str(uuid.uuid4())
                
                if not tool_name:
                    continue  # Skip invalid tool calls
                
                if not tool_args:
                    tool_args = {}
                
                if tool_name in self.tool_map:
                    tool = self.tool_map[tool_name]
                    try:
                        # Call the tool with proper arguments
                        if tool_name == "list_collections":
                            result = tool.run({})
                        elif tool_name == "create_document":
                            # Ensure collection_name is a string and document is a dict
                            collection_name = str(tool_args.get("collection_name", "products"))
                            # If defaulted and we extracted a collection from query, use that
                            if collection_name == "products" and extracted_collection:
                                collection_name = extracted_collection
                            document = tool_args.get("document", {})
                            if not isinstance(document, dict):
                                document = {}
                            result = tool.run({"collection_name": collection_name, "document": document})
                        elif tool_name == "read_documents":
                            collection_name = str(tool_args.get("collection_name", "products"))
                            # If defaulted and we extracted a collection from query, use that
                            if collection_name == "products" and extracted_collection:
                                collection_name = extracted_collection
                            query = tool_args.get("query", {})
                            if not isinstance(query, dict):
                                query = {}
                            limit = int(tool_args.get("limit", 10))
                            sort = tool_args.get("sort")
                            if sort and isinstance(sort, dict):
                                result = tool.run({"collection_name": collection_name, "query": query, "limit": limit, "sort": sort})
                            else:
                                result = tool.run({"collection_name": collection_name, "query": query, "limit": limit})
                        elif tool_name == "update_documents":
                            collection_name = str(tool_args.get("collection_name", "products"))
                            # If defaulted and we extracted a collection from query, use that
                            if collection_name == "products" and extracted_collection:
                                collection_name = extracted_collection
                            query = tool_args.get("query", {})
                            if not isinstance(query, dict):
                                query = {}
                            update_data = tool_args.get("update_data", {})
                            if not isinstance(update_data, dict):
                                update_data = {}
                            update_many = bool(tool_args.get("update_many", False))
                            result = tool.run({"collection_name": collection_name, "query": query, "update_data": update_data, "update_many": update_many})
                        elif tool_name == "delete_documents":
                            collection_name = str(tool_args.get("collection_name", "products"))
                            # If defaulted and we extracted a collection from query, use that
                            if collection_name == "products" and extracted_collection:
                                collection_name = extracted_collection
                            query = tool_args.get("query", {})
                            if not isinstance(query, dict):
                                query = {}
                            delete_many = bool(tool_args.get("delete_many", False))
                            result = tool.run({"collection_name": collection_name, "query": query, "delete_many": delete_many})
                        elif tool_name == "count_documents":
                            collection_name = str(tool_args.get("collection_name", "products"))
                            # If defaulted and we extracted a collection from query, use that
                            if collection_name == "products" and extracted_collection:
                                collection_name = extracted_collection
                            query = tool_args.get("query", {})
                            if not isinstance(query, dict):
                                query = {}
                            result = tool.run({"collection_name": collection_name, "query": query})
                        else:
                            result = tool.run(tool_args)
                        
                        # Create ToolMessage with proper tool_call_id
                        tool_message = ToolMessage(
                            content=f"Tool {tool_name} result: {result}",
                            tool_call_id=tool_call_id,
                            name=tool_name
                        )
                        tool_messages.append(tool_message)
                    except Exception as e:
                        # Create error ToolMessage
                        tool_message = ToolMessage(
                            content=f"Tool {tool_name} error: {str(e)}",
                            tool_call_id=tool_call_id,
                            name=tool_name
                        )
                        tool_messages.append(tool_message)
                else:
                    # Tool not found - still need to create ToolMessage
                    tool_message = ToolMessage(
                        content=f"Tool {tool_name} not found",
                        tool_call_id=tool_call_id,
                        name=tool_name
                    )
                    tool_messages.append(tool_message)
            
            # Return list of ToolMessages (one per tool call)
            return {"messages": tool_messages}
        
        # If no tool calls, just return the message as is
        return {"messages": []}
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow with true ReAct pattern"""
        # Create the state graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)  # REASON and ACT
        workflow.add_node("tools", self._call_tools)  # Execute actions
        workflow.add_node("reflect", self._reflect_on_results)  # EVALUATE results
        
        # Flow: agent -> tools -> reflect -> (agent if not done, or generate final response)
        workflow.add_edge("agent", "tools")
        workflow.add_edge("tools", "reflect")
        
        # After reflection, decide: continue to agent or generate final response
        workflow.add_conditional_edges(
            "reflect",
            self._should_continue,
            {
                "continue": "agent",  # Goal not achieved, try again
                "end": "generate_response"  # Goal achieved or max iterations
            }
        )
        
        # Add final response generation node
        workflow.add_node("generate_response", self._generate_final_response)
        workflow.add_edge("generate_response", END)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        return workflow.compile()
    
    def _generate_final_response(self, state: AgentState) -> Dict[str, Any]:
        """Generate a natural, human-like final response"""
        messages = state["messages"]
        user_query = state.get("user_query", "")
        goal_achieved = state.get("goal_achieved", False)
        iterations = state.get("iterations", 0)
        
        # Extract actual results from tool executions
        tool_results_summary = []
        for msg in messages:
            if isinstance(msg, ToolMessage):
                content = msg.content
                tool_name = msg.name
                
                # Parse tool results more intelligently
                if "result:" in content:
                    result_text = content.split("result:", 1)[1].strip()
                    
                    # Format based on tool type
                    if tool_name == "read_documents":
                        # Try to extract document data
                        if "Found" in result_text and "document(s):" in result_text:
                            tool_results_summary.append(f"Data retrieved: {result_text}")
                        else:
                            tool_results_summary.append(f"Query result: {result_text}")
                    elif tool_name == "create_document":
                        tool_results_summary.append(f"Created: {result_text}")
                    elif tool_name == "update_documents":
                        tool_results_summary.append(f"Updated: {result_text}")
                    elif tool_name == "delete_documents":
                        tool_results_summary.append(f"Deleted: {result_text}")
                    elif tool_name == "count_documents":
                        tool_results_summary.append(f"Count: {result_text}")
                    elif tool_name == "list_collections":
                        tool_results_summary.append(f"Collections: {result_text}")
                    else:
                        tool_results_summary.append(result_text)
                else:
                    tool_results_summary.append(content)
        
        # Create a prompt for generating natural response
        status_context = "successfully completed" if goal_achieved else f"completed after {iterations} attempt(s), though there may have been some limitations"
        
        response_prompt = f"""You are a friendly and helpful database assistant. Based on the conversation, provide a natural, human-like response to the user.

Context:
- User asked: {user_query}
- Operation status: {status_context}
- Actual results from database operations:
{chr(10).join(tool_results_summary) if tool_results_summary else "No specific operations were performed."}

Guidelines:
- Be conversational, friendly, and natural - write as if talking to a colleague
- Don't mention "tools", "executions", "queries", or technical jargon
- Present results in a clear, readable format
- If showing data, format it nicely (tables, lists, bullet points)
- If the operation succeeded, confirm it naturally
- If there were limitations, explain them simply and suggest alternatives
- Focus on what the user asked for and deliver it clearly
- Be concise but complete

Generate your response now:"""
        
        system_msg = SystemMessage(content=response_prompt)
        user_msg = HumanMessage(content=user_query)
        
        final_response = self.llm.invoke([system_msg, user_msg])
        response_text = final_response.content if hasattr(final_response, 'content') else str(final_response)
        
        return {
            "messages": [AIMessage(content=response_text)]
        }
    
    def run(self, user_input: str) -> str:
        """Run the agent with user input"""
        try:
            # Create initial state with goal tracking
            initial_state = {
                "messages": [HumanMessage(content=user_input)],
                "user_query": user_input,
                "goal_achieved": False,
                "iterations": 0,
                "next": "agent"
            }
            
            # Run the graph
            result = self.graph.invoke(initial_state)
            
            # Extract the final response - should be natural and human-like
            messages = result["messages"]
            if messages:
                # Find the final generated response (from generate_response node)
                for msg in reversed(messages):
                    if isinstance(msg, AIMessage):
                        # Skip reflection messages and tool call messages
                        if hasattr(msg, 'tool_calls') and msg.tool_calls:
                            continue
                        content = msg.content if hasattr(msg, 'content') else str(msg)
                        if content and not content.startswith("[Reflection]"):
                            return content
                
                # Fallback: get last non-reflection AI message
                for msg in reversed(messages):
                    if isinstance(msg, AIMessage):
                        content = msg.content if hasattr(msg, 'content') else str(msg)
                        if content:
                            return content
            
            return "I apologize, but I wasn't able to generate a response. Please try again."
            
        except Exception as e:
            return f"I encountered an error while processing your request: {str(e)}. Please try rephrasing your query."
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names"""
        return [tool.name for tool in self.tools]

def create_react_agent() -> ReActAgent:
    """Create and return a ReAct agent instance"""
    return ReActAgent()

# Example usage
if __name__ == "__main__":
    # Create the agent
    agent = create_react_agent()
    
    # Test the agent
    test_queries = [
        "List all collections in the database",
        "Create a new product with name 'Laptop' and price 999.99 in products collection",
        "Read all products from the products collection",
        "Count how many products are in the products collection"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print(f"Response: {agent.run(query)}")
        print("-" * 50)
