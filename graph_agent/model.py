from openai import OpenAI
import json

class ChatModel:
    def __init__(self):
        self.client = OpenAI()

        assistant = self.client.beta.assistants.create(
            name="Document parsing assistant",
            instructions="You are an expert in parsing documents. You will be given a section from some document and instructions about what information to extract from this document and how to format your response.",
            model="gpt-4o-mini",
        )
        self.assistant_id = assistant.id

    def get_str_response(self, prompt: str) -> str:
        thread = self.client.beta.threads.create(
            messages=[{
                "role": "user",
                "content": prompt,
            }],
        )
        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread.id, 
            assistant_id=self.assistant_id,
        )
        
        messages = list(self.client.beta.threads.messages.list(thread_id=thread.id, run_id=run.id))
        if len(messages) == 0:
            # Refetch the run info for logging
            run = self.client.beta.threads.runs.retrieve(
                thread_id=thread.id,
                run_id=run.id
            )
            raise Exception(f"Run {run.id} failed with status: {run.status} and error: {run.last_error}")
    
        message_content = messages[0].content[0].text
        return message_content.value

    def get_json_response(self, prompt: str) -> dict:
        """
        Inputs:
        - prompt: TODO
        Outputs:
        - dict: some valid json
        """
        content = self.get_str_response(prompt)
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
