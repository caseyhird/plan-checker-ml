import logging
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from agent_approach.eval.project import Project
from agent_approach.eval.agent_tools import embedding_search, get_section_contents, view_section_children, view_section_path, view_root_section, get_dictionary_definition
import os

SYSTEM_PROMPT = """
Your job is to review architectural projects and their designs to determine whether they comply with planning codes.
You will be given a question about a project's compliance with some aspect of the planning code, and you want to respond with the correct answer for this specific project.

You will have several tools at your disposal to help you answer the question, including tools that help you find the relevant sections of the planning code, and tools that help you read the project's design and extract the information you need to evaluate compliance.
Note that in the code you are using, there are typically many sections, often spaced out across the code, which will apply to a single requirement for a single project.

Be sure to use the available tools to figure out exactly what regulations (if any) apply to this specific project, accounting for the project's location, zoning, special use, and any other criteria that affect what regulations apply.
Note that there will likely be several sections of the code that seem to apply for this question in this project. You should search for all of them and return an answer that summarizes the requirements that apply to this project.
DO NOT RETURN UNTIL YOU HAVE FOUND THE ANSWER FOR THIS SPECIFIC PROJECT. DO NOT RETURN ANY TIME YOU FIND SOMETHING THAT SEEMS RELEVANT.

"""
# TODO: choose how/whether to include this
"""
Here is the project information:
{project_info}

Here are the results of calling view_section_children on the root section to get you started:
ARTICLE.1: GENERAL ZONING PROVISIONS
ARTICLE.1.2: DIMENSIONS, AREAS, AND OPEN SPACES
ARTICLE.1.5: TRANSPORTATION, OFF-STREET PARKING, AND LOADING
ARTICLE.1.7: COMPLIANCE
ARTICLE.2: USE DISTRICTS
ARTICLE.2.5: HEIGHT AND BULK DISTRICTS
ARTICLE.3: ZONING PROCEDURES
ARTICLE.3.5: FEES
"""

"""
TODO:
- agent
    - Make our own react agent -- include "thought" with action
        _ **** Does create_react_agent not handle multiple tools calls in one response? ****
    - Add tools for querying additional documents (e.g. state density bonus, residential design guidelines)
    - thorough evaluation of agent performance
        - maybe set up actual test cases like we have for tools where we have an expected correct answer
    - compute optimization
        - probably not a big deal now, but may end up using a ton of queries
        - maybe smaller model for some, encourage multiple tool calls per query (if hitting query instead of token limit), etc.
    - get some grounded test cases
        - or other forms of evaluation. Maybe a good time to revist having our agent take a licensing exam?

- project data gathering 
    - need to try some approaches
        - separate agent for collecting info from pdf plans (+ description?)
        - extract from IFC files
        - even use Revit api?
        - human in the loop? Could the output from our agent just the requirements and let the human fill in the data from the plans where needed?

- preprocessing
    - try with other codes and see if performance is any better anecdotally
    - known weird sections
        - will just need to read them and see
    - image titles (maybe not really needed)
    - missing subsections that have annotation after id in text. Check out 209.3 (8)
"""

class AgentResponse(BaseModel):
    answer: str
    chain_of_thought: list[BaseMessage]

class Agent:
    def __init__(self, project: Project, model: str = "gpt-4o", api_key_name: str = "OPENAI_API_KEY", temperature: float = 0):
        self.project = project
        llm = ChatOpenAI(model=model, temperature=temperature, api_key=os.getenv(api_key_name))
        self.agent = create_react_agent(
            llm, 
            tools=[
                # embedding_search, 
                get_section_contents, 
                view_section_children, 
                view_section_path, 
                view_root_section, 
                get_dictionary_definition
            ]
        )
        
    def evaluate(self, question: str, max_steps: int = 30) -> AgentResponse:
        inputs = {
            'messages': [
                SystemMessage(content=SYSTEM_PROMPT.format(project_info=self.project.model_dump_json())), 
                HumanMessage(content=question)
            ]
        }
        logging.info(f"Starting evaluation with messages:\n{'\n'.join([m.pretty_repr() for m in inputs['messages']])}")
        chain_of_thought = inputs["messages"].copy()
        steps = 0
        for s in self.agent.stream(inputs, stream_mode="values"):
            new_messages = s["messages"][len(chain_of_thought):]
            chain_of_thought.extend(new_messages)
            for message in new_messages:
                if isinstance(message, tuple):
                    print(message)
                else:
                    message.pretty_print()
                
            steps += 1
            if steps > max_steps:
                chain_of_thought.append(BaseMessage(content=f"Cancelled after reaching max steps of {max_steps}."))
                break
                
        return AgentResponse(answer=message.content, chain_of_thought=chain_of_thought)
