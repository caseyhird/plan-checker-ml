from models.chat_model import AnthropicChatModel
from extraction_agent.pdf_handler import PDFHandler
import fitz

AGENT_PROMPT = """
You are reviewing architectural plans for the {city} Planning department. A set of plans was submitted for a project at the address "{address}".

Here is a description of the proposed project:
"{project_description}"

These plans were submitted as a PDF document with {num_pages} pages. Your job is to review all the text extracted from this document 1 page at a time and try to answer the given question(s). At each page, if you are able to answer any of the questions with 100% certainty, return that answer. If all questions are fully answered, also say this and we will stop. If any questions are not fully answered, say this and we will move on to the next page. You may also have cases where we find some information that is helpful but still need to review additional pages.
Don't worry if some questions are unanswered -- if we are not able to get the necessary information from text alone, we will pass these plans on to the next part of the system where the images and drawings will be analyzed.

Here are all the text elements from page {current_page} of the plans, along with the bounding box where that text is located (bounding boxes are (x0, y0, x1, y1) where (x0, y0) gives the top-left corner of the box. The top left corner of the page is at (0, 0)).

{text_elements}

Here are the question(s) we are trying to answer:
{questions}

"""

class TextAgent:
    def __init__(self, pdf_path: str, city: str, address: str, project_description: str, model: str = "claude-3-5-sonnet-20241022"):
        self.pdf_path = pdf_path
        self.city = city
        self.address = address
        self.project_description = project_description
        self.model = model
        
        # TODO: adjust pdf handler to be document level (vs page level)
        # use pymupdf to get the number of pages
        with open(self.pdf_path, "rb") as file:
            pdf_reader = fitz.open(file)
            self.num_pages = pdf_reader.page_count
        
    def check_page_for_answers(self, page_num: int, questions: str) -> str:
        pdf_handler = PDFHandler(self.pdf_path, page_num)
        text_elements = pdf_handler.get_text_elements()
        
        chat_model = AnthropicChatModel(model=self.model)
        return chat_model.get_str_response(
            AGENT_PROMPT.format(
                city=self.city,
                address=self.address,
                project_description=self.project_description,
                num_pages=self.num_pages,
                current_page=page_num,
                text_elements=text_elements,
                questions=questions
            )
        )
        
        