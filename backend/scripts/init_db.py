"""
Initialize the database tables
Run this after setting up the database connection
"""
# IMPORTANT: Import all models BEFORE calling init_db()
# SQLAlchemy needs to see the model classes to create the tables
from app.models.user import User, Session, Keystroke, Exercise
from app.models.database import init_db, engine, Base
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("🔧 Initializing database tables...")
    logger.info(f"📍 Database: {engine.url}")
    
    # Verify models are registered
    logger.info(f"📋 Registered models: {list(Base.metadata.tables.keys())}")
    
    # Create all tables
    init_db()
    
    logger.info("✅ Database initialization complete!")
    logger.info("")
    logger.info("Created tables:")
    for table_name in Base.metadata.tables.keys():
        logger.info(f"  ✓ {table_name}")
