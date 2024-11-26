from typing import Callable
import logging
from eval.district import ComplianceStatus, District, DistrictID, EvaluationResult
from eval.rule import Rule
from models.chat_model import ChatModel

class RH1DDistrict(District):
    DISTRICT_NAME = DistrictID.RH_1D

    def evaluate(self, plans_model: ChatModel) -> dict[Rule, EvaluationResult]:
        return {
            Rule.HEIGHT: self._rule_evaluation(self._height_evaluation, plans_model),
            # Rule.BULK: self._bulk_evaluation(plans_model),
            Rule.FRONT_SETBACK: self._rule_evaluation(self._front_setback_evaluation, plans_model),
            Rule.REAR_YARD: self._rule_evaluation(self._rear_yard_evaluation, plans_model),
            Rule.SIDE_YARD: self._rule_evaluation(self._side_yard_evaluation, plans_model),
        }

    def _rule_evaluation(self, rule_function: Callable[[ChatModel], EvaluationResult], plans_model: ChatModel) -> EvaluationResult:
        logging.info(f"Evaluating {rule_function.__name__}")
        try:
            result = rule_function(plans_model)
            logging.info(f"Evaluation of {rule_function.__name__} complete")
            return result
        except Exception as e:
            logging.error(f"Error evaluating {rule_function.__name__}: {e}")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=[f"Error evaluating {rule_function.__name__}: {e}"])
        
    def _get_value_response_and_log(self, plans_model: ChatModel, question: str, previous_messages: list[dict] = []) -> str:
        logging.info(f"Getting value response for {question}")
        response = plans_model._get_value_response_and_log(question, previous_messages)
        logging.info(f"Got value response for {question}: {response}")
        return response

    ### START BUILDING STANDARDS ###

    # TODO: adjust for measurement and slope, 260 and 261
    def _height_evaluation(self, plans_model: ChatModel) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append("Evaluating height of dwelling and non-dwelling structures in plans")
        dwelling_height = plans_model._get_value_response_and_log("If these plans contain any Dwelling Unit, what is the height of the tallest Dwelling Unit in feet?")
        other_height = plans_model._get_value_response_and_log("If these plans contain any structure that is not a Dwelling Unit, what is the height of the tallest structure in feet?")
        
        dwelling_height = float(dwelling_height) if dwelling_height != "null" else None
        other_height = float(other_height) if other_height != "null" else None
        chain_of_thought.append(f"Dwelling height: {dwelling_height}, other height: {other_height}")
        
        if dwelling_height is None and other_height is None:
            chain_of_thought.append("Unable to find height of any structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if dwelling_height is not None and dwelling_height > 35:
            chain_of_thought.append(f"Dwelling Unit height is {dwelling_height} feet, which is greater than 35 feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        if other_height is not None and other_height > 40:
            chain_of_thought.append(f"Non-dwelling structure height is {other_height} feet, which is greater than 40 feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append("All structures under height limit")
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        

    def _bulk_evaluation(self, plans_model: ChatModel) -> EvaluationResult:
        raise NotImplementedError("RH1DDistrict bulk evaluation is not implemented")
    
    # TODO: consider legislated setbacks
    def _front_setback_evaluation(self, plans_model: ChatModel) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append(f"Evaluating front setback of structure in plans")
        front_setback = plans_model._get_value_response_and_log("What is the front setback of the structure in feet?")
        
        front_setback = float(front_setback) if front_setback != "null" else None
        chain_of_thought.append(f"Found front setback: {front_setback}")
        
        if front_setback is None:
            chain_of_thought.append("Unable to find front setback of structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        min_allowed_front_setback = 10
        if front_setback > min_allowed_front_setback:
            chain_of_thought.append(f"Front setback is {front_setback} feet, which is greater than the strictest requirement of {min_allowed_front_setback} feet")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        
        # check neighboring lots
        chain_of_thought.append(f"Checking neighboring lots for front setback requirements")
        left_question = "What is the front setback of the lot to the left in feet?"
        left_lot_front_setback = plans_model._get_value_response_and_log(left_question)
        # include previous message to avoid confusing left and right
        prev_messages = [{"role": "user", "content": left_question}, {"role": "assistant", "content": left_lot_front_setback}]
        right_lot_front_setback = plans_model._get_value_response_and_log("What is the front setback of the lot to the right in feet?", prev_messages)
        
        left_lot_front_setback = float(left_lot_front_setback) if left_lot_front_setback != "null" else None
        right_lot_front_setback = float(right_lot_front_setback) if right_lot_front_setback != "null" else None
        chain_of_thought.append(f"Left lot front setback: {left_lot_front_setback}, Right lot front setback: {right_lot_front_setback}")
        
        min_allowed_front_setback = min(left_lot_front_setback, right_lot_front_setback, min_allowed_front_setback)
        chain_of_thought.append(f"New minimum allowed front setback is {min_allowed_front_setback} feet")
        
        if front_setback > min_allowed_front_setback:
            chain_of_thought.append(f"Front setback is {front_setback} feet, which is greater than the minimum of {min_allowed_front_setback} feet")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append(f"Front setback is {front_setback} feet, which is less than the minimum of {min_allowed_front_setback} feet")
        return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
    
    def _rear_yard_evaluation(self, plans_model: ChatModel) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append(f"Evaluating rear yard of structure in plans")
        rear_yard_depth = plans_model._get_value_response_and_log("What is the depth of the rear yard in feet?")
        
        rear_yard_depth = float(rear_yard_depth) if rear_yard_depth != "null" else None
        chain_of_thought.append(f"Found rear yard depth: {rear_yard_depth}")
        
        if rear_yard_depth is None:
            chain_of_thought.append("Unable to find rear yard depth of structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if rear_yard_depth < 15:
            chain_of_thought.append(f"Rear yard depth is {rear_yard_depth} feet, which is less than the required minimum of 15 feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        # compare with total lot depth
        chain_of_thought.append(f"Checking total lot depth to compare with rear yard depth")
        total_lot_depth = plans_model._get_value_response_and_log("What is the depth of the entire lot in feet?")
        
        total_lot_depth = float(total_lot_depth) if total_lot_depth != "null" else None
        chain_of_thought.append(f"Found total lot depth: {total_lot_depth}")
        
        if total_lot_depth is None:
            chain_of_thought.append("Unable to find total lot depth of structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if rear_yard_depth < 0.3 * total_lot_depth:
            chain_of_thought.append(f"Rear yard depth is {rear_yard_depth} feet, which is less than 30% of the total lot depth of {total_lot_depth} feet")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append(f"Rear yard depth is {rear_yard_depth} feet, which is greater than 30% of the total lot depth of {total_lot_depth} feet")
        return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
    
    # Section 133
    # TODO: use 133.b and 133.c
    def _side_yard_evaluation(self, plans_model: ChatModel) -> EvaluationResult:
        chain_of_thought = []
        chain_of_thought.append(f"Evaluating lot width of structure in plans")
        lot_width = plans_model._get_value_response_and_log("What is the width of the entire lot in feet?")
        
        lot_width = float(lot_width) if lot_width != "null" else None
        chain_of_thought.append(f"Found lot width: {lot_width}")
        
        if lot_width is None:
            chain_of_thought.append("Unable to find lot width of structure in plans")
            return EvaluationResult(status=ComplianceStatus.UNKNOWN, chain_of_thought=chain_of_thought)
        
        if lot_width < 28:
            chain_of_thought.append(f"Lot width is {lot_width} feet, which is less than 28 feet, so no side yard is required")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
        
        left_question = "What is the width of the left side yard in feet?"
        left_side_yard_width = plans_model._get_value_response_and_log(left_question)
        prev_messages = [{"role": "user", "content": left_question}, {"role": "assistant", "content": left_side_yard_width}]
        right_side_yard_width = plans_model._get_value_response_and_log("What is the width of the right side yard in feet?", prev_messages)
        
        left_side_yard_width = float(left_side_yard_width) if left_side_yard_width != "null" else None
        right_side_yard_width = float(right_side_yard_width) if right_side_yard_width != "null" else None
        chain_of_thought.append(f"Left side yard width: {left_side_yard_width}, Right side yard width: {right_side_yard_width}")
        
        left_side_yard_width = 0.0 if left_side_yard_width is None else left_side_yard_width
        right_side_yard_width = 0.0 if right_side_yard_width is None else right_side_yard_width
        chain_of_thought.append(f"If side yards measurement can't be found, using 0.0. Left side yard width: {left_side_yard_width}, Right side yard width: {right_side_yard_width}")
        
        if lot_width < 31:
            chain_of_thought.append(f"Lot width is {lot_width}, which is between 28 and 31 feet")
            
            chain_of_thought.append("Checking that at least one side yard is 3 feet wide [133(a)(2)]")
            if left_side_yard_width < 3.0 and right_side_yard_width < 3.0:
                chain_of_thought.append("Both side yards are less than 3 feet wide, so side yard is not compliant")
                return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("Checking that the remaining lot width is at no more than 25 feet wide [133(a)(2)]")
            if lot_width - (left_side_yard_width + right_side_yard_width) > 25:
                chain_of_thought.append("Remaining lot width is greater than 25 feet, so side yard is not compliant")
                return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("Remaining lot width is less than 25 feet, so side yard is compliant")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
        if lot_width < 40:
            chain_of_thought.append(f"Lot width is {lot_width}, which is between 31 and 40 feet")
            chain_of_thought.append("Checking that both side yards are at least 3 feet wide [133(a)(3)]")
            if left_side_yard_width >= 3.0 and right_side_yard_width >= 3.0:
                chain_of_thought.append("Both side yards are at least 3 feet wide, so side yard is compliant")
                return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("At least one side yard is less than 3 feet wide, so side yard is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        if lot_width < 50:
            chain_of_thought.append(f"Lot width is {lot_width}, which is between 40 and 50 feet")
            chain_of_thought.append("Checking that both side yards are at least 4 feet wide [133(a)(4)]")
            if left_side_yard_width >= 4.0 and right_side_yard_width >= 4.0:
                chain_of_thought.append("Both side yards are at least 4 feet wide, so side yard is compliant")
                return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)
            
            chain_of_thought.append("At least one side yard is less than 4 feet wide, so side yard is not compliant")
            return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        chain_of_thought.append(f"Lot width is {lot_width}, which is greater than 50 feet")
        chain_of_thought.append("Checking that both side yards are at least 5 feet wide [133(a)(5)]")
        if left_side_yard_width >= 5.0 and right_side_yard_width >= 5.0:
            chain_of_thought.append("Both side yards are at least 5 feet wide, so side yard is compliant")
            return EvaluationResult(status=ComplianceStatus.COMPLIANT, chain_of_thought=chain_of_thought)

        chain_of_thought.append("At least one side yard is less than 5 feet wide, so side yard is not compliant")
        return EvaluationResult(status=ComplianceStatus.NON_COMPLIANT, chain_of_thought=chain_of_thought)
        
        
    ### END BUILDING STANDARDS ###