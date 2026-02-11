#!/bin/bash

# Freco Café - Quick Start Script
# This script sets up and runs the application

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║        ☕ Freco Café - Sentiment Analysis System          ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

echo "✅ Python 3 found"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✅ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install requirements
echo "📦 Installing dependencies..."
pip install -r requirements.txt --quiet

# Download TextBlob corpora
echo "📚 Downloading TextBlob corpora..."
python -m textblob.download_corpora --quiet

# Create data directory
mkdir -p data

# Generate sample data if no data exists
if [ ! -f "data/reviews.csv" ]; then
    echo "📊 No data found. Generating sample data..."
    python generate_sample_data.py
fi

echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                    🚀 Ready to Launch!                    ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
echo "Starting Streamlit application..."
echo ""
echo "📱 Access the app at: http://localhost:8501"
echo "🔒 Admin password: admin123"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

# Run Streamlit
streamlit run app.py