from agent_approach.eval.agent import AgentResponse, Agent
from agent_approach.eval.project import Project
from agent_approach.eval.zone_retriever import ZoneInfo, ZoneRetriever

class ProjectEval:
    
    QUESTIONS = [
        "Does this project comply with relevant height limits?",
        "Does this project comply with relevant bulk limits?",
        "Does this project comply with relevant front setback requirements?",
        "Does this project comply with relevant rear yard requirements?",
        "Does this project comply with relevant side yard requirements?",
    ]
    
    def __init__(self, address: str, description: str, designs_file: str):
        zoning_info = self._get_zoning_info(address)
        self.project = Project(address=address, description=description, zoning_info=zoning_info)
        self.agent = Agent(self.project)

    def _get_zoning_info(self, address: str) -> ZoneInfo:
        zone_retriever = ZoneRetriever(address)
        return zone_retriever.get_zoning_info()

    # Use some hardcoded list of questions we set up (e.g. everything in the zoning tables)
    def evaluate_all_questions(self) -> dict[str, AgentResponse]:
        return {question: self.evaluate_question(question) for question in self.QUESTIONS}
    
    def evaluate_question(self, question: str) -> AgentResponse:
        return self.agent.evaluate(question)
