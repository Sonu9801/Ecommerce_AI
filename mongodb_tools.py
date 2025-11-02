"""
MongoDB CRUD Tools for LangChain
This module provides tools for performing CRUD operations on MongoDB using LangChain tools.
"""

import os
from typing import Dict, List, Any, Optional
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import PyMongoError
from bson import ObjectId
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class MongoDBConnection:
    """MongoDB connection manager"""
    
    def __init__(self):
        self.client = None
        self.db = None
        self._connect()
    
    def _connect(self):
        """Establish connection to MongoDB"""
        try:
            mongodb_uri = os.getenv("MONGODB_URI")
            mongodb_name = os.getenv("MONGODB_NAME")
            
            if not mongodb_uri or not mongodb_name:
                raise ValueError("MONGODB_URI and MONGODB_NAME must be set in environment variables")
            
            self.client = MongoClient(mongodb_uri)
            self.db = self.client[mongodb_name]
            print(f"Connected to MongoDB database: {mongodb_name}")
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            raise
    
    def get_collection(self, collection_name: str) -> Collection:
        """Get a collection from the database"""
        return self.db[collection_name]
    
    def close(self):
        """Close the MongoDB connection"""
        if self.client:
            self.client.close()

# Global MongoDB connection
mongodb_conn = MongoDBConnection()

class CreateDocumentInput(BaseModel):
    """Input for creating a document"""
    collection_name: str = Field(description="Name of the MongoDB collection")
    document: Dict[str, Any] = Field(description="Document to insert")

class CreateDocumentTool(BaseTool):
    """Tool for creating documents in MongoDB"""
    name = "create_document"
    description = "Create a new document in a MongoDB collection"
    args_schema = CreateDocumentInput
    
    def _run(self, collection_name: str, document: Dict[str, Any]) -> str:
        """Create a document in MongoDB"""
        try:
            collection = mongodb_conn.get_collection(collection_name)
            result = collection.insert_one(document)
            return f"Document created successfully with ID: {result.inserted_id}"
        except PyMongoError as e:
            return f"Error creating document: {str(e)}"
        except Exception as e:
            return f"Unexpected error: {str(e)}"

class ReadDocumentInput(BaseModel):
    """Input for reading documents"""
    collection_name: str = Field(description="Name of the MongoDB collection")
    query: Optional[Dict[str, Any]] = Field(default={}, description="Query to filter documents")
    limit: Optional[int] = Field(default=10, description="Maximum number of documents to return")
    sort: Optional[Dict[str, int]] = Field(default=None, description="Sort specification, e.g. {'_id': -1} for descending by _id, {'_id': 1} for ascending")

class ReadDocumentTool(BaseTool):
    """Tool for reading documents from MongoDB"""
    name = "read_documents"
    description = "Read documents from a MongoDB collection with optional filtering"
    args_schema = ReadDocumentInput
    
    def _run(self, collection_name: str, query: Dict[str, Any] = {}, limit: int = 10, sort: Optional[Dict[str, int]] = None) -> str:
        """Read documents from MongoDB"""
        try:
            collection = mongodb_conn.get_collection(collection_name)
            cursor = collection.find(query)
            
            # Apply sorting if specified
            if sort:
                cursor = cursor.sort(list(sort.items()))
            
            documents = list(cursor.limit(limit))
            
            if not documents:
                return "No documents found matching the query"
            
            # Convert ObjectId to string for JSON serialization
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
            
            return f"Found {len(documents)} document(s): {documents}"
        except PyMongoError as e:
            return f"Error reading documents: {str(e)}"
        except Exception as e:
            return f"Unexpected error: {str(e)}"

class UpdateDocumentInput(BaseModel):
    """Input for updating documents"""
    collection_name: str = Field(description="Name of the MongoDB collection")
    query: Dict[str, Any] = Field(description="Query to find documents to update")
    update_data: Dict[str, Any] = Field(description="Data to update")
    update_many: bool = Field(default=False, description="Whether to update multiple documents")

class UpdateDocumentTool(BaseTool):
    """Tool for updating documents in MongoDB"""
    name = "update_documents"
    description = "Update documents in a MongoDB collection"
    args_schema = UpdateDocumentInput
    
    def _run(self, collection_name: str, query: Dict[str, Any], update_data: Dict[str, Any], update_many: bool = False) -> str:
        """Update documents in MongoDB"""
        try:
            collection = mongodb_conn.get_collection(collection_name)
            
            if update_many:
                result = collection.update_many(query, {"$set": update_data})
                return f"Updated {result.modified_count} document(s)"
            else:
                result = collection.update_one(query, {"$set": update_data})
                if result.matched_count == 0:
                    return "No documents found matching the query"
                return f"Updated {result.modified_count} document(s)"
        except PyMongoError as e:
            return f"Error updating documents: {str(e)}"
        except Exception as e:
            return f"Unexpected error: {str(e)}"

class DeleteDocumentInput(BaseModel):
    """Input for deleting documents"""
    collection_name: str = Field(description="Name of the MongoDB collection")
    query: Dict[str, Any] = Field(description="Query to find documents to delete")
    delete_many: bool = Field(default=False, description="Whether to delete multiple documents")

