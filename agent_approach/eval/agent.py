from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from agent_approach.eval.project import Project
from agent_approach.eval.agent_tools import embedding_search, get_section_contents, view_section_children, view_section_descendants, view_section_path, view_root_section, get_dictionary_definition
import os

SYSTEM_PROMPT = """
Your job is to review architectural projects and their designs to determine whether they comply with planning codes.
You will be given a question about a project's compliance with some aspect of the planning code, and you want to respond with the correct answer for this specific project.

You will have several tools at your disposal to help you answer the question, including tools that help you find the relevant sections of the planning code, and tools that help you read the project's design and extract the information you need to evaluate compliance.
Be sure to use these tools to figure out exactly what regulations (if any) apply to the specific project, whether this project has sufficient information to evaluate compliance, and whether the project complies with the regulations.
"""

class AgentResponse(BaseModel):
    answer: str
    chain_of_thought: list[BaseMessage]

class Agent:
    def __init__(self, project: Project, model: str = "gpt-4o-mini", api_key_name: str = "OPENAI_API_KEY", temperature: float = 0):
        self.project = project
        llm = ChatOpenAI(model=model, temperature=temperature, api_key=os.getenv(api_key_name))
        # TODO: add embedding_search tool
        self.agent = create_react_agent(llm, tools=[get_section_contents, view_section_children, view_section_descendants, view_section_path, view_root_section, get_dictionary_definition])
        
    def evaluate(self, question: str, max_steps: int = 10) -> AgentResponse:
        inputs = {'messages': [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=question)]}
        chain_of_thought = []
        steps = 0
        for s in self.agent.stream(inputs, stream_mode="values"):
            message = s["messages"][-1]
            chain_of_thought.append(message)
            if isinstance(message, tuple):
                print(message)
            else:
                message.pretty_print()
                
            steps += 1
            if steps > max_steps:
                chain_of_thought.append(BaseMessage(content=f"Cancelled after reaching max steps of {max_steps}."))
                break
                
        return AgentResponse(answer=message.content, chain_of_thought=chain_of_thought)
