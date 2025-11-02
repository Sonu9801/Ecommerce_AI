# Quick Start Guide - Fixing Connection Issues

## Problem: `ERR_CONNECTION_REFUSED`

This means the backend server is **not running** or **not accessible**.

## Solution: Start the Backend Server

### Option 1: Using Python Command (Recommended)

```bash
cd Sonu_backend
python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

**Important**: 
- Use `--host 0.0.0.0` (not `127.0.0.1`) to allow network access
- Use `--port 8000` to match the frontend configuration

### Option 2: Using Start Script

**Windows:**
```bash
cd Sonu_backend
start_server.bat
```

**Linux/Mac:**
```bash
cd Sonu_backend
chmod +x start_server.sh
./start_server.sh
```

## Verify Server is Running

### 1. Check Server Output
You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
Starting MongoDB AI Agent API...
Database seeding script...
```

### 2. Test Backend Directly

Open in browser:
- API Docs: `http://10.166.70.95:8000/docs`
- Products Endpoint: `http://10.166.70.95:8000/products`
- Health Check: `http://10.166.70.95:8000/health`

Or use curl:
```bash
curl http://10.166.70.95:8000/products
curl http://10.166.70.95:8000/health
```

### 3. Check Firewall

If still not accessible:
- Windows: Allow port 8000 in Windows Firewall
- Linux: `sudo ufw allow 8000`
- Check if another process is using port 8000

## Common Issues

### Port Already in Use
```
ERROR: [Errno 48] Address already in use
```

**Fix**: Kill the process using port 8000 or use a different port

**Windows:**
```bash
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Linux/Mac:**
```bash
lsof -ti:8000 | xargs kill -9
```

### MongoDB Connection Error
```
Error connecting to MongoDB
```

**Fix**: Check your `.env` file has correct MongoDB credentials:
```
MONGODB_URI=your_mongodb_connection_string
MONGODB_NAME=your_database_name
```

### No Products Showing
Even if server starts, if no products show:
```bash
cd Sonu_backend
python seed_database.py
```

## Step-by-Step Checklist

1. ✅ Backend server started with `--host 0.0.0.0`
2. ✅ Server accessible at `http://10.166.70.95:8000/docs`
3. ✅ `/products` endpoint returns data
4. ✅ Database seeded with products
5. ✅ Frontend can reach backend (check browser console)
6. ✅ No firewall blocking port 8000

## After Starting Server

1. Refresh frontend page: `http://10.166.70.95:3000/products`
2. Check browser console - should see successful API calls
3. Products should display

