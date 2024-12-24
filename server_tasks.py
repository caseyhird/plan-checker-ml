import asyncio
from typing import AsyncGenerator
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage as Message
from db.supabase_client import Answer, Project, SupabaseClient, Template
from decision_agent import DecisionAgent
from extraction_agent.extraction_agent import ExtractionAgent
import logging

async def analyze_project_task(project: Project, template: Template) -> None:
    logging.info(f"Analyzing project {project.id} with template {template.id}")
    supabase_client = SupabaseClient()
    template_items = supabase_client.get_template_items(template.id)
    logging.info(f"Found {len(template_items)} template items")
    # TODO: for non-atomic items, we need to figure out what the requirements/questions are
    extraction_agent = ExtractionAgent(project.file_urls[0], project.city, project.address, project.description)
    # TODO: think about how to do multiple questions at once. Also concurrency
    # TODO: use full review
    # NOTE: maybe the way to do "applicability" type checks is just to put a step right here that checks the question using
    # only the project description
    question_answers = [extraction_agent.text_review(template_item.question) for template_item in template_items]
    logging.info(f"Found {len(question_answers)} answers")
    decision_agent = DecisionAgent(project)
    final_answers = [
        decision_agent.make_decision(template_item, question_answer)
        for template_item, question_answer in zip(template_items, question_answers)
    ]
    answer_objects = [
        Answer(
            project_id=project.id,
            template_item_id=template_item.id,
            **final_answer.model_dump()
        )
        for template_item, final_answer in zip(template_items, final_answers)
    ]
    created_answers = supabase_client.create_answers(answer_objects)
    logging.info(f"Created {len(created_answers)} answers")

class ChatRequest(BaseModel):
    messages: list[Message] = Field(..., description="All the messages of the conversation so far, including the last one sent by the user")

class ChatResponse(BaseModel):
    answer: str

async def stream_chat_task(request: ChatRequest) -> AsyncGenerator[str, None]:
    latest_message = request.messages[-1]
    for i in range(5):
        await asyncio.sleep(1)
        yield f"Chunk {i+1} of response to message {latest_message}\n"
