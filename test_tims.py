import requests

URL = "https://www.timnhlassist.com/__data.json"

response = requests.get(URL, timeout=30)

print("Status code:", response.status_code)

response.raise_for_status()

data = response.json()

print("SUCCESS: Hockey data retrieved.")
print("Data type:", type(data).__name__)
print("Data size:", len(response.content), "bytes")
