# Database Seeding Guide

This guide explains how to seed your MongoDB database with dummy data for development and testing.

## Quick Start

### Option 1: Run the Seeding Script

Run the comprehensive seeding script to populate all collections:

```bash
python seed_database.py
```

This script will create:
- **Users Collection**: 5 users with hashed passwords
- **Products Collection**: 20 products across 5 categories (Electronics, Accessories, Clothing, Lifestyle, Home)
- **Carts Collection**: 5 carts with various items
- **Orders Collection**: 7 orders with different statuses

### Option 2: Use the API Endpoint

The API automatically seeds minimal demo data on startup. You can also manually trigger seeding via:

```bash
curl -X POST http://localhost:8000/seed
```

## Test Credentials

After seeding, you can use these credentials to test authentication:

| Email | Password | User ID |
|-------|----------|---------|
| demo@example.com | demo123 | demo-user |
| john.doe@example.com | password123 | user_1 |
| jane.smith@example.com | password123 | user_2 |
| bob.wilson@example.com | password123 | user_3 |
| alice.brown@example.com | password123 | user_4 |

## Collections Overview

### Users Collection
Stores user accounts with:
- `_id`: Unique user ID
- `email`: User email address
- `password`: Bcrypt hashed password
- `name`: User full name
- `createdAt`: Account creation timestamp
- `isActive`: Account status

### Products Collection
Products organized by category:
- **Electronics** (5 products): Headphones, smartphones, chargers, etc.
- **Accessories** (4 products): Watches, bags, sunglasses, wallets
- **Clothing** (4 products): T-shirts, jackets, shoes, sweaters
- **Lifestyle** (3 products): Water bottles, yoga mats, diffusers
- **Home** (4 products): Desk organizers, LED strips, mugs, pillows

Each product includes: name, price, image, category, description, rating, reviews, stock, brand.

### Carts Collection
Shopping carts for users:
- `_id`: Unique cart ID
- `userId`: Reference to user
- `items`: Array of {productId, quantity}
- `updatedAt`: Last update timestamp

### Orders Collection
Previous orders with:
- `_id`: Unique order ID
- `userId`: Reference to user
- `items`: Array of {productId, quantity}
- `total`: Order total amount
- `status`: Order status (pending, processing, shipped, delivered)
- `createdAt`: Order creation timestamp
- `shippingAddress`: Delivery address
- `trackingNumber`: Shipping tracking (if available)

## Seeding Script Features

The `seed_database.py` script:
- ✅ Uses upsert operations (idempotent - safe to run multiple times)
- ✅ Hashes passwords using bcrypt
- ✅ Creates diverse product catalog across categories
- ✅ Generates realistic test data
- ✅ Provides summary statistics
- ✅ Handles errors gracefully

## Manual Database Reset

To reset the database and reseed:

1. **Option A**: Delete collections in MongoDB and re-run seed script
2. **Option B**: The seed script uses upserts, so you can safely re-run it

## Integration with API

The seeding script integrates with the FastAPI application:
- Signup endpoint (`/signup`) creates new users and auto-creates empty carts
- Signin endpoint (`/signin`) authenticates users
- Products, carts, and orders endpoints return seeded data

## Notes

- All passwords are hashed using bcrypt
- Product IDs follow pattern: `prod_1`, `prod_2`, etc.
- Order IDs follow pattern: `ord_1001`, `ord_1002`, etc.
- User IDs follow pattern: `user_1`, `user_2`, etc. or custom IDs
- The script is idempotent - running it multiple times won't create duplicates

