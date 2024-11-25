from project import Project
from tables.district import District, DistrictID, EvaluationResult


class PDistrict(District):
    DISTRICT_NAME = DistrictID.P

    def evaluate(self, project: Project) -> EvaluationResult:
        raise NotImplementedError("PDistrict is not implemented")
