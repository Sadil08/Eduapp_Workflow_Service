#!/bin/bash

# Verification script to check if all dependencies are installed correctly

echo "🔍 Verifying Workflow Service installation..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Check Python version
echo "1. Python version:"
python --version
echo ""

# Check core packages
echo "2. Checking core packages..."

packages=(
    "fastapi"
    "uvicorn"
    "pydantic"
    "sqlalchemy"
    "paddleocr"
    "google.generativeai"
    "minio"
    "celery"
    "redis"
)

for package in "${packages[@]}"; do
    if python -c "import $package" 2>/dev/null; then
        echo "   ✅ $package"
    else
        echo "   ❌ $package - FAILED"
    fi
done

echo ""
echo "3. Checking configuration..."

if [ -f ".env" ]; then
    echo "   ✅ .env file exists"
    
    # Check for required keys
    if grep -q "GEMINI_API_KEY=your-gemini-api-key-here" .env; then
        echo "   ⚠️  GEMINI_API_KEY not configured (still using placeholder)"
    else
        echo "   ✅ GEMINI_API_KEY configured"
    fi
    
    if grep -q "JWT_SECRET_KEY=your-jwt-secret-key" .env; then
        echo "   ⚠️  JWT_SECRET_KEY not configured (still using placeholder)"
    else
        echo "   ✅ JWT_SECRET_KEY configured"
    fi
else
    echo "   ❌ .env file not found"
fi

echo ""
echo "4. Checking directories..."

dirs=("logs" "storage" "models")
for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "   ✅ $dir/"
    else
        echo "   ❌ $dir/ - creating..."
        mkdir -p "$dir"
    fi
done

echo ""
echo "✅ Verification complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Configure .env file (especially GEMINI_API_KEY)"
echo "   2. Start Docker services: docker-compose up -d"
echo "   3. Start the API: uvicorn src.main:app --reload --port 8001"
