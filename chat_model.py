from typing import Type
from openai import OpenAI
import json
import logging

from pydantic import BaseModel
from test_data.plans_options import get_plan_info

class ChatModel:
    def __init__(self):
        self.client = OpenAI()
        self.file_ids = []

        assistant = self.client.beta.assistants.create(
            name="Architectural Plan Assistant",
            instructions="You are an expert in architectural plans and planning codes. Answer questions about architectural plans and their compliance with planning codes.",
            model="gpt-4o-2024-08-06"# "gpt-4o",
        )
        self.assistant_id = assistant.id

    def upload_file(self, file_path: str) -> str:
        # update assistant to use file search tool
        self.client.beta.assistants.update(
            self.assistant_id,
            tools=[{"type": "file_search"}],
        )

        file_upload = self.client.files.create(
            file=open(file_path, "rb"),
            purpose="assistants",
            # TODO: set shorter expiration
        )
        self.file_ids.append(file_upload.id)

    def get_str_response(self, prompt: str) -> tuple[str, str]:
        message = {"role": "user", "content": prompt}
        tools = []

        if self.file_ids:
            message["attachments"] = [{
                "file_id": file_id, 
                "tools": [{"type": "file_search"}]
            } for file_id in self.file_ids]
            tools.append({"type": "file_search"})

        thread = self.client.beta.threads.create(
            messages=[message],
        )
        logging.info(f"Created thread: {thread}")
        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread.id, 
            assistant_id=self.assistant_id,
            tools=tools
        )
        logging.info(f"Created and polled run: {run}")

        # debug
        try:
            my_thread = self.client.beta.threads.retrieve(thread.id)
            logging.info(f"Retrieved thread: {my_thread}")
        except Exception as e:
            logging.error(f"Failed to retrieve thread {thread.id}: {e}")

        # Get the steps taken in the run for logging
        logging.info(f"Getting run steps for run {run.id} and thread {thread.id}")
        run_steps = self.client.beta.threads.runs.steps.list(
            thread_id=thread.id,
            run_id=run.id
        )
        logging.info(f"Run steps: {run_steps}")
        messages = list(self.client.beta.threads.messages.list(thread_id=thread.id, run_id=run.id))
    
        logging.info(f"Messages: {messages}")
        message_content = messages[0].content[0].text
        annotations = message_content.annotations

        citations = []
        for index, annotation in enumerate(annotations):
            message_content.value = message_content.value.replace(annotation.text, f"[{index}]")
            if file_citation := getattr(annotation, "file_citation", None):
                cited_file = self.client.files.retrieve(file_citation.file_id)
                citations.append(f"[{index}] {cited_file.filename}")

        return message_content.value, "\n".join(citations)


    def get_json_response(self, prompt: str) -> dict:
        """
        Inputs:
        - prompt: TODO
        Outputs:
        - dict: some valid json
        """
        content, _ = self.get_str_response(prompt)
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass
        try:
            # strip first and last lines
            stripped_content = '\n'.join(content.strip().split('\n')[1:-1])
            return json.loads(stripped_content)
        except:
            raise ValueError(f"Invalid JSON response: {content}")
        

if __name__ == "__main__":
    plan_info = get_plan_info("60")
    chat_model = ChatModel()
    chat_model.upload_file(plan_info.file_path)
    print(chat_model.get_json_response("I'm working on project 60, 'My new project'. Summarize this in json format."))
