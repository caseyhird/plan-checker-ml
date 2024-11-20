from fastapi import FastAPI
import logging
import sys
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from pydantic import BaseModel
from agent import EvaluationResult, PlansAgent
from project import Project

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
    project: Project
    code_section_min: int
    code_section_max: int

class AnalyzeProjectResponse(BaseModel):
    code_section: str
    result: EvaluationResult

# TODO: how to choose sections?
@app.post("/analyze-project")
async def analyze_project(request: AnalyzeProjectRequest) -> list[AnalyzeProjectResponse]:
    print(f"Running analyze_project with {request.project} and code sections {request.code_section_min} through {request.code_section_max}")

    try:
        agent = PlansAgent(request.project)
        result = agent.evaluate_code_sections(request.code_section_min, request.code_section_max)
        logging.info(f"Processed project. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing project: {e}")
        raise e
    
    return [AnalyzeProjectResponse(code_section=code_section, result=section_result) for code_section, section_result in result.items()]

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )