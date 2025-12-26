import requests
import json

def test_register():
    url = "http://localhost:8000/api/auth/register"
    payload = {
        "email": f"test_{int(__import__('time').time())}@example.com",
        "username": f"user_{int(__import__('time').time())}",
        "password": "Password123!"
    }
    
    print(f"Testing registration at {url}...")
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response Body: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Raw Response: {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_register()
