from pydantic import Field
from db.supabase_client import Project, TemplateItem, FinalAnswer, FinalAnswerStatus
from extraction_agent.extraction_agent import FinalAnswerResponse
from models.chat_model import AnthropicChatModel
from typing import Optional

APPLICABILITY_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

We are trying to check the following requirement for this project:
"{requirement}"

Before we go and read the plans, we want to check if this requirement is applicable to this project. Does this requirement apply and need to be checked?

Give your answer now:

"""

FINAL_DECISION_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

We are trying to check the following requirement for this project:
"{requirement}"

To help with this, we gave the following questions to some other agents on your team:
{questions}

These agents reviewed the plans and have given the following responses:
Answer: {answer}
Reasoning: {reasoning}
Recommendation: {recommendation}

Your job is to review these responses and give a final response to the status of this requirement. This answer will be reviewed by a senior planner, so you should also provide reasoning and sources for your answer.
Ultimately this should help the planner or the architect who submitted these plans to make a decision about whether this requirement is met and what, if anything, needs to be changed about the plans.

Give your answer now:

"""

class ApplicabilityResponse(FinalAnswerResponse):
    is_applicable: bool = Field(description="Whether the requirement is applicable to this project")

class DecisionAgent:
    def __init__(self, project: Project, template_item: TemplateItem):
        self.project = project
        self.template_item = template_item

    def check_applicability(self) -> tuple[bool, Optional[FinalAnswer]]:
        chat_model = AnthropicChatModel()
        response = chat_model.get_json_response(
            response_format=ApplicabilityResponse.model_json_schema(),
            message=APPLICABILITY_PROMPT.format(
                city=self.project.city,
                address=self.project.address,
                project_description=self.project.description,
                requirement=self.template_item.content,
            )
        )
        applicability_response = ApplicabilityResponse(**response)
        
        # If applicable, we don't need to make the final decision here
        if applicability_response.is_applicable:
            return True, None
        
        final_answer_response = FinalAnswerResponse(
            answer=applicability_response.answer,
            reasoning=applicability_response.reasoning,
            recommendation=applicability_response.recommendation,
        )
        return False, FinalAnswer(status=FinalAnswerStatus.NOT_APPLICABLE, **final_answer_response.model_dump())

    def make_decision(self, answer: FinalAnswerResponse) -> FinalAnswer:
        chat_model = AnthropicChatModel()
        response = chat_model.get_json_response(
            response_format=FinalAnswer.model_json_schema(),
            message=FINAL_DECISION_PROMPT.format(
                city=self.project.city,
                address=self.project.address,
                project_description=self.project.description,
                requirement=self.template_item.content,
                questions=self.template_item.question,
                answer=answer.answer,
                reasoning=answer.reasoning,
                recommendation=answer.recommendation,
            )
        )
        return FinalAnswer(**response)
