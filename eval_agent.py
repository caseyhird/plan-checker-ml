from typing import Union
from pydantic import BaseModel
from knowledge_graph.retriever.retriever import Retriever
from prompts import APPLICABILITY_JSON_EXAMPLE, APPLICABILITY_PROMPT, COT_PROMPT, FORMAT_PROMPT
from db.supabase_client import Project, Template, TemplateSection
from enum import Enum
from models.chat_model import ChatModel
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
    comment: str
    applies: bool
    complies: bool | None
    recommendation: str | None
    summary: str
    code_source: str | None
    project_source: str | None
    page_number: int | None

# TODO: better typing here
class EvaluationResult(BaseModel):
    type: str
    result: Union[ApplicabilityResult, list[RequirementResult], str]

class EvalAgent:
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

    def check_requirements(self, section_number: str, section_title: str, use_file: bool = True) -> ApplicabilityResult:
        if use_file:
            try:
                file_url = self.project.file_urls[0]
                file_id = self.chat_model.upsert_file(file_url)
            except Exception as e:
                raise Exception(f"Error upserting file for project {self.project.id}: {e}")

        # TODO: cleanup multiple messages
        question = f"Is this project compliant with SF Planning Code regulations on \"{section_title}\"?"

        retrieved_context = self.retriever.retrieve(question=question, start_node_id=section_number)
        project_summary = self.project.to_string()

        cot_prompt = COT_PROMPT.format(question=question, retrieved_context=retrieved_context, project_summary=project_summary, file_id=file_id)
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
    def evaluate_code_section(self, section_id: str, section_title: str, num_retries: int) -> EvaluationResult:
        def try_evaluate():
            try:
                applicability_result = self.check_applicability(section_id, ApplicabilityType.FUNDAMENTAL)
                if not applicability_result.applicable:
                    return EvaluationResult(type="applicability", result=applicability_result)

                specified_applicability_result = self.check_applicability(section_id, ApplicabilityType.SPECIFIED)
                if not specified_applicability_result.applicable:
                    return EvaluationResult(type="applicability", result=specified_applicability_result)
                
                requirements_result = self.check_requirements(section_id, section_title)
                return EvaluationResult(type="requirements", result=requirements_result)
            except Exception as e:
                # TODO: may not want in prod
                import traceback
                logging.error(f"Error evaluating code section {section_id}: {e}")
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
    
    def evaluate_code_sections_concurrently(self, sections: list[TemplateSection], max_workers: int) -> dict[str, EvaluationResult]:
        raise NotImplementedError("Not implemented")
    
    def evaluate_code_sections_sequentially(self, sections: list[TemplateSection], num_retries: int) -> dict[str, EvaluationResult]:
        return {section.id: self.evaluate_code_section(section.id, section.title, num_retries) for section in sections}

    def evaluate_template(self, template: Template, num_retries: int = 3, do_concurrently: bool = False, max_workers: int = 5) -> dict[str, EvaluationResult]:
        if template.type == "test":
            sections = template.template
        else:
            raise ValueError(f"Unknown template type: {template.type}")
        
        if do_concurrently:
            # TODO: add retries
            return self.evaluate_code_sections_concurrently(sections, max_workers)
        else:
            return self.evaluate_code_sections_sequentially(sections, num_retries)