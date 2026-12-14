from typing import Optional
from fastapi import BackgroundTasks, FastAPI
import logging
import sys
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from db.supabase_client import SupabaseClient
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from server_tasks import ChatRequest, ChatResponse, analyze_project_task, stream_chat_task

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
    "https://plan-checker-lri9ezkho-caseyhirds-projects.vercel.app/"
    "https://plan-checker-lri9ezkho-caseyhirds-projects.vercel.app"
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
    template_id: Optional[str] = None

class AnalyzeProjectResponse(BaseModel):
    message: str

@app.post("/analyze-project")
async def analyze_project(request: AnalyzeProjectRequest, background_tasks: BackgroundTasks) -> AnalyzeProjectResponse:
    print(f"Running analyze_project with project {request.project_id} and template {request.template_id}")

    try:
        client = SupabaseClient()
        project = client.get_project(request.project_id)
    except Exception as e:
        logging.error(f"Error getting project: {e}")
        raise e
    
    try:
        if request.template_id:
            template = client.get_template(request.template_id)
        else:
            # TODO: get default template based on address
            raise NotImplementedError("No template id provided")
    except Exception as e:
        logging.error(f"Error getting template: {e}")
        raise e
    
    # TODO: just for local demo since it seems like fastapi background can have trouble in dev env
    import asyncio
    asyncio.create_task(analyze_project_task(project, template))
    # background_tasks.add_task(analyze_project_task, project, template)
    return AnalyzeProjectResponse(message="Project analysis started")


@app.post("/stream-chat")
async def stream_chat(request: ChatRequest) -> ChatResponse:
    logging.info(f"Running stream chat for request {request}")
    return StreamingResponse(stream_chat_task(request), media_type="text/plain")

if __name__ == '__main__':
    import uvicorn
    # TODO: handle SSL in production
    uvicorn.run(
        "server:app",
        host="0.0.0.0", 
        port=80,
        reload = os.getenv('MODE') == 'development'
    )