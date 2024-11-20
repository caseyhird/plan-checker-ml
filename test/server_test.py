import sys
import logging
import requests

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    stream=sys.stdout,
)

project_id = "2537fe35-a901-4899-99e9-bd44d88fed1e"
template_id = "7ab5dcc5-d48e-43b1-a6bf-fc7ad656fabd"


# The URL where your FastAPI app is running
url = "http://0.0.0.0:80/analyze-project"

input = {
    "project_id": project_id,
    "template_id": template_id
}
response = requests.post(url, json=input)

print(f"Response status code: {response.status_code}")
print(f"Response text: {response.text}")
print(response)
