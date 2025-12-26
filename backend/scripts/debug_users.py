"""
Debug script to check user data and skill profiles
"""
from app.models.database import SessionLocal
from app.models.user import User, Keystroke
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    db = SessionLocal()
    
    try:
        # Check users
        users = db.query(User).all()
        logger.info(f"📊 Total users: {len(users)}")
        
        if users:
            for user in users:
                logger.info(f"\n👤 User: {user.id}")
                logger.info(f"   Username: {user.username}")
                logger.info(f"   Email: {user.email}")
                logger.info(f"   Total sessions: {user.total_sessions}")
                
                # Check keystrokes
                keystroke_count = db.query(Keystroke).filter_by(user_id=user.id).count()
                logger.info(f"   Keystrokes: {keystroke_count}")
                
                # Check skill profile
                if user.skill_profile:
                    logger.info(f"   ✅ Has skill profile")
                    if 'per_key_skill' in user.skill_profile:
                        skill_data = user.skill_profile['per_key_skill']
                        logger.info(f"   Keys tracked: {len(skill_data.get('key_skills', {}))}")
                else:
                    logger.info(f"   ❌ No skill profile")
        else:
            logger.warning("⚠️  No users found in database")
            logger.info("💡 Create a user by opening the frontend: http://localhost:5173")
        
    finally:
        db.close()
