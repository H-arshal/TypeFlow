"""
Database migration script to add authentication fields to users table

Run this ONCE after adding password_hash and is_active fields to User model
"""
import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.models.database import engine
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate_add_auth_fields():
    """Add password_hash and is_active columns to users table"""
    
    logger.info("🔧 Starting database migration...")
    logger.info("Adding authentication fields to users table...")
    
    try:
        with engine.connect() as conn:
            # Check if columns already exist
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='users' AND column_name IN ('password_hash', 'is_active')
            """))
            
            existing_columns = [row[0] for row in result]
            
            if 'password_hash' in existing_columns and 'is_active' in existing_columns:
                logger.info("✅ Authentication fields already exist. No migration needed.")
                return
            
            # Add password_hash column if it doesn't exist
            if 'password_hash' not in existing_columns:
                logger.info("Adding password_hash column...")
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN password_hash VARCHAR(255) DEFAULT 'temp_hash_need_to_register'
                """))
                logger.info("✅ Added password_hash column")
            
            # Add is_active column if it doesn't exist
            if 'is_active' not in existing_columns:
                logger.info("Adding is_active column...")
                conn.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN is_active BOOLEAN DEFAULT TRUE
                """))
                logger.info("✅ Added is_active column")
            
            conn.commit()
            logger.info("✅ Migration completed successfully!")
            logger.info("")
            logger.info("⚠️  IMPORTANT: Existing users need to re-register with passwords")
            logger.info("   Recommend clearing the users table if in development:")
            logger.info("   DELETE FROM users;")
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        raise


if __name__ == "__main__":
    migrate_add_auth_fields()
