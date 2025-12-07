from fastapi import FastAPI
from httpx import Client, ASGITransport

app = FastAPI()
print("Attempting httpx.Client(transport=ASGITransport(app=app)) without context manager...")
try:
    transport = ASGITransport(app=app)
    client = Client(transport=transport, base_url="http://test")
    print("Success init")
    response = client.get("/")
    print(f"Success request: {response.status_code}")
except Exception as e:
    print(f"Failed: {e}")
