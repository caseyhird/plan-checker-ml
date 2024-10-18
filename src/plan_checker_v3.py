from fastapi import UploadFile
from dataclasses import dataclass
import pymupdf
import base64
from io import BytesIO
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
import os
import json

CHAT_PROMPT_WITH_CODES = """
#### Start Plans Text ####
{plans_text}
#### End Plans Text ####


#### Start Codes Text ####
{codes_text}
#### End Codes Text ####
"""

SYSTEM_PROMPT_FRONT = """
You will be given content extracted from a PDF of some architectural plans. Each image is a page of the PDF, and the text is all of the text that could be extracted from the file.

Your job is to review these plans and check if they are up to code. You can think of yourself as an employee for the planning department of some city. 
You will be given city codes, and your job is to look through the codes you were given and check the plans against them.

You should return your response in this json format, and include nothing else in your response:

{json_example}

Code: The exact code that is motivating this comment.
Comment: A comment on how the plans pass or fail the code.
Status: "PASS" | "FAIL" | "WARNING"
Recommendation: A recommendation for how to fix the plans to be compliant with the code. Note this is optional, and definitely should be null when status is PASS.

Note that we don't want too much output, so don't include codes that you think are N/A, and only include the codes
that seem most important to review. Also be certain that you don't repeat yourself -- any code that is already
mentioned in a comment should not be repeated.

"""
JSON_EXAMPLE = """
[
    {
        "code": str,
        "comment": str,
        "status": "PASS" | "FAIL" | "WARNING",
        "recommendation": ?str,
        "source_text": ?str,
        "source_page": ?int,
    }
] 
"""









# TRY NEW PROMPTING



PLANS_PROMPT = """
#### Start Plans Text ####
{plans_text}
#### End Plans Text ####
"""

INSTRUCTIONS_AND_CODES_PROMPT = """
The content given above was extracted from a PDF of some architectural plans. Each image is a page of the PDF, and the text is all of the text that could be extracted from the file.

Your job is to review these plans and check if they are up to code. You can think of yourself as an employee for the planning department of some city. 
You will be given city codes, and your job is to look through the codes you were given and check the plans against them.

You should return your response in this json format, and include nothing else in your response:

{json_example}

code: The exact code that is motivating this comment.
comment: A comment on how the plans pass or fail the code.
status: "PASS" | "FAIL" | "WARNING"
recommendation: A recommendation for how to fix the plans to be compliant with the code. Optional since this is not always needed, and is never needed when status is PASS.
source_text: The corresponding text from the plans that demonstrate how this project is meeting or violating the code. Optional since this text may not be present or may be scattered across the plans.
source_page: The page number of the plans that the source content is on. Optional since this may be scattered across the plans.

Note that we don't want too much output, so don't include codes that you think are N/A or that don't seem important to review. 
Also be certain that you don't repeat yourself -- any code that is already mentioned in a comment should not be repeated.

Here are the codes you need to review:
#### Start Codes Text ####
{codes_text}
#### End Codes Text ####

Please start your review now.

"""
class Parser:
    @dataclass
    class PDFPageData:
        base64_image: str
        text: str

    def _pdf_page_to_base64(self, page: pymupdf.Page) -> str:
        pix = page.get_pixmap()

        buffer = BytesIO()
        pix.pil_save(buffer, format='PNG')

        buffer.seek(0)
        image_data = buffer.read()
        return base64.b64encode(image_data).decode('utf-8')

    # TODO: convert to functional style with generator
    def pdf_to_images(self, file: UploadFile) -> list[PDFPageData]:
        if not file.content_type == 'application/pdf':
            raise ValueError(f"File {file.filename} is not a PDF")

        page_data = []
        with pymupdf.open(stream=file.file, filename=file.filename) as pdf_file:
            for page in pdf_file:
                base64_image = self._pdf_page_to_base64(page)
                text = page.get_text()
                page_data.append(self.PDFPageData(base64_image=base64_image, text=text))

        return page_data

class Analysis:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0,
            max_tokens=10000,# os.getenv("MAX_TOKENS"),
            timeout=None,
            max_retries=2,
        )

    def chat_model_analysis_old(self, page_data_list: list[Parser.PDFPageData], codes_text: str) -> list[str]:
        plans_text = "\n\n".join([
            f"# Start Page {i+1} #\n{page_data.text}\n# End Page {i+1} #\n"
            for i, page_data in enumerate(page_data_list)
        ])
        text_content = [
            {"type": "text", "text": CHAT_PROMPT.format(plans_text=plans_text, codes_text=codes_text)},
        ]
        image_content = [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{page_data.base64_image}"}}
            for page_data in page_data_list
        ]
        message_content = text_content + image_content

        message = [
            SystemMessage(
                content = [
                    {"type": "text", "text": SYSTEM_PROMPT.format(json_example=JSON_EXAMPLE)},
                ]
            ),
            HumanMessage(content = message_content),
        ]

        response = self.llm.invoke(message)
        return response.content


    def _save_message_to_file(self, message, plans_pdf_name: str):
        from datetime import datetime
        mess = [m.content for m in message]
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        with open(f"message_{timestamp}_{plans_pdf_name}.json", "w") as file:
            json.dump(mess, file)

    def chat_model_analysis(self, page_data_list: list[Parser.PDFPageData], codes_text: str, plans_pdf_name: str) -> list[str]:
        plans_text = "\n\n".join([
            f"# Start Page {i+1} #\n{page_data.text}\n# End Page {i+1} #\n"
            for i, page_data in enumerate(page_data_list)
        ])
        plans_text_content = [
            {"type": "text", "text": PLANS_PROMPT.format(plans_text=plans_text)},
        ]
        image_content = [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{page_data.base64_image}"}}
            for page_data in page_data_list
        ]
        plans_message_content = plans_text_content + image_content

        message = [
            # First all the plans content
            HumanMessage(content=plans_message_content),
            # Then instructions and codes
            HumanMessage(content=INSTRUCTIONS_AND_CODES_PROMPT.format(json_example=JSON_EXAMPLE, codes_text=codes_text)),
        ]

        self._save_message_to_file(message, plans_pdf_name)

        response = self.llm.invoke(message)
        return response.content


def check_plan(file: UploadFile, codes_text: str, plans_pdf_name: str) -> str:
    # TODO: test each step
    page_data_list = Parser().pdf_to_images(file)
    # TODO: careful with sending the full document
    # page_data_list = page_data_list[:5]

    analysis = Analysis().chat_model_analysis(page_data_list, codes_text, plans_pdf_name)
    return analysis
