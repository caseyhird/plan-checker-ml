from typing import Union
from pydantic import BaseModel
from prompts import APPLICABILITY_JSON_EXAMPLE, APPLICABILITY_PROMPT, REQUIREMENT_JSON_EXAMPLE, REQUIREMENT_PROMPT
from project import Project
from enum import Enum
from codes_reader import CodesReader
from graph_agent.plan_review_model import ChatModel
from concurrent.futures import ThreadPoolExecutor
import logging
import time

class ApplicabilityType(Enum):
    FUNDAMENTAL = "fundamental"
    SPECIFIED = "specified"

class ApplicabilityResult(BaseModel):
    applicable: bool
    is_waived: bool
    explanation: str

class RequirementResult(BaseModel):
    requirement: str
    source: str
    applies: bool
    complies: bool | None
    reason: str

# TODO: better typing here
class EvaluationResult(BaseModel):
    type: str
    result: Union[ApplicabilityResult, list[RequirementResult], str]

class PlansAgent:
    def __init__(self, project: Project):
        self.project = project
        self.codes_reader = CodesReader()
        self.chat_model = ChatModel()

    def check_applicability(self, section_number: str, applicability_type: ApplicabilityType) -> ApplicabilityResult:
        if applicability_type == ApplicabilityType.FUNDAMENTAL:
            criteria = self.codes_reader.get_section(section_number, self.codes_reader.Part.FUNDAMENTAL_APPLICABILITY)
        else:
            criteria = self.codes_reader.get_section(section_number, self.codes_reader.Part.SPECIFIED_APPLICABILITY)
        prompt = APPLICABILITY_PROMPT.format(code_section=section_number, criteria=criteria, project_summary=self.project.to_string(), applicability_json_example=APPLICABILITY_JSON_EXAMPLE)
        json_response = self.chat_model.get_json_response(prompt)
        try:
            return ApplicabilityResult(**json_response)
        except Exception as e:
            raise Exception(f"Error parsing applicability result {json_response} for section {section_number}: {e}")

    def check_requirements(self, section_number: str, use_file: bool = True) -> ApplicabilityResult:
        project_files_message = ""
        if use_file:
            project_files_message = "The attached file is the architectural plans for the project. Use this file to answer the given questions about the project."
            if len(self.chat_model.file_ids) == 0:
                self.chat_model.upload_file(self.project.file_path)

        requirements = self.codes_reader.get_section(section_number, self.codes_reader.Part.REQUIREMENTS)
        prompt = REQUIREMENT_PROMPT.format(code_section=section_number, list_of_requirements=requirements, project_summary=self.project.to_string(), requirement_json_example=REQUIREMENT_JSON_EXAMPLE, project_files_message=project_files_message) 
        json_response = self.chat_model.get_json_response(prompt)
        try:
            return [RequirementResult(**result) for result in json_response]
        except Exception as e:
            raise Exception(f"Error parsing requirement result {json_response} for section {section_number}: {e}")

    # TODO: maybe use sort of DAG fw (can also specify types more precisely with this)
    def evaluate_code_section(self, code_section: str, num_retries: int) -> EvaluationResult:
        def try_evaluate():
            try:
                applicability_result = self.check_applicability(code_section, ApplicabilityType.FUNDAMENTAL)
                if not applicability_result.applicable:
                    return EvaluationResult(type="applicability", result=applicability_result)

                specified_applicability_result = self.check_applicability(code_section, ApplicabilityType.SPECIFIED)
                if not specified_applicability_result.applicable:
                    return EvaluationResult(type="applicability", result=specified_applicability_result)
                
                requirements_result = self.check_requirements(code_section)
                return EvaluationResult(type="requirements", result=requirements_result)
            except Exception as e:
                logging.error(f"Error evaluating code section {code_section}: {e}")
                return EvaluationResult(type="error", result=str(e))
        
        result = try_evaluate()
        num_retries -= 1
        while result.type == "error" and num_retries > 0:
            print("Hit error, sleeping")
            time.sleep(5)
            result = try_evaluate()
            num_retries -= 1
        return result
    
    def evaluate_code_sections_concurrently(self, code_sections: list[str], max_workers: int) -> dict[str, EvaluationResult]:
        raise NotImplementedError("Not implemented")
    
    def evaluate_code_sections_sequentially(self, code_sections: list[str], num_retries: int) -> dict[str, EvaluationResult]:
        return {code_section: self.evaluate_code_section(code_section, num_retries) for code_section in code_sections}

    def evaluate_code_sections(self, code_section_min: int, code_section_max: int, num_retries: int = 3, do_concurrently: bool = False, max_workers: int = 5) -> dict[str, EvaluationResult]:
        sections_to_eval = self.codes_reader.get_section_keys(code_section_min, code_section_max)

        if do_concurrently:
            # TODO: add retries
            return self.evaluate_code_sections_concurrently(sections_to_eval, max_workers)
        else:
            return self.evaluate_code_sections_sequentially(sections_to_eval, num_retries)
    



if __name__ == "__main__":
    import logging 
    from test_projects_data import get_project

    logging.basicConfig(
        filename=f'logs/agent_{time.strftime("%Y%m%d_%H%M%S")}.log', 
        filemode='w',
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    
    project = get_project("60")
    agent = PlansAgent(project)
    result = agent.evaluate_code_sections(["134"])
    logging.info(f"Evaluation results: {result}")
    print(f"Evaluation results: {result}")
