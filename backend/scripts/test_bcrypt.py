from passlib.context import CryptContext
import traceback

def test_bcrypt():
    try:
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        print("CryptContext created.")
        hashed = pwd_context.hash("mypassword")
        print(f"Hashed: {hashed}")
        verified = pwd_context.verify("mypassword", hashed)
        print(f"Verified: {verified}")
    except Exception as e:
        print(f"Bcrypt failed: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_bcrypt()
