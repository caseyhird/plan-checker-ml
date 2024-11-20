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

input = {
    "project": project.model_dump(),
    "code_section_min": 131,
    "code_section_max": 199
}
response = requests.post(url, json=input)

print(f"Response status code: {response.status_code}")
print(f"Response text: {response.text}")
print(response)
