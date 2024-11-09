from prompts import APPLICABILITY_JSON_EXAMPLE, APPLICABILITY_PROMPT, REQUIREMENT_JSON_EXAMPLE, REQUIREMENT_PROMPT
from test_data.plans_options import PlanInfo, get_plan_info
from dataclasses import dataclass
from enum import Enum
import json
import requests


CODES_JSON_PATH = './codes/san_francisco-ca-planning.json'

class ApplicabilityType(Enum):
    FUNDAMENTAL = "fundamental"
    SPECIFIED = "specified"

from openai import OpenAI

class ChatModel:
    def __init__(self):
        self.client = OpenAI()
        self.file_ids = []

        assistant = self.client.beta.assistants.create(
            name="Architectural Plan Assistant",
            instructions="You are an expert in architectural plans. Use your knowledge base to answer questions about architectural plans and their compliance with planning codes.",
            model="gpt-4o",
            tools=[{"type": "file_search"}],
        )
        self.assistant_id = assistant.id

    def upload_file(self, file_path: str) -> str:
        file_id = self.client.files.create(
            file=open(file_path, "rb"),
            purpose="assistants",
            # TODO: set shorter expiration
        )
        self.file_ids.append(file_id.id)
    
    def get_str_response(self, prompt: str) -> tuple[str, str]:
        message = {"role": "user", "content": prompt}
        if self.file_ids:
            message["attachments"] = [{
                "file_id": file_id, 
                "tools": [{"type": "file_search"}]
            } for file_id in self.file_ids]
        thread = self.client.beta.threads.create(
            messages=[message],
        )
        run = self.client.beta.threads.runs.create_and_poll(
            thread_id=thread.id, assistant_id=self.assistant_id
        )

        messages = list(self.client.beta.threads.messages.list(thread_id=thread.id, run_id=run.id))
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
        content, _ = self.get_str_response(prompt)
        try:
            return json.loads(content)
        except:
            pass
        try:
            # strip first and last lines
            content = '\n'.join(content.strip().split('\n')[1:-1])
            return json.loads(content)
        except:
            raise ValueError(f"Invalid JSON response: {content}")

@dataclass
class ApplicabilityResult:
    applicable: bool
    is_waived: bool
    explanation: str

"""
Short term todos
- json parsing. Need to handle ```json and sometimes extra newlines before this
- Code quality. Need to make sure codes are specified correctly, e.g. "R" district is recognized as including RH, R2, RM, etc.
- Error handling
- requirements prompt. Might say "can't read the file"
- setup parallel processing of many codes for a project

Long term todos:
- nice structure for stored codes
- another precursor to code prepocessing, e.g. is this repealed?
"""

class CodesReader:
    class Part(Enum):
        FUNDAMENTAL_APPLICABILITY = "fundamental_applicability"
        SPECIFIED_APPLICABILITY = "specified_applicability"
        REQUIREMENTS = "requirements"

    def __init__(self):
        self.codes_json = self._get_codes_json()

    def _get_codes_json(self) -> list[dict]:
        with open(CODES_JSON_PATH, 'r') as file:
            return json.load(file)
        
    def get_section(self, section_number: str, part: Part) -> dict:
        section = [code for code in self.codes_json if code['section'] == section_number][0]
        return section['response'][part.value]
 
class PlansAgent:
    def __init__(self, plan_info: PlanInfo):
        self.plan_info = plan_info
        self.codes_reader = CodesReader()
        self.chat_model = ChatModel()

    def check_applicability(self, section_number: str, applicability_type: ApplicabilityType) -> ApplicabilityResult:
        if applicability_type == ApplicabilityType.FUNDAMENTAL:
            criteria = self.codes_reader.get_section(section_number, self.codes_reader.Part.FUNDAMENTAL_APPLICABILITY)
        else:
            criteria = self.codes_reader.get_section(section_number, self.codes_reader.Part.SPECIFIED_APPLICABILITY)
        prompt = APPLICABILITY_PROMPT.format(code_section=section_number, criteria=criteria, project_summary=self.plan_info.to_string(), applicability_json_example=APPLICABILITY_JSON_EXAMPLE)
        json_response = self.chat_model.get_json_response(prompt)
        return ApplicabilityResult(**json_response)

    def check_requirements(self, section_number: str, use_file: bool = True) -> ApplicabilityResult:
        if use_file:
            self.chat_model.upload_file(self.plan_info.file_path)

        requirements = self.codes_reader.get_section(section_number, self.codes_reader.Part.REQUIREMENTS)
        prompt = REQUIREMENT_PROMPT.format(code_section=section_number, list_of_requirements=requirements, project_summary=self.plan_info.to_string(), requirement_json_example=REQUIREMENT_JSON_EXAMPLE, project_files_message="The attached file is the architectural plans for the project.") 
        json_response = self.chat_model.get_json_response(prompt)
        return ApplicabilityResult(**json_response)

    # TODO: maybe use sort of DAG fw
    def evaluate_code_section(self, code_section: str) -> dict:
        """
        - check fundamental applicability
        - check specified applicability
        - check requirements
        """
        applicability_result = self.check_applicability(code_section, ApplicabilityType.FUNDAMENTAL)
        if not applicability_result.applicable:
            return applicability_result
        
        specified_applicability_result = self.check_applicability(code_section, ApplicabilityType.SPECIFIED)
        if not specified_applicability_result.applicable:
            return specified_applicability_result
        
        requirements_result = self.check_requirements(code_section)
        return requirements_result

if __name__ == "__main__":
    plan_info = get_plan_info("3300")
    agent = PlansAgent(plan_info)
    result = agent.evaluate_code_section("124")
    print(result)
