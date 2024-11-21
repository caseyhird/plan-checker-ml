import json
import asyncio
from db.supabase_client import SupabaseClient, Project, Template
from eval_agent import EvalAgent
import logging

async def analyze_project_task(project: Project, template: Template) -> None:
    await asyncio.sleep(5)
    
    try:
        agent = EvalAgent(project)
        result = agent.evaluate_template(template)
        logging.info(f"Processed project. Result: {result}")
    except Exception as e:
        logging.error(f"Error processing project: {e}")
        raise e
    
    # serialize result
    result_dict = {}
    for code_section, section_result in result.items():
        result_dict[code_section] = section_result.model_dump()
    result_str = json.dumps(result_dict)

    # record results in db
    client = SupabaseClient()
    client.update_project(project.id, result_str)
