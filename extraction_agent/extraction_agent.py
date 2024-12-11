from extraction_agent.pdf_png_converter import PDFPNGConverter
from models.chat_model import AnthropicChatModel, Message
from anthropic.types import TextBlock, ImageBlockParam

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
An upstream agent is reviewing the project as a whole, and decided to take a screenshot from a page of the plans and pass this screenshot on to you.
The page was split into {x_pieces} x {y_pieces} pieces, and you are reviewing the piece at position {x_piece},{y_piece} (0,0 is the top left corner of the page).

You are given the following description of the project:
{project_description}

And this description of the full page of the plans:
{image_description}

Review the image you are given and respond with any information in your image that helps answer the following question(s):
{questions}

If there is no information in your image that helps answer the question, please say so very briefly.
Please respond now with only your answer:

"""

class ExtractionAgent:
    
    def __init__(self, pdf_path: str, page_num: int, image_split_steps: tuple[int, int], model: str = "claude-3-5-sonnet-20241022"):
        self.page_info = PDFPNGConverter().convert(pdf_path, page_num, image_split_steps)
        self.chat_model = AnthropicChatModel(model=model)
        
    def answer_question(self, questions: str, project_description: str) -> str:
        start_messages = [    
                Message(role="user", content=[
                    ImageBlockParam(
                        type="image",
                        source={
                            "type": "base64",
                            "media_type": "image/png",
                            "data": self.page_info.base_image_info.base64,
                        },
                    )
            ])
        ]
        _, image_description_message = self.chat_model.get_str_response(
            DESCRIPTION_AGENT_PROMPT.format(
                project_description=project_description, 
                questions=questions
            ), 
            start_messages
        )
        image_description = image_description_message.content[0].text
        print(f"Image description: {image_description}\n\n")
        
        # TODO: process image chunks in parallel
        responses = []
        for y, image_info_row in enumerate(self.page_info.split_image_info):
            response_row = []
            for x, image_info in enumerate(image_info_row):
                _, assistant_response_message = self.chat_model.get_str_response(
                    "", 
                    [
                        Message(
                            role="user", 
                            content=[
                                ImageBlockParam(
                                    type="image",
                                    source={
                                        "type": "base64",
                                        "media_type": "image/png",
                                        "data": image_info.base64,
                                    },
                                ),
                                TextBlock(
                                    type="text",
                                    text=ASSISTANT_AGENT_PROMPT.format(
                                        x_pieces=str(len(self.page_info.split_image_info[0])),
                                        y_pieces=str(len(self.page_info.split_image_info)),
                                        x_piece=str(x),
                                        y_piece=str(y),
                                        project_description=project_description,
                                        image_description=image_description,
                                        questions=questions
                                    )
                                )
                            ]
                        )
                    ]
                )
                response_row.append(assistant_response_message.content[0].text)
                print(f"Piece {x},{y} model response: {assistant_response_message.content[0].text}\n\n")
            responses.append(response_row)
        
        responses_str = ""
        for x, response_row in enumerate(responses):
            for y, response in enumerate(response_row):
                responses_str += f"Piece {x},{y}: {response}\n"
        
        _, final_answer_message = self.chat_model.get_str_response(
            "", 
            start_messages + [
                Message(role="assistant", content=[
                    TextBlock(
                        type="text",
                        text=image_description
                    )
                ]),
                Message(role="user", content=[
                    TextBlock(
                        type="text",
                        text=ANSWER_AGENT_PROMPT.format(
                            responses=responses_str,
                            questions=questions
                        )
                    )
                ])
            ]
        )
        print(f"Final answer: {final_answer_message.content[0].text}\n\n")
        return final_answer_message.content[0].text
        


