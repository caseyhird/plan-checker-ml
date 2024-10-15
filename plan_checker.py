from dataclasses import dataclass
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import os

# TODO: use location from app
CHAT_PROMPT = """You are a helpful assistant that helps with architectural designs. People will send you designs and you will help them figure out if they
are compliant with Accessibility Codes. 

They will send you a picture of their design. Respond with 2 short lists with ~5-10 elements each (or only 1 if you only find elements for 1 of these categories):
1. Comments on aspects of the design that are not up to code, or are at risk of not being up to code. Include some recommendations for how to fix these issues as well as the specific code that is violated.
2. Comments on aspects of the design that are up to code.

Return your answer in json format with two lists of notUpToCode and upToCode. Like this:

{json_example}

I want to parse your response as json, so don't include anything else in your response.
Also make sure that your response contains only valid json, e.g. avoid invalid escape characters.
Remember for the notUpToCode list to include recommendations for how to fix these issues as well as the specific code that is violated.  Include the code itself in the list.
For each element in both lists, include a little summary of the issue and then begin your response.

For example, in the notUpToCode list, you might have an element that looks like this:

"Floor plan not wide enough: The stairs in the floor plan are not shown to be wide enough to accommodate a wheelchair. The minimum width for a wheelchair accessible ramp is 36 inches.  [ADAAG 4.8.1]"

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

@dataclass
class PlanAnalysisResult:
    response: str

async def do_ml_plan_check(images_base64: list[str]) -> PlanAnalysisResult:
    image_contents = [
        {"type": "image_url", "image_url": {"url": image_base64}}
        for image_base64 in images_base64
    ]
    messages = [
        SystemMessage(
            content = [
                {"type": "text", "text": CHAT_PROMPT},
            ]
        ),
        HumanMessage(
            content = image_contents,
        )
    ]

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0,
        max_tokens=os.getenv("MAX_TOKENS"),
        timeout=None,
        max_retries=2,
    )

    ai_msg = llm.invoke(messages)
    return PlanAnalysisResult(ai_msg.content)