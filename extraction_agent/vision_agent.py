from concurrent.futures import ThreadPoolExecutor
from extraction_agent.pdf_handler import ImageInfo, PDFDocument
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

class VisionAgent:
    def __init__(self, pdf_path: str, page_num: int, image_split_steps: tuple[int, int], model: str = "claude-3-5-sonnet-20241022"):
        self.pdf_page = PDFDocument(pdf_path).get_page(page_num, steps=image_split_steps)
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
        
        responses = self._get_assistant_responses(self.pdf_handler.get_split_image_info(), project_description, image_description, questions)
        responses_str = "\n".join([response for response_row in responses for response in response_row])
        
        final_answer = root_chat_model.get_str_response(
            ANSWER_AGENT_PROMPT.format(
                responses=responses_str,
                questions=questions
            )
        )
        logging.info(f"Final answer: {final_answer}\n\n")
        return final_answer
    
    def _get_assistant_responses(self, input_array: list[list[ImageInfo]], project_description: str, image_description: str, questions: str) -> list[list[str]]:
        """
        Concurrently processes each element in a the 2D array of cropped images.

        Args:
            input_array (list[list[ImageInfo]]): The 2D array to process.

        Returns:
            list[list[str]]: A 2D array with the results from the assistant agents.
        """
        # Flatten the input array to a 1D list for easier threading
        flat_input = [item for row in input_array for item in row]

        # Define a wrapper to track the indices
        def wrapper(index):
            row, col = divmod(index, len(input_array[0]))  # Map flat index to 2D index
            logging.info(f"Processing row {row}, col {col}")
            return row, col, self._query_assistant_agent(input_array[row][col], project_description, image_description, questions)

        # Use ThreadPoolExecutor to process each element concurrently
        results = {}
        with ThreadPoolExecutor() as executor:
            future_to_index = {executor.submit(wrapper, idx): idx for idx in range(len(flat_input))}

            for future in future_to_index:
                row, col, result = future.result()
                logging.info(f"Result for row {row}, col {col}: {result}")
                results[(row, col)] = result

        # Reconstruct the 2D array from the results
        output_array = [
            [results[(i, j)] for j in range(len(input_array[0]))]
            for i in range(len(input_array))
        ]

        return output_array
        
    def _query_assistant_agent(self, image_info: ImageInfo, project_description: str, image_description: str, questions: str) -> str:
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
        return f"Model response for image cropped from {image_info.bounding_box}: {assistant_response}\n\n"


