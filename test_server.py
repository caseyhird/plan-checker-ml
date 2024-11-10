from test_projects_data import get_project
import sys
import logging
import time
import requests
import json

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    stream=sys.stdout,
)

project_id = sys.argv[1]
project = get_project(project_id)


# The URL where your FastAPI app is running
url = "http://0.0.0.0:80/analyze-project"

response = requests.post(url, json=project.dict())

print(f"Response status code: {response.status_code}")
print(f"Response text: {response.text}")
print(response)
