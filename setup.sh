#!/bin/bash

echo "======================================"
echo "SIMBATIK - Setup Script"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file and configure your database credentials!"
else
    echo ""
    echo "✓ .env file already exists"
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your database credentials"
echo "2. Create MySQL database: CREATE DATABASE simbatik_db;"
echo "3. Run: flask db init"
echo "4. Run: flask db migrate -m 'Initial migration'"
echo "5. Run: flask db upgrade"
echo "6. Create admin user (see README.md)"
echo "7. Run: python run.py"
echo ""
echo "Access the application at: http://localhost:5000"
echo ""
