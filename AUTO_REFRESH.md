# Auto-Refresh Feature

The frontend now automatically refreshes when products are added, updated, or deleted in MongoDB.

## How It Works

### Polling Mechanism
- Checks `/products/stats` endpoint every **5 seconds**
- Compares product count with previous count
- Automatically refreshes products when changes are detected
- Works on both Products page and Home page

### Features

1. **Automatic Polling**
   - Enabled by default
   - Checks every 5 seconds
   - Only refreshes when actual changes detected
   - Prevents unnecessary network calls

2. **Manual Refresh Button**
   - Added to Products page header
   - Refresh icon with spin animation during loading
   - Click to manually refresh products

3. **Custom Events**
   - Emits `products-updated` event when changes detected
   - All pages can listen to this event
   - Allows cross-page synchronization

## Configuration

### Adjust Polling Interval

Edit `ecommerce-app/app/products/page.tsx`:

```typescript
useProductPolling({
  enabled: true,
  interval: 5000, // Change to desired milliseconds (e.g., 3000 for 3 seconds)
  onUpdate: () => {
    fetchData()
  }
})
```

### Disable Polling

```typescript
useProductPolling({
  enabled: false, // Disable automatic polling
  interval: 5000,
  onUpdate: () => {
    fetchData()
  }
})
```

## How to Test

1. **Add a product via chatbot:**
   - Open chatbot
   - Type: "Create a new product named 'Test Product' with price 99.99 in products collection"
   - Wait 5 seconds
   - Products should automatically refresh and show the new product

2. **Add product via API:**
   ```bash
   curl -X POST http://127.0.0.1:8000/query \
     -H "Content-Type: application/json" \
     -d '{"query": "Create a new product named Test Product with price 99.99", "collection_name": "products"}'
   ```
   - Products page should auto-refresh within 5 seconds

3. **Manual refresh:**
   - Click the refresh button (🔄) in the Products page header
   - Products will refresh immediately

## Performance

- Polling interval: 5 seconds (configurable)
- Only fetches `/products/stats` (lightweight endpoint)
- Only refreshes full products list when count changes
- Doesn't interfere with user interactions
- Stops polling when page is not visible (browser optimization)

## Custom Events

You can trigger a refresh from anywhere in the app:

```typescript
// Trigger refresh from any component
window.dispatchEvent(new CustomEvent('products-updated'))
```

