from pydantic import BaseModel, Field
from models.chat_model import AnthropicChatModel
from extraction_agent.pdf_handler import PDFDocument

AGENT_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

These plans were submitted as a PDF document with {num_pages} pages. 
We are currently reviewing the text of each page one at a time. At each page, if we have not yet fully answered our questions, we will move on to the next page. If we finish the text of all the pages, we will move on to the next part of the system where we will review this page visually using a multi-modal vision language model.
Don't worry if some questions are unanswered -- if we are not able to get the necessary information from text alone, we will pass these plans on to the next part of the system where the images and drawings will be analyzed.

Here are all the text elements from page {current_page} of the plans, along with the bounding box where that text is located (bounding boxes are (x0, y0, x1, y1) where (x0, y0) gives the top-left corner of the box. The top left corner of the page is at (0, 0)).

{text_elements}

Here are the question(s) we are trying to answer:
{questions}

"""

class PageCheckResponse(BaseModel):
    next_page: bool = Field(description="Whether we should continue to the next page")
    review_image: bool = Field(description="Whether we should review this page visually")
    response: str = Field(description="The response to the question(s)")

class TextAgent:
    def __init__(self, pdf_path: str, city: str, address: str, project_description: str, model: str = "claude-3-5-sonnet-20241022"):
        self.pdf_document = PDFDocument(pdf_path)
        self.city = city
        self.address = address
        self.project_description = project_description
        self.model = model
        
    def check_page_for_answers(self, page_num: int, questions: str) -> PageCheckResponse:
        text_elements = self.pdf_document.get_page(page_num).get_text_elements()
        
        chat_model = AnthropicChatModel(model=self.model)
        response = chat_model.get_json_response(
            response_format=PageCheckResponse.model_json_schema(),
            message=AGENT_PROMPT.format(
                city=self.city,
                address=self.address,
                project_description=self.project_description,
                num_pages=self.pdf_document.num_pages,
                current_page=page_num,
                text_elements=text_elements,
                questions=questions
            )
        )
        
        return PageCheckResponse(**response)
