#!/bin/bash

# Text Difference Agent - Backend Startup Script

echo "🚀 Starting Text Difference Agent Backend..."
echo "📂 Working directory: $(pwd)"

# Change to backend directory
cd "$(dirname "$0")/backend"

# Activate virtual environment
echo "🔧 Activating Python virtual environment..."
source venv/bin/activate

# Verify Python version
echo "🐍 Python version: $(python --version)"

# Check if required packages are installed
echo "📦 Checking dependencies..."
python -c "import fastapi, uvicorn, boto3, sentence_transformers; print('✅ All dependencies available')" || {
    echo "❌ Missing dependencies. Please run: pip install -r requirements.txt"
    exit 1
}

# Start the server with auto-reload
echo "🌐 Starting FastAPI server on http://localhost:8002"
echo "📊 Features enabled:"
echo "  - PDF text extraction"
echo "  - Basic text analysis" 
echo "  - ML semantic analysis"
echo "  - Amazon Bedrock integration"
echo ""
echo "🔄 Auto-reload enabled - server will restart on code changes"
echo "Press Ctrl+C to stop the server"
echo "=========================="

# Use uvicorn directly with reload for development
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload --reload-dir ./app