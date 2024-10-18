from fastapi import UploadFile
from dataclasses import dataclass
import pymupdf
import base64
from io import BytesIO
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
import os
import json

INTRO_PROMPT = """#### Start Plans ####"""
CHAT_PROMPT = """
#### End Plans ####
You are a helpful assistant that helps with reviewing the architectural plans just shown to you. 
You can think of yourself as an employee for the planning department of some city. 

These plans were submitted as a PDF file, and each image you just saw was a page of this PDF.
Your job is to review the plans and help figure out if these plans are compliant with the building codes of the city.

Respond with 2 short lists with up to 20 items each:
1. Comments on aspects of the design that are not up to code. Include some recommendations for how to fix these issues as well as the specific code that is violated.
2. Comments on aspects of the design that are up to code.

Return your answer in json format with two lists of notUpToCode and upToCode. Like this:

{json_example}

I want to parse your response as json, so make sure your reponse contains only valid json and nothing else, e.g. avoid invalid escape characters.

The values in the upToCode and notUpToCode lists might be formatted like these examples: 
"Floor plan not wide enough: The stairs in the floor plan are not shown to be wide enough to accommodate a wheelchair. The minimum width for a wheelchair accessible ramp is 36 inches.  [ADAAG 4.8.1]"
"Missing Purple Marking on High-Voltage Conductor: The service conductor with the higher voltage to ground lacks the required purple marking at termination points. [NEC 230.56]"

Any element you add to either of these lists should be included exactly once and never be repeated.
Whatever you do, do not repeat anything you have already said. Be very concise.
DO NOT REPEAT YOURSELF.

"""
JSON_EXAMPLE = """
[
    {
        "notUpToCode": List[str],
        "upToCode": List[str],
    }
] 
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
            max_tokens=3000,# os.getenv("MAX_TOKENS"),
            timeout=None,
            max_retries=2,
        )

    def chat_model_analysis(self, page_data_list: list[Parser.PDFPageData]) -> list[str]:
        # TODO: add in text
        message_content = [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{page_data.base64_image}"}}
            for page_data in page_data_list
        ]
        message = [
            SystemMessage(
                content = [
                    {"type": "text", "text": INTRO_PROMPT},
                ]
            ),
            HumanMessage(content = message_content),
            HumanMessage(
                content = [
                    {"type": "text", "text": CHAT_PROMPT.format(json_example=JSON_EXAMPLE)},
                ]
            ),
        ]

        response = self.llm.invoke(message)
        return response.content

class Summary:
    def _parse_analysis(self, analysis: str) -> dict:
        exceptions = []
        try:
            return json.loads(analysis)
        except json.JSONDecodeError as e:
            exceptions.append(e)

        try:
            # remove first and last lines
            a = "\n".join(analysis.split("\n")[1:-1])
            return json.loads(a)
        except Exception as e:
            exceptions.append(e)

        # TODO log exceptions
        print(exceptions)
        return {
            "notUpToCode": [],
            "upToCode": [],
        }

    def summarize_analyses(self, analyses: list[str]) -> str:
        parsed_analyses = [self._parse_analysis(analysis) for analysis in analyses]
        return {
            "notUpToCode": [item for sublist in [analysis['notUpToCode'] for analysis in parsed_analyses] for item in sublist],
            "upToCode": [item for sublist in [analysis['upToCode'] for analysis in parsed_analyses] for item in sublist],
        }


def check_plan(file: UploadFile) -> str:
    # TODO: test each step
    page_data_list = Parser().pdf_to_images(file)
    # TODO: just grab first 2 pages for now so we don't use the model too much
    page_data_list = page_data_list[:2]
    # TODO: create vector db and use for text context
    analysis = Analysis().chat_model_analysis(page_data_list)
    # summary = Summary().summarize_analyses(analyses)
    # return analyses, summary
    return analysis
