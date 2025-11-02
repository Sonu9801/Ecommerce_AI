"""
Script to clean up invalid products from MongoDB
Removes products that don't have required fields (name, _id)
"""

from mongodb_tools import mongodb_conn

def cleanup_invalid_products():
    """Remove products with missing required fields"""
    try:
        col = mongodb_conn.db["products"]
        
        # Find products with missing or null name
        invalid_products = list(col.find({
            "$or": [
                {"name": {"$exists": False}},
                {"name": None},
                {"name": ""},
                {"_id": {"$exists": False}},
                {"_id": None}
            ]
        }))
        
        if not invalid_products:
            print("No invalid products found!")
            return
        
        print(f"Found {len(invalid_products)} invalid product(s):")
        for prod in invalid_products:
            print(f"  - _id: {prod.get('_id')}, name: {prod.get('name')}")
        
        # Ask for confirmation (uncomment if needed)
        # response = input("\nDelete these products? (yes/no): ")
        # if response.lower() != 'yes':
        #     print("Cancelled.")
        #     return
        
        # Delete invalid products
        result = col.delete_many({
            "$or": [
                {"name": {"$exists": False}},
                {"name": None},
                {"name": ""},
                {"_id": {"$exists": False}},
                {"_id": None}
            ]
        })
        
        print(f"\n✓ Deleted {result.deleted_count} invalid product(s)")
        
    except Exception as e:
        print(f"Error cleaning up products: {e}")
        import traceback
        traceback.print_exc()
    finally:
        mongodb_conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("Cleaning up invalid products from MongoDB")
    print("=" * 60)
    cleanup_invalid_products()

