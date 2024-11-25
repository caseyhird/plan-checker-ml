from models.chat_model import ChatModel
from project import Project

class PlansRetriever:
    def __init__(self, plans_file: str):
        self.model = ChatModel()
        # preprocess plans file into images
        self.plans_file = plans_file
        
    def retrieve_info_from_plans(self, project: Project) -> Project:
        raise NotImplementedError("PlansRetriever is not implemented")
