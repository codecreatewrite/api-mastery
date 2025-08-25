import os
from dotenv import load_dotenv

from api_mastery.clients.base import RequestsClient

load_dotenv()

base_url = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
api_key = os.getenv("API_KEY")  # Not needed for jsonplaceholder
client = RequestsClient(base_url, api_key=api_key)

# Simple GET with query params
posts = client.get_json("/posts", params={"userId": 1})
print(f"Fetched {len(posts)} posts for userId=1")
print(posts[0])
