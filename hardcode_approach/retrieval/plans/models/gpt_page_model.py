from openai import OpenAI
import json

PROMPT = """
This image is taken from a set of architectural plans for a proposed project in SF. You are part of a system that is reviewing these plans to see if they meet city codes. Your role in this system is to extract information from these plans that can be used to check whether the project meets regulations.

You will receive some json that lists and describes fields we want to extract from these plans, e.g.
{input_example}

For every term given in the input json, you should attempt to find a value in the given plans. If you do find a value, you should include that term in your response in this json format {output_example}
If you cannot find a value for a term, you should not include that term in your response.

Here is the input list of all the fields you should look for:
{fields}

This output is going to be used downstream as input to another automated system, so make sure that your response is 100% valid json and matches the format exactly so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.
Even if you aren't able to find any values, your response should still be valid json, e.g. you can just return an empty json. But you still should not return anything else, e.g. don't comment on the fact that you couldn't find any values.
"""
INPUT_EXAMPLE = """
{'dwelling_unit_height': {'description': 'The height of the tallest dwelling unit in feet'}, 'total_lot_width': {'description': 'The width of the entire lot in feet'}}.
"""
OUTPUT_EXAMPLE = """
['dwelling_unit_height': 25.5, 'total_lot_width': 52.0]
"""


class GPTPageModel():
    def __init__(self):
        self.client = OpenAI()

    def get_response(self, fields: str, image_url: str, model: str = "gpt-4o") -> str:
        prompt = PROMPT.format(fields=fields, input_example=INPUT_EXAMPLE, output_example=OUTPUT_EXAMPLE)
        completion = self.client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url,
                            }
                        },
                    ],
                }
            ],
        )
        content = completion.choices[0].message.content
        
        try:
            return json.loads(content.strip())
        except json.JSONDecodeError:
            pass
        try:
            # strip first and last lines
            stripped_content = '\n'.join(content.strip().split('\n')[1:-1])
            return json.loads(stripped_content)
        except:
            raise ValueError(f"Invalid JSON response: {content}")
