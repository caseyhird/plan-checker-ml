from extraction_agent.text_agent import TextAgent, PageCheckResponse
from extraction_agent.pdf_handler import PDFDocument
from models.chat_model import AnthropicChatModel
import logging

FINAL_ANSWER_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

These plans were submitted as a PDF document. Some other agents on your team reviewed this document 1 page at a time and have given the following responses:
{page_responses}

Your job is to review these responses and give a final answer to the question(s) we are trying to answer.
Don't worry if some questions are unanswered -- if we are not able to get the necessary information from text alone, we will pass these plans on to the next part of the system where the images and drawings will be analyzed.

Here are the question(s) we are trying to answer:
{questions}

"""

class OrchestratorAgent:
    def __init__(self, pdf_path: str, city: str, address: str, project_description: str):
        self.pdf_document = PDFDocument(pdf_path)
        self.text_agent = TextAgent(pdf_path, city, address, project_description)
        self.city = city
        self.address = address
        self.project_description = project_description

    def answer_questions(self, questions: str) -> str:
        page_responses = []
        for page_num in range(self.pdf_document.num_pages):
            logging.info(f"Checking page {page_num} for answers")
            response = self.text_agent.check_page_for_answers(page_num, questions)
            logging.info(f"Response from page {page_num}: {response}")
            page_responses.append(response.response)
            if not response.should_continue:
                break
            
        chat_model = AnthropicChatModel()
        return chat_model.get_str_response(FINAL_ANSWER_PROMPT.format(
            city=self.city,
            address=self.address,
            project_description=self.project_description,
            page_responses=page_responses,
            questions=questions
        ))