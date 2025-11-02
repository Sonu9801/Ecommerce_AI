"""
MongoDB Database Seeding Script
Creates collections and populates them with dummy data for:
- Products (organized by category)
- Carts
- Orders
- Users
"""

import os
from datetime import datetime, timedelta
import bcrypt
from mongodb_tools import mongodb_conn
from dotenv import load_dotenv

load_dotenv()

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def seed_database():
    """Seed the database with dummy data"""
    db = mongodb_conn.db
    
    print("=" * 60)
    print("Starting Database Seeding...")
    print("=" * 60)
    
    # ========== USERS COLLECTION ==========
    print("\n[1/4] Seeding Users Collection...")
    users_col = db["users"]
    
    users = [
        {
            "_id": "user_1",
            "email": "john.doe@example.com",
            "password": hash_password("password123"),
            "name": "John Doe",
            "createdAt": datetime.utcnow().isoformat(),
            "isActive": True
        },
        {
            "_id": "user_2",
            "email": "jane.smith@example.com",
            "password": hash_password("password123"),
            "name": "Jane Smith",
            "createdAt": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            "isActive": True
        },
        {
            "_id": "user_3",
            "email": "bob.wilson@example.com",
            "password": hash_password("password123"),
            "name": "Bob Wilson",
            "createdAt": (datetime.utcnow() - timedelta(days=60)).isoformat(),
            "isActive": True
        },
        {
            "_id": "user_4",
            "email": "alice.brown@example.com",
            "password": hash_password("password123"),
            "name": "Alice Brown",
            "createdAt": (datetime.utcnow() - timedelta(days=15)).isoformat(),
            "isActive": True
        },
        {
            "_id": "demo-user",
            "email": "demo@example.com",
            "password": hash_password("demo123"),
            "name": "Demo User",
            "createdAt": datetime.utcnow().isoformat(),
            "isActive": True
        }
    ]
    
    users_upserted = 0
    for user in users:
        res = users_col.update_one({"_id": user["_id"]}, {"$set": user}, upsert=True)
        if res.upserted_id:
            users_upserted += 1
    
    print(f"  ✓ Users upserted: {users_upserted}/{len(users)}")
    
    # ========== PRODUCTS COLLECTION (by category) ==========
    print("\n[2/4] Seeding Products Collection...")
    products_col = db["products"]
    
    products = [
        # Electronics Category
        {
            "_id": "prod_1",
            "name": "Premium Wireless Headphones",
            "price": 299.99,
            "image": "/premium-wireless-headphones.png",
            "category": "Electronics",
            "description": "High-quality wireless headphones with noise cancellation and 30-hour battery life. Perfect for music lovers and professionals.",
            "rating": 4.8,
            "reviews": 324,
            "inStock": True,
            "stock": 50,
            "brand": "AudioTech"
        },
        {
            "_id": "prod_2",
            "name": "Smartphone Pro Max",
            "price": 999.99,
            "image": "/placeholder.jpg",
            "category": "Electronics",
            "description": "Latest flagship smartphone with advanced camera system, 5G connectivity, and all-day battery life.",
            "rating": 4.7,
            "reviews": 892,
            "inStock": True,
            "stock": 30,
            "brand": "TechBrand"
        },
        {
            "_id": "prod_3",
            "name": "Portable Charger 20000mAh",
            "price": 79.99,
            "image": "/portable-charger-lifestyle.png",
            "category": "Electronics",
            "description": "20000mAh portable charger with fast charging support for all devices. Compact and reliable.",
            "rating": 4.4,
            "reviews": 198,
            "inStock": True,
            "stock": 75,
            "brand": "PowerUp"
        },
        {
            "_id": "prod_4",
            "name": "Wireless Charging Pad",
            "price": 34.99,
            "image": "/wireless-charging-pad.png",
            "category": "Electronics",
            "description": "Fast wireless charging pad compatible with all Qi devices. Sleek design with LED indicator.",
            "rating": 4.5,
            "reviews": 223,
            "inStock": True,
            "stock": 100,
            "brand": "ChargeTech"
        },
        {
            "_id": "prod_5",
            "name": "Gaming Keyboard RGB",
            "price": 129.99,
            "image": "/placeholder.jpg",
            "category": "Electronics",
            "description": "Mechanical gaming keyboard with RGB backlighting, customizable keys, and anti-ghosting technology.",
            "rating": 4.6,
            "reviews": 156,
            "inStock": True,
            "stock": 45,
            "brand": "GameGear"
        },
        
        # Accessories Category
        {
            "_id": "prod_6",
            "name": "Minimalist Watch",
            "price": 149.99,
            "image": "/minimalist-watch-design.jpg",
            "category": "Accessories",
            "description": "Elegant minimalist watch with sapphire crystal and genuine leather strap. Water-resistant to 50m.",
            "rating": 4.6,
            "reviews": 156,
            "inStock": True,
            "stock": 60,
            "brand": "TimeCraft"
        },
        {
            "_id": "prod_7",
            "name": "Leather Messenger Bag",
            "price": 199.99,
            "image": "/leather-messenger-bag.png",
            "category": "Accessories",
            "description": "Premium leather messenger bag with multiple compartments, laptop sleeve, and adjustable strap.",
            "rating": 4.9,
            "reviews": 267,
            "inStock": True,
            "stock": 35,
            "brand": "LeatherWorks"
        },
        {
            "_id": "prod_8",
            "name": "Sunglasses Classic Aviator",
            "price": 89.99,
            "image": "/placeholder.jpg",
            "category": "Accessories",
            "description": "Classic aviator sunglasses with UV400 protection, polarized lenses, and lightweight frame.",
            "rating": 4.5,
            "reviews": 189,
            "inStock": True,
            "stock": 80,
            "brand": "ShadePro"
        },
        {
            "_id": "prod_9",
            "name": "Leather Wallet RFID Blocking",
            "price": 49.99,
            "image": "/placeholder.jpg",
            "category": "Accessories",
            "description": "Slim leather wallet with RFID blocking technology, multiple card slots, and cash compartment.",
            "rating": 4.7,
            "reviews": 312,
            "inStock": True,
            "stock": 120,
            "brand": "SecureWallet"
        },
        
        # Clothing Category
        {
            "_id": "prod_10",
            "name": "Organic Cotton T-Shirt",
            "price": 49.99,
            "image": "/organic-cotton-tshirt.png",
            "category": "Clothing",
            "description": "Sustainable organic cotton t-shirt, perfect for everyday wear. Soft, breathable, and eco-friendly.",
            "rating": 4.5,
            "reviews": 89,
            "inStock": True,
            "stock": 200,
            "brand": "EcoWear"
        },
        {
            "_id": "prod_11",
            "name": "Denim Jacket Classic",
            "price": 129.99,
            "image": "/placeholder.jpg",
            "category": "Clothing",
            "description": "Classic denim jacket with vintage wash, button-up front, and comfortable fit. Timeless style.",
            "rating": 4.6,
            "reviews": 234,
            "inStock": True,
            "stock": 55,
            "brand": "DenimCo"
        },
        {
            "_id": "prod_12",
            "name": "Athletic Running Shoes",
            "price": 119.99,
            "image": "/placeholder.jpg",
            "category": "Clothing",
            "description": "Lightweight running shoes with breathable mesh, cushioned sole, and excellent arch support.",
            "rating": 4.8,
            "reviews": 445,
            "inStock": True,
            "stock": 90,
            "brand": "RunFast"
        },
        {
            "_id": "prod_13",
            "name": "Wool Sweater Premium",
            "price": 149.99,
            "image": "/placeholder.jpg",
            "category": "Clothing",
            "description": "Premium wool sweater with soft texture, comfortable fit, and classic design. Perfect for cool weather.",
            "rating": 4.7,
            "reviews": 178,
            "inStock": True,
            "stock": 40,
            "brand": "WoolWorks"
        },
        
        # Lifestyle Category
        {
            "_id": "prod_14",
            "name": "Stainless Steel Water Bottle",
            "price": 39.99,
            "image": "/stainless-steel-bottle.png",
            "category": "Lifestyle",
            "description": "Eco-friendly water bottle that keeps drinks cold for 24 hours or hot for 12 hours. Leak-proof design.",
            "rating": 4.7,
            "reviews": 412,
            "inStock": True,
            "stock": 150,
            "brand": "HydroLife"
        },
        {
            "_id": "prod_15",
            "name": "Yoga Mat Premium",
            "price": 59.99,
            "image": "/placeholder.jpg",
            "category": "Lifestyle",
            "description": "Non-slip yoga mat with extra cushioning, eco-friendly materials, and carrying strap included.",
            "rating": 4.6,
            "reviews": 267,
            "inStock": True,
            "stock": 85,
            "brand": "ZenFit"
        },
        {
            "_id": "prod_16",
            "name": "Essential Oil Diffuser",
            "price": 44.99,
            "image": "/placeholder.jpg",
            "category": "Lifestyle",
            "description": "Ultrasonic essential oil diffuser with LED lighting, automatic shut-off, and whisper-quiet operation.",
            "rating": 4.5,
            "reviews": 334,
            "inStock": True,
            "stock": 110,
            "brand": "Aromatherapy"
        },
        
        # Home Category
        {
            "_id": "prod_17",
            "name": "Bamboo Desk Organizer",
            "price": 59.99,
            "image": "/bamboo-desk-organizer.jpg",
            "category": "Home",
            "description": "Sustainable bamboo organizer for your workspace with multiple compartments for pens, papers, and accessories.",
            "rating": 4.6,
            "reviews": 145,
            "inStock": True,
            "stock": 70,
            "brand": "OrganizeMe"
        },
        {
            "_id": "prod_18",
            "name": "Smart LED Light Strip",
            "price": 49.99,
            "image": "/placeholder.jpg",
            "category": "Home",
            "description": "RGB LED light strip with smartphone app control, music sync, and customizable colors.",
            "rating": 4.4,
            "reviews": 278,
            "inStock": True,
            "stock": 95,
            "brand": "LightTech"
        },
        {
            "_id": "prod_19",
            "name": "Ceramic Coffee Mug Set",
            "price": 34.99,
            "image": "/placeholder.jpg",
            "category": "Home",
            "description": "Set of 4 ceramic coffee mugs with ergonomic handles, dishwasher safe, and elegant design.",
            "rating": 4.7,
            "reviews": 423,
            "inStock": True,
            "stock": 180,
            "brand": "HomeStyle"
        },
        {
            "_id": "prod_20",
            "name": "Memory Foam Pillow",
            "price": 79.99,
            "image": "/placeholder.jpg",
            "category": "Home",
            "description": "Contoured memory foam pillow for better sleep, supports neck and spine alignment.",
            "rating": 4.8,
            "reviews": 567,
            "inStock": True,
            "stock": 125,
            "brand": "SleepWell"
        }
    ]
    
    products_upserted = 0
    for prod in products:
        res = products_col.update_one({"_id": prod["_id"]}, {"$set": prod}, upsert=True)
        if res.upserted_id:
            products_upserted += 1
    
    print(f"  ✓ Products upserted: {products_upserted}/{len(products)}")
    print(f"    - Electronics: {sum(1 for p in products if p['category'] == 'Electronics')}")
    print(f"    - Accessories: {sum(1 for p in products if p['category'] == 'Accessories')}")
    print(f"    - Clothing: {sum(1 for p in products if p['category'] == 'Clothing')}")
    print(f"    - Lifestyle: {sum(1 for p in products if p['category'] == 'Lifestyle')}")
    print(f"    - Home: {sum(1 for p in products if p['category'] == 'Home')}")
    
    # ========== CARTS COLLECTION ==========
    print("\n[3/4] Seeding Carts Collection...")
    carts_col = db["carts"]
    
    carts = [
        {
            "_id": "cart_1",
            "userId": "user_1",
            "items": [
                {"productId": "prod_1", "quantity": 1},
                {"productId": "prod_14", "quantity": 2},
                {"productId": "prod_7", "quantity": 1}
            ],
            "updatedAt": datetime.utcnow().isoformat()
        },
        {
            "_id": "cart_2",
            "userId": "user_2",
            "items": [
                {"productId": "prod_2", "quantity": 1},
                {"productId": "prod_6", "quantity": 1}
            ],
            "updatedAt": (datetime.utcnow() - timedelta(days=1)).isoformat()
        },
        {
            "_id": "cart_3",
            "userId": "user_3",
            "items": [
                {"productId": "prod_10", "quantity": 3},
                {"productId": "prod_11", "quantity": 1},
                {"productId": "prod_12", "quantity": 1},
                {"productId": "prod_17", "quantity": 1}
            ],
            "updatedAt": (datetime.utcnow() - timedelta(hours=5)).isoformat()
        },
        {
            "_id": "cart_4",
            "userId": "demo-user",
            "items": [
                {"productId": "prod_1", "quantity": 1},
                {"productId": "prod_4", "quantity": 2}
            ],
            "updatedAt": datetime.utcnow().isoformat()
        },
        {
            "_id": "cart_5",
            "userId": "user_4",
            "items": [
                {"productId": "prod_15", "quantity": 1},
                {"productId": "prod_16", "quantity": 1}
            ],
            "updatedAt": (datetime.utcnow() - timedelta(days=2)).isoformat()
        }
    ]
    
    carts_upserted = 0
    for cart in carts:
        res = carts_col.update_one({"_id": cart["_id"]}, {"$set": cart}, upsert=True)
        if res.upserted_id:
            carts_upserted += 1
    
    print(f"  ✓ Carts upserted: {carts_upserted}/{len(carts)}")
    
    # ========== ORDERS COLLECTION ==========
    print("\n[4/4] Seeding Orders Collection...")
    orders_col = db["orders"]
    
    orders = [
        {
            "_id": "ord_1001",
            "userId": "user_1",
            "items": [
                {"productId": "prod_1", "quantity": 1},
                {"productId": "prod_2", "quantity": 1}
            ],
            "total": 299.99 + 999.99,
            "status": "delivered",
            "createdAt": (datetime.utcnow() - timedelta(days=45)).isoformat(),
            "shippingAddress": "123 Main St, San Francisco, CA 94102",
            "trackingNumber": "TRK123456789"
        },
        {
            "_id": "ord_1002",
            "userId": "user_2",
            "items": [
                {"productId": "prod_6", "quantity": 1},
                {"productId": "prod_7", "quantity": 1}
            ],
            "total": 149.99 + 199.99,
            "status": "shipped",
            "createdAt": (datetime.utcnow() - timedelta(days=15)).isoformat(),
            "shippingAddress": "456 Oak Ave, New York, NY 10001",
            "trackingNumber": "TRK987654321"
        },
        {
            "_id": "ord_1003",
            "userId": "user_1",
            "items": [
                {"productId": "prod_14", "quantity": 2},
                {"productId": "prod_15", "quantity": 1}
            ],
            "total": (39.99 * 2) + 59.99,
            "status": "processing",
            "createdAt": (datetime.utcnow() - timedelta(days=5)).isoformat(),
            "shippingAddress": "123 Main St, San Francisco, CA 94102",
            "trackingNumber": None
        },
        {
            "_id": "ord_1004",
            "userId": "user_3",
            "items": [
                {"productId": "prod_10", "quantity": 3},
                {"productId": "prod_11", "quantity": 1}
            ],
            "total": (49.99 * 3) + 129.99,
            "status": "delivered",
            "createdAt": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            "shippingAddress": "789 Pine Rd, Los Angeles, CA 90001",
            "trackingNumber": "TRK456789123"
        },
        {
            "_id": "ord_1005",
            "userId": "user_2",
            "items": [
                {"productId": "prod_3", "quantity": 1},
                {"productId": "prod_4", "quantity": 1}
            ],
            "total": 79.99 + 34.99,
            "status": "delivered",
            "createdAt": (datetime.utcnow() - timedelta(days=60)).isoformat(),
            "shippingAddress": "456 Oak Ave, New York, NY 10001",
            "trackingNumber": "TRK789123456"
        },
        {
            "_id": "ord_1006",
            "userId": "user_4",
            "items": [
                {"productId": "prod_17", "quantity": 1},
                {"productId": "prod_18", "quantity": 1},
                {"productId": "prod_19", "quantity": 1}
            ],
            "total": 59.99 + 49.99 + 34.99,
            "status": "pending",
            "createdAt": (datetime.utcnow() - timedelta(days=2)).isoformat(),
            "shippingAddress": "321 Elm St, Chicago, IL 60601",
            "trackingNumber": None
        },
        {
            "_id": "ord_1007",
            "userId": "demo-user",
            "items": [
                {"productId": "prod_1", "quantity": 1},
                {"productId": "prod_2", "quantity": 1}
            ],
            "total": 299.99 + 999.99,
            "status": "pending",
            "createdAt": datetime.utcnow().isoformat(),
            "shippingAddress": "123 Demo St, San Francisco, CA",
            "trackingNumber": None
        }
    ]
    
    orders_upserted = 0
    for order in orders:
        res = orders_col.update_one({"_id": order["_id"]}, {"$set": order}, upsert=True)
        if res.upserted_id:
            orders_upserted += 1
    
    print(f"  ✓ Orders upserted: {orders_upserted}/{len(orders)}")
    print(f"    - Pending: {sum(1 for o in orders if o['status'] == 'pending')}")
    print(f"    - Processing: {sum(1 for o in orders if o['status'] == 'processing')}")
    print(f"    - Shipped: {sum(1 for o in orders if o['status'] == 'shipped')}")
    print(f"    - Delivered: {sum(1 for o in orders if o['status'] == 'delivered')}")
    
    # Summary
    print("\n" + "=" * 60)
    print("Database Seeding Complete!")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  - Users: {users_col.count_documents({})}")
    print(f"  - Products: {products_col.count_documents({})}")
    print(f"  - Carts: {carts_col.count_documents({})}")
    print(f"  - Orders: {orders_col.count_documents({})}")
    print("\n" + "=" * 60)
    print("\nTest Credentials:")
    print("  Email: demo@example.com, Password: demo123")
    print("  Email: john.doe@example.com, Password: password123")
    print("  Email: jane.smith@example.com, Password: password123")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    try:
        seed_database()
        mongodb_conn.close()
        print("Database connection closed.")
    except Exception as e:
        print(f"Error seeding database: {str(e)}")
        import traceback
        traceback.print_exc()

