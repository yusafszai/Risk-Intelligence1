#!/bin/bash
# AI Credit Risk Intelligence platform — Local Lab Launcher

echo "💼 Initializing AI Credit Risk Intelligence Platform..."

# Ensure we are in the script's directory
cd "$(dirname "$0")"

# Check for local venv
if [ ! -d "venv" ]; then
    echo "📦 Setting up local environment..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -r requirements.txt

echo "📊 Starting dashboard at http://localhost:5001"
python3 app.py
