from fastapi import FastAPI, File, UploadFile
from typing import List
import logging
import sys
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from agent import PlansAgent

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

class ProjectInfo(BaseModel):
    address: str
    description: str
    zoning_districts: List[str]
    height_bulk_districts: List[str]
    special_use_districts: List[str]
    plans_file: UploadFile = File(...)

@app.post("/analyze-project")
async def analyze_project(project_info: ProjectInfo) -> PlanAnalysisResult:
    logging.info(f"Running analyze_project with {project_info}")

    try:
        result = await do_ml_plan_check(images_base64)
        logging.info(f"Processed images. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing images: {e}")
        raise e
    return result

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )