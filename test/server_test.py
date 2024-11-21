import sys
import logging
import requests

from chat_agent import Message

def analyze_project(url: str, project_id: str, template_id: str):
    input = {
        "project_id": project_id,
        "template_id": template_id
    }
    return requests.post(url, json=input)
    
def chat(url: str, project_id: str, section_id: str, question: str, message_history: list[Message]):
    input = {
        "project_id": project_id,
        "section_id": section_id,
        "question": question,
        "message_history": [message.model_dump() for message in message_history]
    }
    return requests.post(url, json=input)

def test_back(url: str, input: str):
    return requests.post(url, json={"input": input})

if __name__ == "__main__":
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
        stream=sys.stdout,
    )
    
    test_function = sys.argv[1]
    base_url = "http://0.0.0.0:80"
    
    project_id = "2537fe35-a901-4899-99e9-bd44d88fed1e"
    
    template_id = "7ab5dcc5-d48e-43b1-a6bf-fc7ad656fabd"
    
    section_id = "124"
    question = "What is the maximum height of the building?"
    message_history = [
        Message(role="user", content=f"I'm working on a project in SF. I want to know if this project complies with planning code section {section_id}?"),
        Message(role="assistant", content="Sure, I can help you with that. What specifically would you like to know?")
    ]
    
    if test_function.startswith("a"):
        url = f"{base_url}/analyze-project"
        response = analyze_project(url, project_id, template_id)
    elif test_function.startswith("c"):
        url = f"{base_url}/chat-project"
        response = chat(url, project_id, section_id, question, message_history)
    elif test_function.startswith("t"):
        url = f"{base_url}/test-back"
        response = test_back(url, "test input")

    print(f"Response status code: {response.status_code}")
    print(f"Response text: {response.text}")
    print(response)