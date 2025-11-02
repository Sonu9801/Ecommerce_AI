"""
FastAPI Application for MongoDB AI Agent
This module provides REST API endpoints to interact with the MongoDB AI Agent.
"""

import os
import asyncio
import re
import bcrypt
import uuid
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr
from contextlib import asynccontextmanager
from main import MongoDBAIAgent
from mongodb_tools import mongodb_conn
from dotenv import load_dotenv
from datetime import datetime
from seed_database import seed_database

# Load environment variables
load_dotenv()

# Global agent instance
agent_instance = None

# ----- Data models for REST endpoints -----
class ProductModel(BaseModel):
    id: str
    name: str
    price: float
    image: str
    category: str
    description: str
    rating: float
    reviews: int
    inStock: bool

class CartItemModel(BaseModel):
    productId: str
    quantity: int

class CartModel(BaseModel):
    userId: str
    items: list[CartItemModel]

class OrderItemModel(BaseModel):
    productId: str
    quantity: int

class OrderModel(BaseModel):
    id: str
    userId: str
    items: list[OrderItemModel]
    total: float
    status: str
    createdAt: str
    shippingAddress: str

# Authentication models
class SignupRequest(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password (minimum 6 characters)")
    name: str = Field(..., min_length=2, description="User full name")

class SigninRequest(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    createdAt: str

class AuthResponse(BaseModel):
    success: bool
    message: str
    user: Optional[UserResponse] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - startup and shutdown"""
    global agent_instance
    
    # Startup
    print("Starting MongoDB AI Agent API...")
    try:
        agent_instance = MongoDBAIAgent()
        if not agent_instance.initialize():
            raise Exception("Failed to initialize MongoDB AI Agent")
        print("MongoDB AI Agent API started successfully!")

        # Seed MongoDB with comprehensive data
        print("\n" + "="*60)
        print("Running database seeding script...")
        print("="*60)
        try:
            seed_database()
            print("Database seeding completed successfully!")
        except Exception as e:
            print(f"Warning: Database seeding encountered an error: {str(e)}")
            print("Falling back to minimal demo data...")
            _seed_demo_data()
        print("="*60 + "\n")
        
        yield
    except Exception as e:
        print(f"Failed to start MongoDB AI Agent API: {str(e)}")
        raise
    finally:
        # Shutdown
        print("Shutting down MongoDB AI Agent API...")
        try:
            mongodb_conn.close()
            print("MongoDB connection closed.")
        except:
            pass

# Create FastAPI app
app = FastAPI(
    title="MongoDB AI Agent API",
    description="REST API for MongoDB CRUD operations using AI Agent with ReAct and LangGraph",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
# For production, replace ["*"] with specific frontend URLs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development - restrict in production
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class QueryRequest(BaseModel):
    """Request model for MongoDB queries"""
    query: str = Field(..., description="Natural language query for MongoDB operations")
    collection_name: Optional[str] = Field(None, description="Optional collection name for context")

class QueryResponse(BaseModel):
    """Response model for MongoDB queries"""
    success: bool = Field(..., description="Whether the operation was successful")
    response: str = Field(..., description="Response from the AI agent")
    query: str = Field(..., description="The original query")
    timestamp: str = Field(..., description="Timestamp of the operation")

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Service status")
    mongodb_connected: bool = Field(..., description="MongoDB connection status")
    agent_initialized: bool = Field(..., description="Agent initialization status")

class CollectionsResponse(BaseModel):
    """Response model for collections list"""
    collections: list = Field(..., description="List of available collections")
    count: int = Field(..., description="Number of collections")

# Utility functions
def get_agent() -> MongoDBAIAgent:
    """Get the global agent instance"""
    if agent_instance is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    return agent_instance


# ---------- Seeding & Helpers ----------
def _seed_demo_data():
    """Insert demo data for products, carts, and orders if collections are empty."""
    db = mongodb_conn.db
    products_col = db["products"]
    carts_col = db["carts"]
    orders_col = db["orders"]

    # Seed products
    try:
        print("[SEED] Checking products collection...")
        demo_products = [
            {
                "_id": "1",
                "name": "Premium Wireless Headphones",
                "price": 299.99,
                "image": "/premium-wireless-headphones.png",
                "category": "Electronics",
                "description": "High-quality wireless headphones with noise cancellation and 30-hour battery life.",
                "rating": 4.8,
                "reviews": 324,
                "inStock": True,
            },
            {
                "_id": "2",
                "name": "Minimalist Watch",
                "price": 149.99,
                "image": "/minimalist-watch-design.jpg",
                "category": "Accessories",
                "description": "Elegant minimalist watch with sapphire crystal and leather strap.",
                "rating": 4.6,
                "reviews": 156,
                "inStock": True,
            },
            {
                "_id": "3",
                "name": "Organic Cotton T-Shirt",
                "price": 49.99,
                "image": "/organic-cotton-tshirt.png",
                "category": "Clothing",
                "description": "Sustainable organic cotton t-shirt, perfect for everyday wear.",
                "rating": 4.5,
                "reviews": 89,
                "inStock": True,
            },
            {
                "_id": "4",
                "name": "Stainless Steel Water Bottle",
                "price": 39.99,
                "image": "/stainless-steel-bottle.png",
                "category": "Lifestyle",
                "description": "Eco-friendly water bottle that keeps drinks cold for 24 hours.",
                "rating": 4.7,
                "reviews": 412,
                "inStock": True,
            },
            {
                "_id": "5",
                "name": "Leather Messenger Bag",
                "price": 199.99,
                "image": "/leather-messenger-bag.png",
                "category": "Accessories",
                "description": "Premium leather messenger bag with multiple compartments.",
                "rating": 4.9,
                "reviews": 267,
                "inStock": True,
            },
            {
                "_id": "6",
                "name": "Portable Charger",
                "price": 79.99,
                "image": "/portable-charger-lifestyle.png",
                "category": "Electronics",
                "description": "20000mAh portable charger with fast charging support.",
                "rating": 4.4,
                "reviews": 198,
                "inStock": True,
            },
            {
                "_id": "7",
                "name": "Bamboo Desk Organizer",
                "price": 59.99,
                "image": "/bamboo-desk-organizer.jpg",
                "category": "Home",
                "description": "Sustainable bamboo organizer for your workspace.",
                "rating": 4.6,
                "reviews": 145,
                "inStock": True,
            },
            {
                "_id": "8",
                "name": "Wireless Charging Pad",
                "price": 34.99,
                "image": "/wireless-charging-pad.png",
                "category": "Electronics",
                "description": "Fast wireless charging pad compatible with all Qi devices.",
                "rating": 4.5,
                "reviews": 223,
                "inStock": True,
            },
        ]
        # Idempotent upsert per product
        upserted = 0
        for prod in demo_products:
            res = products_col.update_one({"_id": prod["_id"]}, {"$set": prod}, upsert=True)
            upserted += int(res.upserted_id is not None)
        print(f"[SEED] Products upserted: {upserted}")
    except Exception as e:
        print(f"[SEED][ERROR] Seeding products failed: {e}")

    # Seed demo cart for a demo user if none exists
    try:
        print("[SEED] Ensuring demo cart...")
        carts_col.update_one(
            {
                "userId": "demo-user"
            }
            ,
            {
                "$setOnInsert": {
                    "userId": "demo-user",
                    "items": [
                        {"productId": "1", "quantity": 1},
                        {"productId": "4", "quantity": 2},
                    ],
                }
            },
            upsert=True,
        )
    except Exception as e:
        print(f"[SEED][ERROR] Seeding cart failed: {e}")

    # Seed a demo order if none exists
    try:
        print("[SEED] Ensuring demo order...")
        orders_col.update_one(
            {
                "_id": "ord_1001"
            }
            ,
            {
                "$setOnInsert": {
                    "_id": "ord_1001",
                    "userId": "demo-user",
                    "items": [
                        {"productId": "1", "quantity": 1},
                        {"productId": "2", "quantity": 1},
                    ],
                    "total": 299.99 + 149.99,
                    "status": "pending",
                    "createdAt": datetime.utcnow().isoformat(),
                    "shippingAddress": "123 Demo St, San Francisco, CA",
                }
            },
            upsert=True,
        )
    except Exception as e:
        print(f"[SEED][ERROR] Seeding order failed: {e}")

    try:
        print(
            f"[SEED] Counts => products: {products_col.count_documents({})}, carts: {carts_col.count_documents({})}, orders: {orders_col.count_documents({})}"
        )
    except Exception as e:
        print(f"[SEED][ERROR] Counting after seed failed: {e}")

# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "MongoDB AI Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Test MongoDB connection
        mongodb_conn.db.list_collection_names()
        mongodb_connected = True
    except:
        mongodb_connected = False
    
    return HealthResponse(
        status="healthy" if mongodb_connected and agent_instance else "unhealthy",
        mongodb_connected=mongodb_connected,
        agent_initialized=agent_instance is not None
    )

@app.get("/collections", response_model=CollectionsResponse)
async def list_collections():
    """List all collections in the database"""
    try:
        agent = get_agent()
        response = agent.run_single_query("List all collections in the database")
        
        # Extract collections from response
        if "Available collections:" in response:
            collections_str = response.split("Available collections:")[1].strip()
            collections = eval(collections_str) if collections_str.startswith('[') else []
        else:
            collections = []
        
        return CollectionsResponse(
            collections=collections,
            count=len(collections)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing collections: {str(e)}")


# ---------- New REST endpoints for frontend ----------

@app.get("/products", response_model=list[ProductModel])
async def get_products(
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search products by name or description"),
    limit: Optional[int] = Query(None, description="Limit number of results"),
    sort_by: Optional[str] = Query(None, description="Sort by: price_asc, price_desc, rating, newest")
):
    """Get all products with optional filtering, searching, and sorting"""
    try:
        col = mongodb_conn.db["products"]
        
        # Build query - ensure we only get valid products
        query = {
            "_id": {"$exists": True, "$ne": None},
            "name": {"$exists": True, "$ne": None, "$ne": ""}
        }
        
        # Category filter
        if category:
            query["category"] = category
        
        # Search filter (name or description)
        if search:
            # Combine search with base query using $and
            search_query = {
                "$or": [
                    {"name": {"$regex": search, "$options": "i"}},
                    {"description": {"$regex": search, "$options": "i"}}
                ]
            }
            query = {"$and": [query, search_query]}
        
        # Find documents
        cursor = col.find(query)
        
        # Apply sorting
        if sort_by == "price_asc":
            cursor = cursor.sort("price", 1)
        elif sort_by == "price_desc":
            cursor = cursor.sort("price", -1)
        elif sort_by == "rating":
            cursor = cursor.sort("rating", -1)
        elif sort_by == "newest":
            cursor = cursor.sort("_id", -1)
        
        # Apply limit
        if limit:
            cursor = cursor.limit(limit)
        
        docs = list(cursor)
        
        # Convert to ProductModel with validation - skip invalid products
        products: list[ProductModel] = []
        skipped_count = 0
        
        for d in docs:
            try:
                # Validate required fields
                product_id = d.get("_id")
                product_name = d.get("name")
                
                # Skip products with missing critical fields
                if not product_id or not product_name:
                    skipped_count += 1
                    print(f"[API][WARN] Skipping product with missing fields: _id={product_id}, name={product_name}")
                    continue
                
                # Convert to ProductModel with safe defaults
                product = ProductModel(
                    id=str(product_id),
                    name=str(product_name) if product_name else "Unnamed Product",
                    price=float(d.get("price", 0)) if d.get("price") is not None else 0.0,
                    image=str(d.get("image", "")) if d.get("image") else "",
                    category=str(d.get("category", "")) if d.get("category") else "Uncategorized",
                    description=str(d.get("description", "")) if d.get("description") else "",
                    rating=float(d.get("rating", 0)) if d.get("rating") is not None else 0.0,
                    reviews=int(d.get("reviews", 0)) if d.get("reviews") is not None else 0,
                    inStock=bool(d.get("inStock", True)) if d.get("inStock") is not None else True,
                )
                products.append(product)
            except (ValueError, TypeError) as e:
                skipped_count += 1
                print(f"[API][WARN] Skipping invalid product {d.get('_id', 'unknown')}: {str(e)}")
                continue
        
        if skipped_count > 0:
            print(f"[API][INFO] Skipped {skipped_count} invalid product(s) out of {len(docs)} total")
        
        return products
    except Exception as e:
        print(f"[API][ERROR] /products failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching products: {str(e)}")

@app.get("/products/categories", response_model=Dict[str, Any])
async def get_categories():
    """Get all unique product categories with counts"""
    try:
        col = mongodb_conn.db["products"]
        
        # Get distinct categories
        categories = col.distinct("category")
        
        # Get count per category
        category_counts = {}
        for category in categories:
            count = col.count_documents({"category": category})
            category_counts[category] = count
        
        return {
            "categories": sorted(categories),
            "counts": category_counts,
            "total": len(categories)
        }
    except Exception as e:
        print(f"[API][ERROR] /products/categories failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching categories: {str(e)}")

@app.get("/products/stats", response_model=Dict[str, Any])
async def get_products_stats():
    """Get statistics about products"""
    try:
        col = mongodb_conn.db["products"]
        
        total_products = col.count_documents({})
        in_stock = col.count_documents({"inStock": True})
        out_of_stock = col.count_documents({"inStock": False})
        
        # Get average price
        pipeline = [
            {"$group": {"_id": None, "avgPrice": {"$avg": "$price"}}}
        ]
        avg_price_result = list(col.aggregate(pipeline))
        avg_price = avg_price_result[0]["avgPrice"] if avg_price_result else 0
        
        # Get average rating
        pipeline = [
            {"$group": {"_id": None, "avgRating": {"$avg": "$rating"}}}
        ]
        avg_rating_result = list(col.aggregate(pipeline))
        avg_rating = avg_rating_result[0]["avgRating"] if avg_rating_result else 0
        
        return {
            "totalProducts": total_products,
            "inStock": in_stock,
            "outOfStock": out_of_stock,
            "averagePrice": round(avg_price, 2),
            "averageRating": round(avg_rating, 2)
        }
    except Exception as e:
        print(f"[API][ERROR] /products/stats failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching product stats: {str(e)}")


@app.get("/products/{product_id}", response_model=ProductModel)
async def get_product(product_id: str):
    try:
        col = mongodb_conn.db["products"]
        d = col.find_one({"_id": product_id})
        if not d:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Validate required fields
        if not d.get("name"):
            raise HTTPException(status_code=500, detail="Product data is invalid: missing name field")
        
        return ProductModel(
            id=str(d.get("_id")),
            name=str(d.get("name", "Unnamed Product")),
            price=float(d.get("price", 0)) if d.get("price") is not None else 0.0,
            image=str(d.get("image", "")) if d.get("image") else "",
            category=str(d.get("category", "")) if d.get("category") else "Uncategorized",
            description=str(d.get("description", "")) if d.get("description") else "",
            rating=float(d.get("rating", 0)) if d.get("rating") is not None else 0.0,
            reviews=int(d.get("reviews", 0)) if d.get("reviews") is not None else 0,
            inStock=bool(d.get("inStock", True)) if d.get("inStock") is not None else True,
        )
    except HTTPException:
        raise
    except ValueError as e:
        print(f"[API][ERROR] /products/{product_id} validation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Invalid product data: {str(e)}")
    except Exception as e:
        print(f"[API][ERROR] /products/{product_id} failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching product: {str(e)}")


@app.get("/cart", response_model=CartModel)
async def get_cart(userId: str = Query(..., description="User ID")):
    try:
        col = mongodb_conn.db["carts"]
        cart = col.find_one({"userId": userId})
        if not cart:
            # return empty cart if none
            return CartModel(userId=userId, items=[])
        items = [CartItemModel(productId=item["productId"], quantity=int(item["quantity"])) for item in cart.get("items", [])]
        return CartModel(userId=userId, items=items)
    except Exception as e:
        print(f"[API][ERROR] /cart failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching cart: {str(e)}")


@app.get("/orders", response_model=list[OrderModel])
async def get_orders(userId: str = Query(..., description="User ID")):
    try:
        col = mongodb_conn.db["orders"]
        docs = list(col.find({"userId": userId}))
        orders: list[OrderModel] = []
        for d in docs:
            orders.append(
                OrderModel(
                    id=str(d.get("_id")),
                    userId=d.get("userId"),
                    items=[OrderItemModel(productId=i["productId"], quantity=int(i["quantity"])) for i in d.get("items", [])],
                    total=float(d.get("total", 0)),
                    status=str(d.get("status", "pending")),
                    createdAt=str(d.get("createdAt")),
                    shippingAddress=d.get("shippingAddress", ""),
                )
            )
        return orders
    except Exception as e:
        print(f"[API][ERROR] /orders failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching orders: {str(e)}")


@app.get("/orders/{order_id}", response_model=OrderModel)
async def get_order(order_id: str):
    try:
        col = mongodb_conn.db["orders"]
        d = col.find_one({"_id": order_id})
        if not d:
            raise HTTPException(status_code=404, detail="Order not found")
        return OrderModel(
            id=str(d.get("_id")),
            userId=d.get("userId"),
            items=[OrderItemModel(productId=i["productId"], quantity=int(i["quantity"])) for i in d.get("items", [])],
            total=float(d.get("total", 0)),
            status=str(d.get("status", "pending")),
            createdAt=str(d.get("createdAt")),
            shippingAddress=d.get("shippingAddress", ""),
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API][ERROR] /orders/{order_id} failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching order: {str(e)}")


@app.post("/seed", response_model=dict)
async def trigger_seed():
    """Manual endpoint to trigger seeding and return collection counts."""
    try:
        _seed_demo_data()
        db = mongodb_conn.db
        return {
            "products": db["products"].count_documents({}),
            "carts": db["carts"].count_documents({}),
            "orders": db["orders"].count_documents({}),
            "users": db["users"].count_documents({}),
        }
    except Exception as e:
        print(f"[API][ERROR] /seed failed: {e}")
        raise HTTPException(status_code=500, detail=f"Seeding failed: {str(e)}")

# ---------- Authentication Endpoints ----------

@app.post("/signup", response_model=AuthResponse)
async def signup(request: SignupRequest):
    """Create a new user account"""
    try:
        users_col = mongodb_conn.db["users"]
        
        # Check if user already exists
        existing_user = users_col.find_one({"email": request.email})
        if existing_user:
            raise HTTPException(status_code=400, detail="User with this email already exists")
        
        # Hash the password
        hashed_password = bcrypt.hashpw(request.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Generate user ID
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        
        # Create new user document
        new_user = {
            "_id": user_id,
            "email": request.email,
            "password": hashed_password,
            "name": request.name,
            "createdAt": datetime.utcnow().isoformat(),
            "isActive": True
        }
        
        # Insert user into database
        users_col.insert_one(new_user)
        
        # Create empty cart for new user
        carts_col = mongodb_conn.db["carts"]
        carts_col.insert_one({
            "_id": f"cart_{uuid.uuid4().hex[:8]}",
            "userId": user_id,
            "items": [],
            "updatedAt": datetime.utcnow().isoformat()
        })
        
        return AuthResponse(
            success=True,
            message="User created successfully",
            user=UserResponse(
                id=user_id,
                email=request.email,
                name=request.name,
                createdAt=new_user["createdAt"]
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API][ERROR] /signup failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@app.post("/signin", response_model=AuthResponse)
async def signin(request: SigninRequest):
    """Authenticate user and return user information"""
    try:
        users_col = mongodb_conn.db["users"]
        
        # Find user by email
        user = users_col.find_one({"email": request.email})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Check if user is active
        if not user.get("isActive", True):
            raise HTTPException(status_code=403, detail="User account is inactive")
        
        # Verify password
        stored_password = user.get("password", "")
        if isinstance(stored_password, str):
            # Password is already hashed (string format)
            if not bcrypt.checkpw(request.password.encode('utf-8'), stored_password.encode('utf-8')):
                raise HTTPException(status_code=401, detail="Invalid email or password")
        else:
            raise HTTPException(status_code=500, detail="Password format error")
        
        return AuthResponse(
            success=True,
            message="Sign in successful",
            user=UserResponse(
                id=str(user.get("_id")),
                email=user.get("email"),
                name=user.get("name", ""),
                createdAt=user.get("createdAt", datetime.utcnow().isoformat())
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API][ERROR] /signin failed: {e}")
        raise HTTPException(status_code=500, detail=f"Error signing in: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    """Execute a natural language query on MongoDB"""
    try:
        agent = get_agent()
        
        # Enhance query with collection context if provided
        enhanced_query = request.query
        if request.collection_name:
            # Add explicit collection context to guide the agent
            query_lower = request.query.lower()
            
            # Check for delete operations
            if any(word in query_lower for word in ['delete', 'remove', 'drop', 'clear']):
                # Check if it's a "delete last N" or "delete N last" operation
                # Match patterns like "last 3", "3 last", "recent 5", "5 recent", etc.
                # Try both patterns to catch either order
                last_pattern1 = re.search(r'(last|recent|newest)\s+(\d+)', query_lower)
                last_pattern2 = re.search(r'(\d+)\s+(last|recent|newest)', query_lower)
                if last_pattern1:
                    num = last_pattern1.group(2)
                elif last_pattern2:
                    num = last_pattern2.group(1)
                else:
                    num = None
                
                if num:
                    # Make it very explicit for "delete last N" operations
                    enhanced_query = f"""Delete the last {num} documents from the "{request.collection_name}" collection.

Step 1: Use read_documents with collection_name="{request.collection_name}", sort={{"_id": -1}}, limit={num} to get the {num} most recently inserted documents.
Step 2: Extract the _id values from the returned documents (they will be strings).
Step 3: Use delete_documents with collection_name="{request.collection_name}", query={{"_id": {{"$in": [list of _id strings from step 2]}}}}, delete_many=true to delete those documents.
Original request: {request.query}"""
                else:
                    # Make it explicit to use delete_documents tool
                    enhanced_query = f"""Delete documents from the collection named "{request.collection_name}" using the delete_documents tool.
Collection: {request.collection_name}
Action: {request.query}
Use delete_many=true if deleting multiple documents."""
            # Check for read/find operations
            elif any(word in query_lower for word in ['find', 'get', 'read', 'show', 'list', 'all', 'values', 'data', 'documents']):
                # Make it very explicit: use read_documents tool with the specific collection_name
                enhanced_query = f"""Read documents from the collection named "{request.collection_name}". 
Query parameters: collection_name="{request.collection_name}", query={{}}, limit=100
Original request: {request.query}"""
            # Check for update operations
            elif any(word in query_lower for word in ['update', 'modify', 'change', 'edit', 'set']):
                enhanced_query = f"""{request.query} (Use the '{request.collection_name}' collection with update_documents tool)"""
            # Check for create operations
            elif any(word in query_lower for word in ['create', 'add', 'insert', 'new']):
                enhanced_query = f"""{request.query} (Use the '{request.collection_name}' collection with create_document tool)"""
            else:
                enhanced_query = f"{request.query} (Use the '{request.collection_name}' collection)"
        
        # Execute the query
        response = agent.run_single_query(enhanced_query)
        
        return QueryResponse(
            success=True,
            response=response,
            query=request.query,
            timestamp=str(asyncio.get_event_loop().time())
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error executing query: {str(e)}")

@app.post("/query/async", response_model=Dict[str, str])
async def execute_query_async(request: QueryRequest, background_tasks: BackgroundTasks):
    """Execute a query asynchronously (for long-running operations)"""
    try:
        agent = get_agent()
        
        # Add the query to background tasks
        def run_query():
            return agent.run_single_query(request.query)
        
        background_tasks.add_task(run_query)
        
        return {
            "message": "Query submitted for background processing",
            "query": request.query,
            "status": "processing"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting query: {str(e)}")

@app.get("/tools")
async def list_available_tools():
    """List all available tools for the AI agent"""
    try:
        agent = get_agent()
        tools = agent.get_available_tools()
        
        return {
            "tools": tools,
            "count": len(tools),
            "descriptions": {
                "create_document": "Create a new document in a collection",
                "read_documents": "Read documents from a collection with optional filtering",
                "update_documents": "Update documents in a collection",
                "delete_documents": "Delete documents from a collection",
                "list_collections": "List all collections in the database",
                "count_documents": "Count documents in a collection"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing tools: {str(e)}")

@app.get("/examples")
async def get_example_queries():
    """Get example queries for the AI agent"""
    return {
        "examples": {
            "list_operations": [
                "List all collections in the database",
                "Show me all products from the products collection",
                "Count how many users are in the users collection"
            ],
            "create_operations": [
                "Create a new product with name 'iPhone' and price 999 in products collection",
                "Add a user with name 'John Doe' and email 'john@example.com' to users collection"
            ],
            "update_operations": [
                "Update product with name 'iPhone' to have price 1099",
                "Change user email from 'john@example.com' to 'john.doe@example.com'"
            ],
            "delete_operations": [
                "Delete product with name 'iPhone'",
                "Remove all users with age less than 18"
            ]
        }
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "Endpoint not found", "detail": str(exc)}
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
