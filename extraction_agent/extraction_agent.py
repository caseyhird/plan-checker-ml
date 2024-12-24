from pydantic import BaseModel, Field
from extraction_agent.text_agent import PageCheckResponse, TextAgent
from extraction_agent.pdf_handler import PDFDocument
from extraction_agent.vision_agent import VisionAgent
from models.chat_model import AnthropicChatModel
import logging

FINAL_ANSWER_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

These plans were submitted as a PDF document. Some other agents on your team reviewed this document 1 page at a time and have given the following responses:
{page_responses}

Your job is to review these responses and give a final answer to the question(s) we are trying to answer. This answer will be reviewed by a senior planner, so you should also provide reasoning and sources for your answer.
Don't worry if some questions are unanswered -- if we are not able to get the necessary information from text alone, we will pass these plans on to the next part of the system where the images and drawings will be analyzed.

Here are the question(s) we are trying to answer:
{questions}

"""

class FinalAnswerResponse(BaseModel):
    answer: str = Field(description="The final answer to the question(s)")
    reasoning: str = Field(description="The reasoning steps that led to the answer, including any sources used (e.g. page numbers or quotes)")
    recommendation: str = Field(description="Recommendations for the project, e.g. no further action, review by senior planner, or adding details to the plans")

class ExtractionAgent:
    def __init__(self, pdf_path: str, city: str, address: str, project_description: str):
        self.pdf_document = PDFDocument(pdf_path)
        self.text_agent = TextAgent(pdf_path, city, address, project_description)
        self.city = city
        self.address = address
        self.project_description = project_description
        
    def _text_review_impl(self, questions: str) -> dict[int, PageCheckResponse]:
        # TODO: add concurrency and error handling
        page_text_responses: dict[int, PageCheckResponse] = {}
        for page_num in range(self.pdf_document.num_pages):
            logging.info(f"Checking page {page_num} for answers")
            response = self.text_agent.check_page(page_num, questions)
            logging.info(f"Response from page {page_num}: {response}")
            page_text_responses[page_num] = response
            if not response.next_page:
                break
        return page_text_responses

    def text_review(self, questions: str) -> FinalAnswerResponse:
        page_text_responses = self._text_review_impl(questions)
        page_responses_str = ""
        for page_num, response in page_text_responses.items():
            page_responses_str += f"Page {page_num} text response: {response.response}\n"

        chat_model = AnthropicChatModel()
        response = chat_model.get_json_response(
            response_format=FinalAnswerResponse.model_json_schema(),
            message=FINAL_ANSWER_PROMPT.format(
                city=self.city,
                address=self.address,
                project_description=self.project_description,
                page_responses=page_responses_str,
                questions=questions
            )
        )
        return FinalAnswerResponse(**response)

    def full_review(self, questions: str) -> FinalAnswerResponse:
        page_text_responses = self._text_review_impl(questions)
        should_check_images = page_text_responses[self.pdf_document.num_pages - 1].next_page

        # If we did not stop early, review images
        page_image_responses: dict[int, str] = {}
        if should_check_images:
            logging.info("Reviewing images")
            image_page_nums = [page_num for page_num, response in page_text_responses.items() if response.review_image]
            for image_page_num in image_page_nums:
                logging.info(f"Reviewing image on page {image_page_num}")
                pdf_page = self.pdf_document.get_page(image_page_num)
                vision_agent = VisionAgent(pdf_page)
                response = vision_agent.answer_question(questions, self.project_description)
                logging.info(f"Response from page {image_page_num}: {response}")
                page_image_responses[image_page_num] = response
            
        page_responses_str = ""
        for page_num in range(self.pdf_document.num_pages):
            page_responses_str += f"Page {page_num} text response: {page_text_responses[page_num].response}\n"
            if page_num in page_image_responses:
                page_responses_str += f"Page {page_num} image response: {page_image_responses[page_num]}\n"
        logging.info(f"Page responses: {page_responses_str}")
        
        chat_model = AnthropicChatModel()
        return chat_model.get_json_response(
            response_format=FinalAnswerResponse.model_json_schema(),
            message=FINAL_ANSWER_PROMPT.format(
                city=self.city,
                address=self.address,
                project_description=self.project_description,
                page_responses=page_responses_str,
                questions=questions
            )
        )
