import anthropic
import json
PROMPT = """
This is a pdf file that contains architectural plans for a proposed project in SF. You are part of a system that is reviewing these plans to see if they meet city codes. Your role in this system is to extract information from these plans that can be used to check whether the project meets regulations.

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

class ClaudePDFModel():
    def __init__(self):
        self.client = anthropic.Anthropic()
    
    def get_response(self, remaining_fields: str, pdf_data: str) -> dict:
        prompt = PROMPT.format(input_example=INPUT_EXAMPLE, output_example=OUTPUT_EXAMPLE, fields=remaining_fields)
        message = self.client.beta.messages.create(
            model="claude-3-5-sonnet-20241022",
            betas=["pdfs-2024-09-25", "prompt-caching-2024-07-31"],
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "document",
                            "source": {
                                "type": "base64",
                                "media_type": "application/pdf",
                                "data": pdf_data
                            },
                            "cache_control": {"type": "ephemeral"}
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ],
        )

        content = message.content[0].text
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
