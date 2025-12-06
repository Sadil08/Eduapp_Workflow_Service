"""Initialize database tables."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.infrastructure.database import Base, sync_engine
from src.shared.logger import setup_logger

logger = setup_logger(__name__)


def init_db():
    """Initialize database - create all tables."""
    try:
        logger.info("Creating database tables...")
        
        # Create all tables
        Base.metadata.create_all(bind=sync_engine)
        
        logger.info("✅ Database tables created successfully")
        logger.info("Tables created:")
        for table in Base.metadata.sorted_tables:
            logger.info(f"  - {table.name}")
        
    except Exception as e:
        logger.error(f"❌ Failed to create tables: {e}")
        raise


def drop_db():
    """Drop all database tables (use with caution!)."""
    try:
        logger.warning("⚠️  Dropping all database tables...")
        
        Base.metadata.drop_all(bind=sync_engine)
        
        logger.info("✅ Database tables dropped")
    except Exception as e:
        logger.error(f"❌ Failed to drop tables: {e}")
        raise


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--drop":
        response = input("⚠️  This will DELETE all data! Type 'yes' to confirm: ")
        if response.lower() == 'yes':
            drop_db()
        else:
            print("Aborted.")
    else:
        init_db()
