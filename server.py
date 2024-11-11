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
    code_sections = ['149*', '148', '149', '150', '151', '152', '151.1', '152.2', '153', '152.1', '154', '155.1', '155', '155.5', '155.2', '158', '159', '155.4', '162', '163', '164', '155.3', '156', '166', '165', '170', '161', '167', '169', '171', '173', '174', '172', '175.1', '175', '175.2', '175.3', '175.4', '175.5', '175.8', '175.7', '177', '175.9', '175.6', '178', '176', '179.1', '180', '179', '183.1', '182', '184', '183', '185', '186.1', '187', '186.3', '186.2', '186', '187.1', '189', '187.2', '181', '187.3', '188', '193', '191', '190', '192']

    try:
        agent = PlansAgent(project)
        result = agent.evaluate_code_sections(code_sections)
        logging.info(f"Processed project. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing project: {e}")
        raise e
    
    response = [AnalyzeProjectResponse(code_section=code_section, result=section_result) for code_section, section_result in result.items()]
    
    # TODO: this is straight up cheese
    # record_results_cheesy(response, project, code_sections)

    return response

def record_results_cheesy(response: list[AnalyzeProjectResponse], project: Project, code_sections: list[str]):
    import time
    import json
    filename = f"example_results_{project.address.split(' ')[0]}_{time.strftime('%Y-%m-%d_%H-%M-%S')}_sections_{code_sections[0]}_through_{code_sections[-1]}.json"
    with open(filename, "w") as f:
        r = [r.model_dump() for r in response]
        json.dump(r, f)

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )