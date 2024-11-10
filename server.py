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

class AnalyzeProjectResponse(BaseModel):
    code_section: str
    result: EvaluationResult

@app.post("/analyze-project")
async def analyze_project(project: Project) -> list[AnalyzeProjectResponse]:
    print(f"Running analyze_project with {project}")

    # TODO: actually select sections
    code_section = "134"

    try:
        agent = PlansAgent(project)
        result = agent.evaluate_code_sections([code_section])
        logging.info(f"Processed project. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing project: {e}")
        raise e

    return [AnalyzeProjectResponse(code_section=code_section, result=result[code_section])]

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )