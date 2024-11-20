from openai import OpenAI
from openai.types.beta.thread_create_params import Message
import json
import logging

class ChatModel:
    def __init__(self):
        self.client = OpenAI()
        self.file_ids = []

        assistant_name = "Architectural Plan Assistant"
        assistant_instructions="You are an expert in architectural plans and planning codes. Answer questions about architectural plans and their compliance with planning codes."
        assistant_4o = self.client.beta.assistants.create(
            name=assistant_name,
            instructions=assistant_instructions,
            model="gpt-4o",
        )
        assistant_4o_mini = self.client.beta.assistants.create(
            name=assistant_name,
            instructions=assistant_instructions,
            model="gpt-4o-mini",
            tools=[{"type": "file_search"}],
        )
        self.assistant_4o_id = assistant_4o.id
        self.assistant_4o_mini_id = assistant_4o_mini.id
    
    def upsert_file(self, file_path: str) -> str:
        """
        Uploads file if one has not yet been uploaded
        
        NOTE: this means a chat model can only use one file right now
        """
        if len(self.file_ids) > 0:
            return self.file_ids[0]
        
        file_upload = self.client.files.create(
            file=open(file_path, "rb"),
            purpose="assistants",
            # TODO: set shorter expiration
        )
        self.file_ids.append(file_upload.id)
        return file_upload.id

    def _query_assistant(self, prompt: str, assistant_id: str, attachments: list[dict] | None = None, prev_messages: list[dict] = []) -> tuple[str, str]:
        thread = self.client.beta.threads.create(
            messages=prev_messages + [{
                "role": "user",
                "content": prompt,
                "attachments": attachments,
            }],
        )
        logging.info(f"Created thread: {thread}")
        
        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread.id, 
            assistant_id=assistant_id,
        )
        logging.info(f"Created and polled run: {run}")

        
        messages = list(self.client.beta.threads.messages.list(thread_id=thread.id, run_id=run.id))
        if len(messages) == 0:
            # Refetch the run info for logging
            run = self.client.beta.threads.runs.retrieve(
                thread_id=thread.id,
                run_id=run.id
            )
            logging.info(f"Failed run: {run}")
            raise Exception(f"Run {run.id} failed with status: {run.status} and error: {run.last_error}")
    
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

    def get_str_response(self, prompt: str, prev_messages: list[dict] = []) -> tuple[str, str]:
        if len(self.file_ids) > 0:
            assistant_id = self.assistant_4o_mini_id
            attachments = [{
                "file_id": file_id, 
                "tools": [{"type": "file_search"}]
            } for file_id in self.file_ids]
        else:
            assistant_id = self.assistant_4o_id
            attachments = None
        return self._query_assistant(prompt, assistant_id, attachments, prev_messages)

    def get_json_response(self, prompt: str, prev_messages: list[dict] = []) -> dict:
        """
        Inputs:
        - prompt: TODO
        Outputs:
        - dict: some valid json
        """
        content, _ = self.get_str_response(prompt, prev_messages)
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
    import sys
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    # project = get_project("60")
    chat_model = ChatModel()
    # chat_model.upsert_file(project.file_path)
    print(chat_model.get_str_response("How's it going?"))
