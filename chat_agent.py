import logging
from models.chat_model import ChatModel
from db.supabase_client import Project
from knowledge_graph.retriever.retriever import Retriever
from openai.types.beta.thread_create_params import Message as OpenAIMessage
from pydantic import BaseModel
from prompts import CHAT_CONTEXT_RETRIEVER_PROMPT, CHAT_CONTEXT_PROMPT, RETRIEVAL_PROMPT

class Message(BaseModel):
    role: str
    content: str

class ChatAgent:
    def __init__(self, project: Project):
        self.project = project
        self.chat_model = ChatModel()
        self.retriever = Retriever("./codes/graph_embedder_output.graphml")
        
    def chat(self, message_history: list[Message], question: str, section_id: str) -> str:
        # upload project file
        file_url = self.project.file_urls[0]
        self.chat_model.upsert_file(file_url)
        
        # retrieve relevant context for latest question
        # TODO: incroporate message history into retrieval
        # retriever_question = CHAT_CONTEXT_RETRIEVER_PROMPT.format(question=question)
        retriever_question = RETRIEVAL_PROMPT.format(question=question, project_summary=self.project.to_string())
        logging.info(f"Retriever question: {retriever_question}")
        context = self.retriever.retrieve(retriever_question, section_id)
        logging.info(f"Retrieved context: {context}")
        
        # incorporate context into messages -- add as assistant message
        user_message = {
            "role": "user",
            "content": question,
        }
        assistant_message = {
            "role": "assistant",
            "content": CHAT_CONTEXT_PROMPT.format(context=context, project_summary=self.project.to_string()),
        }
        
        messages = message_history + [user_message, assistant_message]
        logging.info(f"Querying chat model with messages: {messages}")
        
        # call chat model
        answer, _ = self.chat_model.get_chat_response(messages)
        return answer
