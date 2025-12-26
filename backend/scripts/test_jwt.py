from app.core.jwt_handler import create_access_token
import sys
import os

sys.path.append(os.getcwd())

def test_jwt():
    try:
        print("Creating test token...")
        token = create_access_token(data={"user_id": "test-uuid"})
        print(f"Token: {token[:20]}...")
        print("JWT success!")
    except Exception as e:
        print(f"JWT failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_jwt()
