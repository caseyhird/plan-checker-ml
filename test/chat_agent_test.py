from chat_agent import ChatAgent, Message
from db.supabase_client import Project, SupabaseClient

def test_chat_agent(project: Project, section_id: str, question: str, message_history: list[Message]):
    agent = ChatAgent(project)
    answer = agent.chat(message_history, question, section_id)
    logging.info(f"Answer: {answer}")

if __name__ == "__main__":
    from dotenv import load_dotenv
    import logging
    import sys
    
    load_dotenv()
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    project_id = "2537fe35-a901-4899-99e9-bd44d88fed1e"
    section_id = "145.1"
    question = "What exactly are the street frontage requirements in my project?"
    
    supabase = SupabaseClient()
    project = supabase.get_project(project_id)
    logging.info(f"Project: {project}")
    
    
    message_history = [
        Message(role="user", content=f"I'm working on this project in SF: {project.to_string()}. I want to know if this project complies with planning code section {section_id}?"),
        Message(role="assistant", content="Sure, I can help you with that. What specifically would you like to know?")
    ]
    
    test_chat_agent(project, section_id, question, message_history)