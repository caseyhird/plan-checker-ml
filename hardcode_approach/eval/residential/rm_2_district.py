from eval.zoning_district import ComplianceStatus, ZoningDistrict, ZoningDistrictID, EvaluationResult
from eval.residential.utils import front_setback_with_neighbors_and_global_min, rear_yard_depth_with_percentage_and_global_min
from eval.rule import Rule
from hardcode_approach.project import Project

class RM2District(ZoningDistrict):
    DISTRICT_NAME = ZoningDistrictID.RM_2

    def evaluate(self, project: Project) -> dict[Rule, EvaluationResult]:
        return {
            # Rule.HEIGHT: self._rule_evaluation(self._height_evaluation, project),
            # Rule.BULK: self._rule_evaluation(self._bulk_evaluation, project),
            Rule.FRONT_SETBACK: self._rule_evaluation(self._front_setback_evaluation, project),
            Rule.REAR_YARD: self._rule_evaluation(self._rear_yard_evaluation, project),
            Rule.SIDE_YARD: self._rule_evaluation(self._side_yard_evaluation, project),
        }
        
    ### START BUILDING STANDARDS ###

    # TODO: account for waivers, section 206. This will need to be way more sophisticated, e.g. section 261.1
    def _height_evaluation(self, project: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} height evaluation is not implemented")
    
    def _bulk_evaluation(self, project: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} bulk evaluation is not implemented")
    
    def _front_setback_evaluation(self, project: Project) -> EvaluationResult:
        return front_setback_with_neighbors_and_global_min(project, 10)
    
    def _rear_yard_evaluation(self, project: Project) -> EvaluationResult:
        return rear_yard_depth_with_percentage_and_global_min(project, 0.3, 15)
    
    def _side_yard_evaluation(self, _: Project) -> EvaluationResult:
        return EvaluationResult(status=ComplianceStatus.NOT_APPLICABLE, chain_of_thought=["Side yard is not required in RM-2 district"])
    
    # TODO: looks like we'll need this whole other document https://default.sfplanning.org/publications_reports/residential_design_guidelines.pdf
    def _residential_design_guidelines_evaluation(self, _: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} residential design guidelines evaluation is not implemented")
    
    def _front_setback_landscaping_and_permeability_evaluation(self, project: Project) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append(f"Front setback area is {project.front_setback_area} square feet")
        chain_of_thought.append(f"Permeable front setback area is {project.permeable_front_setback_area} square feet")
        chain_of_thought.append(f"Unpaved plant front setback area is {project.unpaved_plant_front_setback_area} square feet")
        
        if project.front_setback_area is None or project.permeable_front_setback_area is None or project.unpaved_plant_front_setback_area is None:
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=["Can't evaluate front setback landscaping and permeability without all three values"])
        
        if project.permeable_front_setback_area < 0.5 * project.front_setback_area:
            chain_of_thought.append("Permeable front setback area is less than 50% of the front setback area, so it is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        chain_of_thought.append("Permeable front setback area is at least 50% of the front setback area, this is compliant")
        
        if project.unpaved_plant_front_setback_area < 0.2 * project.front_setback_area:
            chain_of_thought.append("Unpaved plant front setback area is less than 20% of the front setback area, so it is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        chain_of_thought.append("Unpaved plant front setback area is at least 20% of the front setback area, this is compliant")
        
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
    
    # TODO: other rules
    
    ### END BUILDING STANDARDS ###
    ### START RESIDENTIAL STANDARDS AND USES ###
    
    def _usable_open_space_evaluation(self, _: Project) -> EvaluationResult:
        raise NotImplementedError(f"{self.DISTRICT_NAME} usable open space evaluation is not implemented")
    
    # TODO: other rules
    
    ### END RESIDENTIAL STANDARDS AND USES ###
    
    # TODO: other rules