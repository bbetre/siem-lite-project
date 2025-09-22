#!/bin/bash

# SIEM Lite Startup Script
echo "🚀 Starting SIEM Lite..."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: ./scripts/setup.sh"
    exit 1
fi

# Function to start backend server
start_backend() {
    echo "Starting Flask backend server..."
    source .venv/bin/activate
    cd /Users/betre/downloads/SIEM-lite-project
    python3 server/analyzer.py &
    BACKEND_PID=$!
    echo "Backend server started with PID: $BACKEND_PID"
    sleep 3
}

# Function to start frontend server
start_frontend() {
    echo "Starting React frontend server..."
    cd dashboard
    npm start &
    FRONTEND_PID=$!
    echo "Frontend server started with PID: $FRONTEND_PID"
    cd ..
}

# Function to cleanup on exit
cleanup() {
    echo "🛑 Shutting down SIEM Lite..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "Backend server stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "Frontend server stopped"
    fi
    exit 0
}

# Set trap for cleanup on script exit
trap cleanup SIGINT SIGTERM

# Start both servers
start_backend
start_frontend

echo ""
echo "✅ SIEM Lite is running!"
echo "📊 Dashboard: http://localhost:3000"
echo "🔗 API: http://localhost:5000"
echo "❤️  Health: http://localhost:5000/health"
echo ""
echo "Press Ctrl+C to stop all servers"

# Wait for user to stop
wait