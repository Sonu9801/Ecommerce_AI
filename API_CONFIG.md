# API Configuration Guide

## Backend API Connection

The frontend connects to the backend API to fetch product data. You need to configure the API URL based on your setup.

## Configuration Options

### Option 1: Environment Variable (Recommended)

Create a `.env.local` file in the `ecommerce-app` directory:

```env
# For local development (backend on same machine)
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000

# For network access (backend on different machine/IP)
# Replace with your actual backend server IP
NEXT_PUBLIC_API_URL=http://10.166.70.95:8000
```

### Option 2: Direct Code Configuration

Edit `ecommerce-app/lib/utils.ts`:

```typescript
export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'
```

Change the default value to match your backend server URL.

## Backend Endpoints Available

### Product Endpoints

- `GET /products` - Get all products
  - Query parameters:
    - `category` - Filter by category (e.g., `?category=Electronics`)
    - `search` - Search in name/description (e.g., `?search=headphone`)
    - `limit` - Limit results (e.g., `?limit=10`)
    - `sort_by` - Sort order: `price_asc`, `price_desc`, `rating`, `newest`

- `GET /products/{product_id}` - Get single product
- `GET /products/categories` - Get all categories with counts
- `GET /products/stats` - Get product statistics

### Example API Calls

```bash
# Get all products
curl http://127.0.0.1:8000/products

# Get products by category
curl http://127.0.0.1:8000/products?category=Electronics

# Search products
curl http://127.0.0.1:8000/products?search=wireless

# Get sorted products
curl http://127.0.0.1:8000/products?sort_by=price_asc

# Get categories
curl http://127.0.0.1:8000/products/categories
```

## Testing the Connection

1. **Start the backend server:**
   ```bash
   cd Sonu_backend
   python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Check backend is running:**
   - Open browser: `http://127.0.0.1:8000/docs` (FastAPI docs)
   - Test endpoint: `http://127.0.0.1:8000/products`

3. **Start the frontend:**
   ```bash
   cd ecommerce-app
   npm run dev
   ```

4. **Access frontend:**
   - Open browser: `http://localhost:3000`
   - Check browser console for any API errors

## Troubleshooting

### CORS Errors

If you see CORS errors, make sure the backend has CORS enabled:
- Check `api.py` - CORS middleware should allow your frontend origin
- Default configuration allows all origins (`allow_origins=["*"]`)

### Connection Refused

- Verify backend is running on the specified port (default: 8000)
- Check firewall settings if accessing across network
- Ensure IP address is correct for network access

### Products Not Loading

- Check browser console for errors
- Verify backend seeding script ran successfully
- Test backend endpoint directly: `curl http://127.0.0.1:8000/products`
- Check network tab in browser dev tools

## Network Access Configuration

If your backend is on a different machine:

1. **Backend:** Run with host `0.0.0.0` to allow network access:
   ```bash
   python -m uvicorn api:app --host 0.0.0.0 --port 8000
   ```

2. **Frontend:** Update API URL to backend machine's IP:
   ```env
   NEXT_PUBLIC_API_URL=http://10.166.70.95:8000
   ```

3. **Firewall:** Ensure port 8000 is open on the backend machine

