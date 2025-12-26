import sys
import os
from datetime import datetime

# Add the backend directory to sys.path
sys.path.append(os.getcwd())

from app.models.database import SessionLocal, Base, engine
from app.models.user import User
from app.core.jwt_handler import hash_password, create_access_token
import traceback

def manual_register():
    print("Initializing test...")
    db = SessionLocal()
    try:
        email = f"manual_{int(__import__('time').time())}@example.com"
        username = f"manual_{int(__import__('time').time())}"
        password = "Password123!"
        
        print(f"Hashing password...")
        hashed = hash_password(password)
        
        print(f"Creating user {username}...")
        new_user = User(
            email=email,
            username=username,
            password_hash=hashed,
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        db.add(new_user)
        print("Committing...")
        db.commit()
        
        print("Refreshing...")
        db.refresh(new_user)
        
        print(f"User created with ID: {new_user.id}")
        
        print("Creating token...")
        token = create_access_token(data={"user_id": new_user.id})
        print(f"Token created: {token[:20]}...")
        
        print("Preparing user data...")
        user_data = {
            "id": new_user.id,
            "email": new_user.email,
            "username": new_user.username,
            "total_sessions": new_user.total_sessions,
            "all_time_accuracy": new_user.all_time_accuracy,
            "all_time_avg_wpm": new_user.all_time_avg_wpm,
            "created_at": new_user.created_at.isoformat()
        }
        from app.schemas.auth import TokenResponse
        print("Validating with TokenResponse...")
        response = TokenResponse(
            access_token=token,
            token_type="bearer",
            user=user_data
        )
        print("Success!")
        print(response.model_dump())
        
    except Exception:
        print("\nFAILURE DETECTED:")
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    manual_register()
