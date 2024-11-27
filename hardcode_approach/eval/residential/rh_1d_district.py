from eval.zoning_district import ComplianceStatus, ZoningDistrict, ZoningDistrictID, EvaluationResult
from eval.residential.utils import front_setback_with_neighbors_and_global_min, rear_yard_depth_with_percentage_and_global_min
from eval.rule import Rule
from hardcode_approach.project import Project

class RH1DDistrict(ZoningDistrict):
    DISTRICT_NAME = ZoningDistrictID.RH_1D

    def evaluate(self, project: Project) -> dict[Rule, EvaluationResult]:
        return {
            Rule.HEIGHT: self._rule_evaluation(self._height_evaluation, project),
            # Rule.BULK: self._bulk_evaluation(plans_model),
            Rule.FRONT_SETBACK: self._rule_evaluation(self._front_setback_evaluation, project),
            Rule.REAR_YARD: self._rule_evaluation(self._rear_yard_evaluation, project),
            Rule.SIDE_YARD: self._rule_evaluation(self._side_yard_evaluation, project),
        }

    ### START BUILDING STANDARDS ###

    # TODO: adjust for measurement and slope, 260 and 261
    def _height_evaluation(self, project: Project) -> EvaluationResult:
        chain_of_thought = []
        
        chain_of_thought.append(f"Found dwelling height: {project.plans_info.dwelling_unit_height}, non-dwelling height: {project.plans_info.non_dwelling_unit_height}")
        
        if project.plans_info.dwelling_unit_height is None and project.plans_info.non_dwelling_unit_height is None:
            chain_of_thought.append("Unable to find height of any structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if project.plans_info.dwelling_unit_height is not None and project.plans_info.dwelling_unit_height > 35:
            chain_of_thought.append(f"Dwelling Unit height is {project.plans_info.dwelling_unit_height} feet, which is greater than 35 feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        if project.plans_info.non_dwelling_unit_height is not None and project.plans_info.non_dwelling_unit_height > 40:
            chain_of_thought.append(f"Non-dwelling structure height is {project.plans_info.non_dwelling_unit_height} feet, which is greater than 40 feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append("All structures under height limit")
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        

    def _bulk_evaluation(self, project: Project) -> EvaluationResult:
        raise NotImplementedError("RH1DDistrict bulk evaluation is not implemented")
    
    # TODO: consider legislated setbacks
    def _front_setback_evaluation(self, project: Project) -> EvaluationResult:
        return front_setback_with_neighbors_and_global_min(project, 10)
    
    def _rear_yard_evaluation(self, project: Project) -> EvaluationResult:
        return rear_yard_depth_with_percentage_and_global_min(project, 0.3, 15)
    
    # Section 133
    # TODO: use 133.b and 133.c
    def _side_yard_evaluation(self, project: Project) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append(f"Lot width: {project.plans_info.lot_width}")
        
        if project.plans_info.lot_width is None:
            chain_of_thought.append("Unable to find lot width of structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if project.plans_info.lot_width < 28:
            chain_of_thought.append(f"Lot width is {project.plans_info.lot_width} feet, which is less than 28 feet, so no side yard is required")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append(f"Left side yard width: {project.plans_info.left_side_yard_width}, Right side yard width: {project.plans_info.right_side_yard_width}")
        
        if project.plans_info.lot_width < 31:
            chain_of_thought.append(f"Lot width is {project.plans_info.lot_width}, which is between 28 and 31 feet")
            
            chain_of_thought.append("Checking that at least one side yard is 3 feet wide [133(a)(2)]")
            if project.plans_info.left_side_yard_width < 3.0 and project.plans_info.right_side_yard_width < 3.0:
                chain_of_thought.append("Both side yards are less than 3 feet wide, so side yard is not compliant")
                return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("Checking that the remaining lot width is at no more than 25 feet wide [133(a)(2)]")
            if project.plans_info.lot_width - (project.plans_info.left_side_yard_width + project.plans_info.right_side_yard_width) > 25:
                chain_of_thought.append("Remaining lot width is greater than 25 feet, so side yard is not compliant")
                return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("Remaining lot width is less than 25 feet, so side yard is compliant")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
        if project.plans_info.lot_width < 40:
            chain_of_thought.append(f"Lot width is {project.plans_info.lot_width}, which is between 31 and 40 feet")
            chain_of_thought.append("Checking that both side yards are at least 3 feet wide [133(a)(3)]")
            if project.plans_info.left_side_yard_width >= 3.0 and project.plans_info.right_side_yard_width >= 3.0:
                chain_of_thought.append("Both side yards are at least 3 feet wide, so side yard is compliant")
                return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("At least one side yard is less than 3 feet wide, so side yard is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        if project.plans_info.lot_width < 50:
            chain_of_thought.append(f"Lot width is {project.plans_info.lot_width}, which is between 40 and 50 feet")
            chain_of_thought.append("Checking that both side yards are at least 4 feet wide [133(a)(4)]")
            if project.plans_info.left_side_yard_width >= 4.0 and project.plans_info.right_side_yard_width >= 4.0:
                chain_of_thought.append("Both side yards are at least 4 feet wide, so side yard is compliant")
                return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("At least one side yard is less than 4 feet wide, so side yard is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append(f"Lot width is {project.plans_info.lot_width}, which is greater than 50 feet")
        chain_of_thought.append("Checking that both side yards are at least 5 feet wide [133(a)(5)]")
        if project.plans_info.left_side_yard_width >= 5.0 and project.plans_info.right_side_yard_width >= 5.0:
            chain_of_thought.append("Both side yards are at least 5 feet wide, so side yard is compliant")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)

        chain_of_thought.append("At least one side yard is less than 5 feet wide, so side yard is not compliant")
        return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
    ### END BUILDING STANDARDS ###
    
    # TODO: other rules