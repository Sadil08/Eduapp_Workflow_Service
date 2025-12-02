# Workflow Service - Setup Guide

## Prerequisites Installation

You need to install some system packages first. Run these commands:

```bash
# Install Python venv support
sudo apt install -y python3.12-venv python3-full

# Install Docker Compose
sudo apt install -y docker-compose

# OR if you prefer using Docker's newer compose plugin:
# It's already installed if you have Docker Desktop
# Just use: docker compose (without the dash)
```

## Setup Steps

### 1. Install System Dependencies

```bash
cd /home/sadil/Desktop/EduAPP/Workflow_Service

# Install required packages
sudo apt update
sudo apt install -y python3.12-venv python3-full docker-compose
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### 3. Install Python Dependencies

```bash
# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

### 4. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configuration
nano .env  # or use your preferred editor
```

**Important: Set these in .env:**
- `GEMINI_API_KEY` - Your Google Gemini API key
- `JWT_SECRET_KEY` - A secure random string
- `DATABASE_URL` - Will be set by Docker Compose
- Other settings as needed

### 5. Start Docker Services

```bash
# Start all services (PostgreSQL, Redis, RabbitMQ, MinIO)
docker-compose up -d

# Check if services are running
docker-compose ps

# View logs
docker-compose logs -f
```

### 6. Initialize Database

```bash
# Run database migrations (once Alembic is configured)
alembic upgrade head
```

### 7. Start the Workflow Service

**Option A: Development Mode (with auto-reload)**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the service
uvicorn src.main:app --reload --port 8001
```

**Option B: Using Docker**
```bash
# The service will start automatically with docker-compose
docker-compose up -d workflow-service
```

### 8. Verify Installation

Visit these URLs to verify:
- API Documentation: http://localhost:8001/docs
- Health Check: http://localhost:8001/health
- MinIO Console: http://localhost:9001 (minioadmin/minioadmin)
- RabbitMQ Management: http://localhost:15673 (guest/guest)
- Flower (Celery): http://localhost:5555

## Troubleshooting

### Virtual Environment Issues

If you get "ensurepip is not available":
```bash
sudo apt install python3.12-venv python3-full
```

### Docker Compose Not Found

If `docker-compose` command not found:
```bash
# Option 1: Install docker-compose
sudo apt install docker-compose

# Option 2: Use Docker's compose plugin (newer)
docker compose up -d  # Note: no dash between docker and compose
```

### Permission Denied for Docker

If you get permission errors:
```bash
# Add your user to docker group
sudo usermod -aG docker $USER

# Log out and log back in, or run:
newgrp docker
```

### Port Already in Use

If ports are already in use, edit `docker-compose.yml` to change port mappings:
```yaml
ports:
  - "5433:5432"  # Changed from 5432 to 5433
```

## Quick Start (After Setup)

```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Start Docker services
docker-compose up -d

# 3. Start the API
uvicorn src.main:app --reload --port 8001

# 4. Open browser
# http://localhost:8001/docs
```

## Stopping Services

```bash
# Stop the API (Ctrl+C if running in terminal)

# Stop Docker services
docker-compose down

# Stop and remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Development Workflow

```bash
# 1. Start services
docker-compose up -d

# 2. Activate venv
source venv/bin/activate

# 3. Run tests
pytest

# 4. Format code
black src/ tests/

# 5. Check types
mypy src/

# 6. Run the service
uvicorn src.main:app --reload --port 8001
```

## Next Steps

Once setup is complete, you can:
1. Test the API at http://localhost:8001/docs
2. Upload a sample PDF paper
3. Process it through the workflow
4. View extracted questions and generated bundles

For detailed implementation, see the [Implementation Plan](../implementation_plan.md).
