import asyncio
from typing import AsyncGenerator
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage as Message
from db.supabase_client import Project, Template

async def analyze_project_task(project: Project, template: Template) -> None:
    await asyncio.sleep(5)
    raise NotImplementedError("Not implemented")

class ChatRequest(BaseModel):
    messages: list[Message] = Field(..., description="All the messages of the conversation so far, including the last one sent by the user")

class ChatResponse(BaseModel):
    answer: str

async def stream_chat_task(request: ChatRequest) -> AsyncGenerator[str, None]:
    latest_message = request.messages[-1]
    for i in range(5):
        await asyncio.sleep(1)
        yield f"Chunk {i+1} of response to message {latest_message}\n"
