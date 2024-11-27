from eval.rule import EvaluationResult
from hardcode_approach.project import Project
from eval.zoning_district import ComplianceStatus

def front_setback_with_neighbors_and_global_min(project: Project, global_max_min: int) -> EvaluationResult:
    chain_of_thought = []
    chain_of_thought.append(f"Found front setback: {project.plans_info.front_setback}")
    
    if project.plans_info.front_setback is None:
        chain_of_thought.append("Unable to find front setback of structure in plans")
        return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
    
    min_allowed_front_setback = global_max_min
    if project.plans_info.front_setback > min_allowed_front_setback:
        chain_of_thought.append(f"Front setback is {project.plans_info.front_setback} feet, which is greater than the strictest requirement of {min_allowed_front_setback} feet")
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
    
    # check neighboring lots
    chain_of_thought.append(f"Checking neighboring lots for front setback requirements")
    chain_of_thought.append(f"Left lot front setback: {project.plans_info.left_lot_front_setback}, Right lot front setback: {project.plans_info.right_lot_front_setback}")
    
    min_allowed_front_setback = min(project.plans_info.left_lot_front_setback, project.plans_info.right_lot_front_setback, min_allowed_front_setback)
    chain_of_thought.append(f"Minimum allowed front setback is {min_allowed_front_setback} feet")
    
    if project.plans_info.front_setback > min_allowed_front_setback:
        chain_of_thought.append(f"Front setback is {project.plans_info.front_setback} feet, which is greater than the minimum of {min_allowed_front_setback} feet")
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
    
    chain_of_thought.append(f"Front setback is {project.plans_info.front_setback} feet, which is less than the minimum of {min_allowed_front_setback} feet")
    return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)


def rear_yard_depth_with_percentage_and_global_min(project: Project, percentage: float, global_min: int) -> EvaluationResult:
    chain_of_thought = []
    chain_of_thought.append(f"Found rear yard depth: {project.plans_info.rear_yard_depth}")
    
    if project.plans_info.rear_yard_depth is None:
        chain_of_thought.append("Unable to find rear yard depth of structure in plans")
        return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
    
    if project.plans_info.rear_yard_depth < global_min:
        chain_of_thought.append(f"Rear yard depth is {project.plans_info.rear_yard_depth} feet, which is less than the required minimum of {global_min} feet")
        return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
    
    # compare with total lot depth
    chain_of_thought.append(f"Checking total lot depth to compare with rear yard depth")
    chain_of_thought.append(f"Total lot depth: {project.plans_info.total_lot_depth}")
    
    if project.plans_info.total_lot_depth is None:
        chain_of_thought.append("Unable to find total lot depth of structure in plans")
        return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
    
    if project.plans_info.rear_yard_depth < percentage * project.plans_info.total_lot_depth:
        chain_of_thought.append(f"Rear yard depth is {project.plans_info.rear_yard_depth} feet, which is less than {percentage * 100}% of the total lot depth of {project.plans_info.total_lot_depth} feet")
        return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
    
    chain_of_thought.append(f"Rear yard depth is {project.plans_info.rear_yard_depth} feet, which is greater than {percentage * 100}% of the total lot depth of {project.plans_info.total_lot_depth} feet")
    return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
