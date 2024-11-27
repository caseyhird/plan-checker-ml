BOOL_FORMAT_PROMPT = """
Respond with **exactly** one character: "Y" if the answer is yes, and "N" if the answer is no.
This is going to be parsed as a boolean value, so make sure your response is exactly one of these characters.
"""

BOOL_WITH_EXPLANATION_FORMAT_PROMPT = """
Respond with the following json format:
{BOOL_WITH_EXPLANATION_JSON_EXAMPLE}

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

BOOL_WITH_EXPLANATION_JSON_EXAMPLE = """
{
    "answer": "Y" or "N",
    "explanation": str
}
"""

VALUE_FORMAT_PROMPT = """
Respond with the following json format:
{
    "value": str
}
Where "value" is the value that was requested. If this value is not present, set value to "null".

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.
"""