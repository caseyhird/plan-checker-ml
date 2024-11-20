from fastapi import FastAPI
import logging
import sys
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from pydantic import BaseModel
from chat_agent import ChatAgent, Message
from eval_agent import EvaluationResult, EvalAgent
from db.supabase_client import SupabaseClient

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    stream=sys.stdout,
)

app = FastAPI()

origins = [
    "http://localhost:5173/",
    "http://localhost:5173",
    # TODO: fill in actual frontend URLs
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeProjectRequest(BaseModel):
    project_id: str
    template_id: str

class AnalyzeProjectResponse(BaseModel):
    code_section: str
    result: EvaluationResult

# TODO: how to choose sections?
@app.post("/analyze-project")
async def analyze_project(request: AnalyzeProjectRequest) -> list[AnalyzeProjectResponse]:
    print(f"Running analyze_project with project {request.project_id} and template {request.template_id}")

    try:
        client = SupabaseClient()
        project = client.get_project(request.project_id)
    except Exception as e:
        logging.error(f"Error getting project: {e}")
        raise e
    
    try:
        template = client.get_template(request.template_id)
    except Exception as e:
        logging.error(f"Error getting template: {e}")
        raise e
    
    try:
        agent = EvalAgent(project)
        result = agent.evaluate_template(template)
        logging.info(f"Processed project. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing project: {e}")
        raise e
    
    return [AnalyzeProjectResponse(code_section=code_section, result=section_result) for code_section, section_result in result.items()]


class ChatRequest(BaseModel):
    project_id: str
    section_id: str
    question: str
    message_history: list[Message]

class ChatResponse(BaseModel):
    answer: str

@app.post("/chat-project")
async def chat_project(request: ChatRequest) -> ChatResponse:
    logging.info(f"Running chat_project for request {request}")
    
    try:
        client = SupabaseClient()
        project = client.get_project(request.project_id)
    except Exception as e:
        logging.error(f"Error getting project: {e}")
        raise e
    
    try:
        agent = ChatAgent(project)
        answer = agent.chat(request.message_history, request.question, request.section_id)
    except Exception as e:
        logging.error(f"Error processing chat: {e}")
        raise e
    
    return ChatResponse(answer=answer)

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )