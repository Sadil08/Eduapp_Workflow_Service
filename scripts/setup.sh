#!/bin/bash

# Fixed setup script for Workflow Service
# Handles Ubuntu/Debian system package requirements

echo "🚀 Setting up Workflow Service..."

# Check if running on Ubuntu/Debian
if ! command -v apt &> /dev/null; then
    echo "⚠️  This script is designed for Ubuntu/Debian systems"
    exit 1
fi

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Check if python3-venv is installed
if ! dpkg -l | grep -q python3.*-venv; then
    echo "📦 Installing python3-venv..."
    echo "   Run: sudo apt install -y python3.12-venv python3-full"
    echo ""
    read -p "   Install now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sudo apt update
        sudo apt install -y python3.12-venv python3-full
    else
        echo "⚠️  Please install python3-venv manually and run this script again"
        exit 1
    fi
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "🐳 Docker Compose not found"
    echo "   Run: sudo apt install -y docker-compose"
    echo ""
    read -p "   Install now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sudo apt update
        sudo apt install -y docker-compose
    else
        echo "⚠️  Please install docker-compose manually"
        echo "   You can also use 'docker compose' if you have Docker Desktop"
    fi
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "   Virtual environment already exists, skipping..."
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment"
        echo "   Please install: sudo apt install python3.12-venv python3-full"
        exit 1
    fi
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Install development dependencies
echo "📥 Installing development dependencies..."
pip install -r requirements-dev.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs storage models

# Copy environment template
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env file with your configuration"
    echo "   Especially set GEMINI_API_KEY and JWT_SECRET_KEY"
else
    echo "✓ .env file already exists"
fi

# Initialize git hooks (if using pre-commit)
if command -v pre-commit &> /dev/null; then
    echo "🔧 Installing pre-commit hooks..."
    pre-commit install
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Edit .env file: nano .env"
echo "   2. Start Docker services: docker-compose up -d"
echo "   3. Activate venv: source venv/bin/activate"
echo "   4. Start the service: uvicorn src.main:app --reload --port 8001"
echo ""
echo "📚 For detailed instructions, see: docs/SETUP.md"
