from extraction_agent.pdf_handler import PDFHandler
from models.chat_model import AnthropicChatModel
import logging

DESCRIPTION_AGENT_PROMPT = """
You are an AI agent who is part of a larger system for reviewing architectural plans to check code compliance.

Here is a screenshot of a page of architectural plans.

Here is a description of the project for which these plans are being reviewed:  
{project_description}

As part of our review of these plans, we want to answer the following questions: 
{questions}

We are going to divide this screenshot up into smaller pieces and pass each piece to an assistant agent. They will then work on answering the questions in detail.
Your job is to write a general description of the image to help the assistant agents understand the context of the full page when they are viewing a smaller piece.

Please respond with only your description:

"""

ANSWER_AGENT_PROMPT = """
Here are all the responses from the other assistant agents:
{responses}

What are your final answers to the questions?
{questions}

"""

ASSISTANT_AGENT_PROMPT = """
You are an AI agent who is part of a larger system for reviewing architectural plans to check code compliance.
An upstream agent is reviewing the project as a whole, and decided to crop this image out of plans and pass this cropped image on to you.

You are given the following description of the project:
{project_description}

And this description of the full page of the plans:
{image_description}

Review the image you are given and respond with any information in your image that helps answer the following question(s):
{questions}

The full image has dimensions width={full_width} and height={full_height}.
And you are reviewing the piece cropped with the bounding box {bounding_box}, where the box is (x0, y0, x1, y1), (x0, y0) is the top left corner of the box and (x1, y1) is the bottom right corner of the box.

Here are all the text elements from this page, and the bounding box of each text element:
{text_elements}

If there is no information in your image that helps answer the question, please say so very briefly.
Please respond now with only your answer:

"""

class ExtractionAgent:
    def __init__(self, pdf_path: str, page_num: int, image_split_steps: tuple[int, int], model: str = "claude-3-5-sonnet-20241022"):
        self.pdf_handler = PDFHandler(pdf_path, page_num, steps=image_split_steps)
        self.model = model
        
    def answer_question(self, questions: str, project_description: str) -> str:
        root_chat_model = AnthropicChatModel(model=self.model)
        image_description = root_chat_model.get_str_response(
            DESCRIPTION_AGENT_PROMPT.format(
                project_description=project_description, 
                questions=questions
            ), 
            self.pdf_handler.get_page_image_info().base64
        )
        logging.info(f"Image description: {image_description}\n\n")
        
        # TODO: process image chunks in parallel
        responses = []
        for y, image_info_row in enumerate(self.pdf_handler.get_split_image_info()):
            response_row = []
            for x, image_info in enumerate(image_info_row):
                assistant_chat_model = AnthropicChatModel(model=self.model)
                assistant_response = assistant_chat_model.get_str_response(
                    ASSISTANT_AGENT_PROMPT.format(
                        project_description=project_description,
                        image_description=image_description,
                        questions=questions,
                        full_width=self.pdf_handler.get_page_image_info().width,
                        full_height=self.pdf_handler.get_page_image_info().height,
                        bounding_box=str(image_info.bounding_box),
                        text_elements="\n".join([f"\"{text_element.text}\" -> {text_element.bounding_box}" for text_element in self.pdf_handler.get_text_elements()])
                    ),
                    image_info.base64
                )
                response_message = f"Model response for image cropped from {image_info.bounding_box}: {assistant_response}\n\n"
                response_row.append(response_message)
                logging.info(response_message)
            responses.append(response_row)
        
        responses_str = "\n".join([response for response_row in responses for response in response_row])
        
        final_answer = root_chat_model.get_str_response(
            ANSWER_AGENT_PROMPT.format(
                responses=responses_str,
                questions=questions
            )
        )
        logging.info(f"Final answer: {final_answer}\n\n")
        return final_answer
        


