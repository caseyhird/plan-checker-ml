from db.supabase_client import Project, TemplateItem, FinalAnswer
from extraction_agent.extraction_agent import FinalAnswerResponse
from models.chat_model import AnthropicChatModel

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

class DecisionAgent:
    def __init__(self, project: Project):
        self.project = project

    def make_decision(self, template_item: TemplateItem, answer: FinalAnswerResponse) -> FinalAnswer:
        chat_model = AnthropicChatModel()
        response = chat_model.get_json_response(
            response_format=FinalAnswer.model_json_schema(),
            message=FINAL_DECISION_PROMPT.format(
                city=self.project.city,
                address=self.project.address,
                project_description=self.project.description,
                requirement=template_item.content,
                questions=template_item.question,
                answer=answer.answer,
                reasoning=answer.reasoning,
                recommendation=answer.recommendation,
            )
        )
        return FinalAnswer(**response)
