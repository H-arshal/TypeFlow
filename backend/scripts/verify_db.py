"""
Verify that all database tables exist
"""
from app.models.database import engine
from sqlalchemy import inspect
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("🔍 Checking database tables...")
    logger.info(f"📍 Database: {engine.url}")
    
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    if tables:
        logger.info(f"✅ Found {len(tables)} tables:")
        for table in tables:
            columns = inspector.get_columns(table)
            logger.info(f"  ✓ {table} ({len(columns)} columns)")
    else:
        logger.error("❌ No tables found in database!")
        logger.error("Please run: python init_db.py")
