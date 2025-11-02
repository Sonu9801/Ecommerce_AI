@echo off
REM Start the FastAPI backend server for network access (Windows)

echo Starting MongoDB AI Agent API Server...
echo Server will be accessible at: http://0.0.0.0:8000
echo API Documentation: http://0.0.0.0:8000/docs
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000

pause

