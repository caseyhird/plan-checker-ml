from db.supabase_client import SupabaseClient
from server_tasks import analyze_project_task
import asyncio

async def test_analyze_project(project_id: str, template_id: str):
    supabase_client = SupabaseClient()
    project = supabase_client.get_project(project_id)
    template = supabase_client.get_template(template_id)

    await analyze_project_task(project, template)


if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    project_id = "11bb6960-3bb5-47bb-a25d-7913b91c1dba"
    template_id = "a6199824-32c2-47b4-a4a7-3650deaadb37"
    
    asyncio.run(test_analyze_project(project_id, template_id))
