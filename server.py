from fastapi import FastAPI, File, UploadFile
from typing import List
import logging
import sys
from fastapi.middleware.cors import CORSMiddleware
from plan_checker import do_ml_plan_check, PlanAnalysisResult
from dotenv import load_dotenv
from utils import file_to_base64
import os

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

@app.post("/analyze-plans")
async def analyze_plans(files: List[UploadFile] = File(...)) -> PlanAnalysisResult:
    logging.info(f"Running analyze_plans with {len(files)} files")

    logging.info(f"Converting images to base64 ...")
    try:
        images_base64 = [await file_to_base64(file) for file in files]
    except Exception as e:
        logging.error(f"Error converting images to base64: {e}")
        raise e

    logging.info(f"Processing images ...")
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