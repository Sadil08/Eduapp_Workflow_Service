# Workflow Service

Automated paper bundle generation microservice for EduApp.

## Overview

This service handles the complete workflow of processing exam papers, extracting questions, matching with marking schemes, and generating paper bundles - completely separated from the main EduApp backend business logic.

## Features

- 📄 **Document Processing**: OCR extraction from PDF papers
- 🤖 **AI-Powered Classification**: Automatic document type detection
- 📝 **Question Extraction**: Extract questions, answers, and diagrams
- 🔗 **Smart Matching**: Match question papers with marking schemes
- 📦 **Bundle Generation**: Create paper bundles with permutations
- 🎨 **Diagram Handling**: Detect and describe geometric shapes and diagrams

## Architecture

Built using **Clean Architecture** (Hexagonal Architecture) with clear separation:
- **Domain Layer**: Business entities and rules
- **Application Layer**: Use cases and business logic
- **Infrastructure Layer**: External services (OCR, AI, Database)
- **Presentation Layer**: REST API and WebSocket

## Tech Stack

- **Python 3.11+**
- **FastAPI** - Web framework
- **PaddleOCR** - Primary OCR engine
- **Pix2Text** - Mathematical formula OCR
- **Google Gemini API** - AI classification and generation
- **PostgreSQL** - Database
- **MinIO** - Object storage
- **RabbitMQ** - Message queue
- **Docker** - Containerization

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- PostgreSQL
- MinIO (or S3)

### Installation

```bash
# Clone and navigate
cd /home/sadil/Desktop/EduAPP/Workflow_Service

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the service
uvicorn src.main:app --reload --port 8001
```

### Using Docker

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f workflow-service

# Stop services
docker-compose down
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Project Structure

```
Workflow_Service/
├── src/
│   ├── domain/          # Business entities
│   ├── application/     # Use cases
│   ├── infrastructure/  # External services
│   ├── presentation/    # API layer
│   └── shared/          # Utilities
├── tests/               # Test suite
├── alembic/             # Database migrations
├── docs/                # Documentation
└── scripts/             # Utility scripts
```

## Development

### Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Specific test file
pytest tests/unit/test_ocr_services.py -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
flake8 src/ tests/

# Type checking
mypy src/
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API Documentation](docs/API.md)
- [Setup Guide](docs/SETUP.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## License

Proprietary - EduApp

## Contact

For questions or issues, contact the development team.
