import asyncio
from typing import AsyncGenerator
from pydantic import BaseModel, Field
from langchain_core.messages import BaseMessage as Message
from db.supabase_client import CompletedAnswer, AnswerBase, Project, SupabaseClient, Template
from decision_agent import DecisionAgent
from extraction_agent.extraction_agent import ExtractionAgent
import logging
import time

async def analyze_project_task(project: Project, template: Template) -> None:
    start_time = time.time()
    logging.info(f"Analyzing project {project.id} with template {template.id}")
    
    supabase_client = SupabaseClient()
    template_items = supabase_client.get_template_items(template.id)
    logging.info(f"Found {len(template_items)} template items in {time.time() - start_time} seconds")
    start_time = time.time()
    
    answer_objects = supabase_client.create_empty_answers([AnswerBase(template_item_id=template_item.id, project_id=project.id) for template_item in template_items])
    logging.info(f"Created {len(answer_objects)} empty answers in {time.time() - start_time} seconds")
    start_time = time.time()
    
    # TODO: handle non-atomic items
    extraction_agent = ExtractionAgent(project.file_urls[0], project.city, project.address, project.description)
    logging.info(f"Extraction agent created in {time.time() - start_time} seconds")
    start_time = time.time()
    # TODO: think about how to do multiple questions at once. Also concurrency
    # TODO: use full review
    # NOTE: maybe the way to do "applicability" type checks is just to put a step right here that checks the question using
    # only the project description
    
    for answer_object in answer_objects:
        await answer_template_item(answer_object, project, extraction_agent, supabase_client)
    
async def answer_template_item(empty_answer: AnswerBase, project: Project, extraction_agent: ExtractionAgent, supabase_client: SupabaseClient) -> None:
    start_time = time.time()
    template_item = supabase_client.get_template_item(empty_answer.template_item_id)
    logging.info(f"Template item {template_item.id} found in {time.time() - start_time} seconds")
    start_time = time.time()
    
    decision_agent = DecisionAgent(project, template_item)
    is_applicable, final_answer = decision_agent.check_applicability()
    logging.info(f"Checked applicability for template item {template_item.id} in {time.time() - start_time} seconds")
    start_time = time.time()
    
    # If the template item is not applicable, we don't need to extract anything
    if is_applicable:
        question_answer = extraction_agent.text_review(template_item.question)
        logging.info(f"Extracted answer for template item {template_item.id} in {time.time() - start_time} seconds")
        start_time = time.time()

        final_answer = decision_agent.make_decision(question_answer)
        logging.info(f"Made decision for template item {template_item.id} in {time.time() - start_time} seconds")
        start_time = time.time()
        
    # union of existing answer and final answer
    answer_object = CompletedAnswer(
        **empty_answer.model_dump(),
        **final_answer.model_dump()
    )
    supabase_client.update_answer(answer_object)
    logging.info(f"Updated answer for template item {template_item.id} and project {project.id} in {time.time() - start_time} seconds")

class ChatRequest(BaseModel):
    messages: list[Message] = Field(..., description="All the messages of the conversation so far, including the last one sent by the user")

class ChatResponse(BaseModel):
    answer: str

async def stream_chat_task(request: ChatRequest) -> AsyncGenerator[str, None]:
    latest_message = request.messages[-1]
    for i in range(5):
        await asyncio.sleep(1)
        yield f"Chunk {i+1} of response to message {latest_message}\n"
