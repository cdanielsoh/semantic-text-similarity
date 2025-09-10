#!/bin/bash

# Text Difference Agent - Frontend Startup Script

echo "🚀 Starting Text Difference Agent Frontend..."
echo "📂 Working directory: $(pwd)"

# Change to frontend directory
cd "$(dirname "$0")/frontend"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Display configuration
echo "⚙️  Configuration:"
echo "  - Frontend URL: http://localhost:3001"
echo "  - Backend API: $(grep REACT_APP_API_BASE_URL .env | cut -d'=' -f2)"
echo "  - Max file size: $(grep REACT_APP_MAX_FILE_SIZE .env | cut -d'=' -f2) bytes"
echo ""

# Check for available port
if lsof -Pi :3001 -sTCP:LISTEN -t >/dev/null 2>/dev/null ; then
    echo "⚠️  Port 3001 is already in use. Using port 3002..."
    export PORT=3002
    echo "  - Frontend URL: http://localhost:3002"
elif lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>/dev/null ; then
    echo "ℹ️  Port 3000 is in use (another React app). Using port 3001..."
    export PORT=3001
    echo "  - Frontend URL: http://localhost:3001"
else
    echo "ℹ️  Using default port 3001..."
    export PORT=3001
    echo "  - Frontend URL: http://localhost:3001"
fi

echo "🌐 Starting React development server..."
echo "📱 Features enabled:"
echo "  - Drag & drop PDF upload"
echo "  - Real-time analysis progress"
echo "  - Interactive results display"
echo "  - Console logging for debugging"
echo ""
echo "The app will automatically open in your browser"
echo "Press Ctrl+C to stop the server"
echo "=========================="

npm start