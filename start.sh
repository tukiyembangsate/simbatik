#!/bin/bash

echo "======================================"
echo "SIMBATIK - Quick Start Script"
echo "======================================"
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "❌ Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Set environment variable for SQLite
export USE_SQLITE=1
export FLASK_ENV=development
export SECRET_KEY=dev-secret-key-change-in-production

echo ""
echo "Using SQLite database (no MySQL required)"
echo ""

# Initialize database
echo "Initializing database..."
python3 init_db.py

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================"
    echo "Starting Flask application..."
    echo "======================================"
    echo ""
    python3 run.py
else
    echo ""
    echo "❌ Database initialization failed!"
    echo "Please check the error messages above."
    exit 1
fi
