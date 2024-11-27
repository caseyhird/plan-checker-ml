from abc import ABC, abstractmethod
from enum import Enum
from pydantic import BaseModel
from hardcode_approach.project import Project
from typing import Callable
import logging

class ComplianceStatus(Enum):
    COMPLIANT = "Compliant"
    NON_COMPLIANT = "Non-Compliant"
    UNKNOWN = "Unknown"
    NOT_APPLICABLE = "Not Applicable"

class EvaluationResult(BaseModel):
    status: ComplianceStatus
    chain_of_thought: list[str]

class ZoningDistrictID(Enum):
    P = "P"
    RH_1D = "RH-1D"
    RH_1 = "RH-1"
    RH_1S = "RH-1S"
    RH_2 = "RH-2"
    RH_3 = "RH-3"
    # TODO: add as we support new districts

class ZoningDistrict(ABC):
    DISTRICT_NAME: ZoningDistrictID
    
    @abstractmethod
    def evaluate(self, project: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} district is not implemented")
    
    def _rule_evaluation(self, rule_function: Callable[[Project], EvaluationResult], project: Project) -> EvaluationResult:
        logging.info(f"Evaluating {rule_function.__name__}")
        try:
            result = rule_function(project)
            logging.info(f"Evaluation of {rule_function.__name__} complete")
            return result
        except Exception as e:
            logging.error(f"Error evaluating {rule_function.__name__}: {e}")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=[f"Error evaluating {rule_function.__name__}: {e}"])



class ZoningDistrictFactory:
    @staticmethod
    def get_district(district_id: ZoningDistrictID) -> ZoningDistrict:
        raise NotImplementedError(f"{district_id} district is not implemented")