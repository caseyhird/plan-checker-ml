from abc import ABC, abstractmethod
from enum import Enum

from pydantic import BaseModel

from project import Project

class ComplianceStatus(Enum):
    COMPLIANT = "Compliant"
    NON_COMPLIANT = "Non-Compliant"
    UNKNOWN = "Unknown"
    NOT_APPLICABLE = "Not Applicable"

class EvaluationResult(BaseModel):
    status: ComplianceStatus
    chain_of_thought: list[str]

class DistrictID(Enum):
    P = "P"
    RH_1D = "RH-1D"
    RH_1 = "RH-1"
    RH_1S = "RH-1S"
    RH_2 = "RH-2"
    RH_3 = "RH-3"
    # TODO: add as we support new districts

class District(ABC):
    DISTRICT_NAME: DistrictID
    
    @abstractmethod
    def evaluate(self, project: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} district is not implemented")


class DistrictFactory:
    @staticmethod
    def get_district(district_id: DistrictID) -> District:
        raise NotImplementedError(f"{district_id} district is not implemented")
