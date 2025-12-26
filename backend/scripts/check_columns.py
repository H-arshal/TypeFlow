from sqlalchemy import create_engine, inspect
import sys
import os

# Add the backend directory to sys.path so we can import app
sys.path.append(os.getcwd())

from app.core.config import settings

def check_users_table():
    print(f"Connecting to: {settings.DATABASE_URL}")
    engine = create_engine(settings.DATABASE_URL)
    inspector = inspect(engine)
    
    if not inspector.has_table("users"):
        print("Error: 'users' table does not exist!")
        return
        
    columns = inspector.get_columns("users")
    print("\nColumns in 'users' table:")
    for column in columns:
        print(f" - {column['name']}: {column['type']}")

if __name__ == "__main__":
    try:
        check_users_table()
    except Exception as e:
        print(f"Error: {e}")
