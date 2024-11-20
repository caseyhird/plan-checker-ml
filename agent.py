from typing import Union
from pydantic import BaseModel
from knowledge_graph.retriever.retriever import Retriever
from prompts import APPLICABILITY_JSON_EXAMPLE, APPLICABILITY_PROMPT, COT_PROMPT, FORMAT_PROMPT
from project import Project
from enum import Enum
from knowledge_graph.plan_review_model import ChatModel
from code_applicability_assessor import CodeApplicabilityAssessor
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
    applies: bool
    complies: bool | None
    reason: str
    code_source: str | None
    project_source: str | None
    page_number: int | None

# TODO: better typing here
class EvaluationResult(BaseModel):
    type: str
    result: Union[ApplicabilityResult, list[RequirementResult], str]

class PlansAgent:
    def __init__(self, project: Project):
        self.code_applicability_assessor = CodeApplicabilityAssessor()
        self.project = project
        self.chat_model = ChatModel()
        self.retriever = Retriever("./codes/graph_embedder_output.graphml")

    def check_applicability(self, section_number: str, applicability_type: ApplicabilityType) -> ApplicabilityResult:
        if applicability_type == ApplicabilityType.FUNDAMENTAL:
            criteria = self.code_applicability_assessor.get_section(section_number, self.code_applicability_assessor.Part.FUNDAMENTAL_APPLICABILITY)
        else:
            criteria = self.code_applicability_assessor.get_section(section_number, self.code_applicability_assessor.Part.SPECIFIED_APPLICABILITY)
        
        if criteria is None:
            return ApplicabilityResult(applicable=True, is_waived=False, explanation=f"No applicability criteria for section {section_number}.")
        
        prompt = APPLICABILITY_PROMPT.format(code_section=section_number, criteria=criteria, project_summary=self.project.to_string(), applicability_json_example=APPLICABILITY_JSON_EXAMPLE)
        json_response = self.chat_model.get_json_response(prompt)
        try:
            return ApplicabilityResult(**json_response)
        except Exception as e:
            raise Exception(f"Error parsing applicability result {json_response} for section {section_number}: {e}")

    def check_requirements(self, section_number: str, use_file: bool = True) -> ApplicabilityResult:
        if use_file:
            file_id = self.chat_model.upsert_file(self.project.file_path)

        # TODO: cleanup multiple messages

        retrieved_context = self.retriever.retrieve(section_number)
        project_summary = self.project.to_string()

        cot_prompt = COT_PROMPT.format(code_section=section_number, retrieved_context=retrieved_context, project_summary=project_summary, file_id=file_id)
        logging.info(f"COT prompt: {cot_prompt}")
        cot_response, _ = self.chat_model.get_str_response(cot_prompt)
        logging.info(f"COT response: {cot_response}")

        prev_messages = [
            {"role": "user", "content": cot_prompt},
            {"role": "assistant", "content": cot_response},
        ]

        format_prompt = FORMAT_PROMPT
        json_response = self.chat_model.get_json_response(format_prompt, prev_messages)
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
                # TODO: may not want in prod
                import traceback
                logging.error(f"Error evaluating code section {code_section}: {e}")
                logging.error(f"Traceback: {traceback.format_exc()}")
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

    def evaluate_code_sections(self, code_sections: list[str], num_retries: int = 3, do_concurrently: bool = False, max_workers: int = 5) -> dict[str, EvaluationResult]:
        if do_concurrently:
            # TODO: add retries
            return self.evaluate_code_sections_concurrently(code_sections, max_workers)
        else:
            return self.evaluate_code_sections_sequentially(code_sections, num_retries)