class DeleteDocumentTool(BaseTool):
    """Tool for deleting documents from MongoDB"""
    name = "delete_documents"
    description = "Delete documents from a MongoDB collection"
    args_schema = DeleteDocumentInput
    
    def _run(self, collection_name: str, query: Dict[str, Any], delete_many: bool = False) -> str:
        """Delete documents from MongoDB"""
        try:
            collection = mongodb_conn.get_collection(collection_name)
            
            # Handle _id conversion for $in queries - convert string IDs to ObjectId if needed
            processed_query = query.copy()
            if "_id" in processed_query:
                _id_condition = processed_query["_id"]
                
                # If using $in operator with a list of IDs
                if isinstance(_id_condition, dict) and "$in" in _id_condition:
                    id_list = _id_condition["$in"]
                    converted_ids = []
                    
                    for id_val in id_list:
                        # Try to convert string to ObjectId if it's a valid ObjectId string
                        if isinstance(id_val, str):
                            try:
                                # Check if it's a valid ObjectId format (24 hex characters)
                                if len(id_val) == 24:
                                    # Try to convert to ObjectId
                                    converted_ids.append(ObjectId(id_val))
                                else:
                                    # Keep as string (might be a string ID like "1", "2", etc.)
                                    converted_ids.append(id_val)
                            except Exception:
                                # If conversion fails, keep as string
                                converted_ids.append(id_val)
                        else:
                            # Already an ObjectId or other type
                            converted_ids.append(id_val)
                    
                    processed_query["_id"] = {"$in": converted_ids}
                
                # If single _id value (string), try to convert to ObjectId
                elif isinstance(_id_condition, str):
                    try:
                        if len(_id_condition) == 24:
                            processed_query["_id"] = ObjectId(_id_condition)
                        else:
                            # Keep as string
                            processed_query["_id"] = _id_condition
                    except Exception:
                        processed_query["_id"] = _id_condition
            
            # Log the query for debugging
            print(f"[DELETE] Collection: {collection_name}, Query: {processed_query}, Delete many: {delete_many}")
            
            if delete_many:
                result = collection.delete_many(processed_query)
                deleted_count = result.deleted_count
                print(f"[DELETE] Result: Deleted {deleted_count} document(s)")
                
                # If no documents were deleted, provide more context
                if deleted_count == 0:
                    # Check how many documents match the query
                    matching_count = collection.count_documents(processed_query)
                    return f"No documents found matching the query. Query: {processed_query}. Documents matching query: {matching_count}. Note: If using _id with $in, ensure IDs match exactly (check ObjectId vs string format)."
                
                return f"Deleted {deleted_count} document(s)"
            else:
                result = collection.delete_one(processed_query)
                deleted_count = result.deleted_count
                print(f"[DELETE] Result: Deleted {deleted_count} document(s)")
                
                if deleted_count == 0:
                    # Check how many documents match the query
                    matching_count = collection.count_documents(processed_query)
                    return f"No documents found matching the query. Query: {processed_query}. Documents matching query: {matching_count}. Note: If using _id, ensure ID format matches (ObjectId vs string)."
                
                return f"Deleted {deleted_count} document(s)"
        except PyMongoError as e:
            error_msg = f"Error deleting documents: {str(e)}"
            print(f"[DELETE] Error: {error_msg}")
            return error_msg
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"[DELETE] Unexpected error: {error_msg}")
            return error_msg

class ListCollectionsInput(BaseModel):
    """Input for listing collections"""
    pass

class ListCollectionsTool(BaseTool):
    """Tool for listing all collections in the database"""
    name = "list_collections"
    description = "List all collections in the MongoDB database"
    args_schema = ListCollectionsInput
    
    def _run(self) -> str:
        """List all collections in the database"""
        try:
            collections = mongodb_conn.db.list_collection_names()
            if not collections:
                return "No collections found in the database"
            return f"Available collections: {collections}"
        except PyMongoError as e:
            return f"Error listing collections: {str(e)}"
        except Exception as e:
            return f"Unexpected error: {str(e)}"

class CountDocumentsInput(BaseModel):
    """Input for counting documents"""
    collection_name: str = Field(description="Name of the MongoDB collection")
    query: Optional[Dict[str, Any]] = Field(default={}, description="Query to filter documents")

class CountDocumentsTool(BaseTool):
    """Tool for counting documents in a collection"""
    name = "count_documents"
    description = "Count documents in a MongoDB collection with optional filtering"
    args_schema = CountDocumentsInput
    
    def _run(self, collection_name: str, query: Dict[str, Any] = {}) -> str:
        """Count documents in MongoDB"""
        try:
            collection = mongodb_conn.get_collection(collection_name)
            count = collection.count_documents(query)
            return f"Found {count} document(s) in collection '{collection_name}'"
        except PyMongoError as e:
            return f"Error counting documents: {str(e)}"
        except Exception as e:
            return f"Unexpected error: {str(e)}"

# List of all available tools
MONGODB_TOOLS = [
    CreateDocumentTool(),
    ReadDocumentTool(),
    UpdateDocumentTool(),
    DeleteDocumentTool(),
    ListCollectionsTool(),
    CountDocumentsTool()
]

def get_mongodb_tools():
    """Get all MongoDB tools"""
    return MONGODB_TOOLS
