#!/bin/bash

# PDF Suite Startup Script

echo "🚀 Starting PDF Suite..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create storage directories
echo "📁 Creating storage directories..."
mkdir -p storage/uploads storage/output storage/temp

# Run the application
echo ""
echo "✅ Starting PDF Suite..."
echo "🌐 Open your browser and navigate to: http://localhost:8000"
echo ""
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload