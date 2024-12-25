from abc import ABC, abstractmethod
from anthropic import Anthropic
from openai import OpenAI
from typing import Optional
import os
import logging

class ChatModel(ABC):
    @abstractmethod
    def get_str_response(self, message: str, image_base64: Optional[str] = None) -> str:
        pass
    
class AnthropicChatModel(ChatModel):
    def __init__(self, model: str = "claude-3-5-sonnet-20241022", system_prompt: str = "", tools: list[dict] = [], max_tokens: int = 4096):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.system_prompt = system_prompt
        self.messages = []
        self.model = model
        self.max_tokens = max_tokens
        self.tools = tools
        
    def _add_message(self, message: str, image_base64: Optional[str] = None) -> None:
        if image_base64:
            self.messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image", 
                            "source": {
                                "data": image_base64, 
                                "media_type": "image/png", 
                                "type": "base64"
                            }
                        },
                        {
                            "type": "text", 
                            "text": message
                        }
                    ]
                }
            )
        else:
            self.messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": message
                        }
                    ]
                }
            )

    def get_str_response(self, message: str, image_base64: Optional[str] = None) -> str:
        logging.info(f"get_str_response for message: \"{message}\" {"without" if not image_base64 else "with"} image")
        self._add_message(message, image_base64)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.system_prompt,
                messages=self.messages,
                tools=self.tools,
            )

            self.messages.append({
                "role": "assistant",
                "content": [{"type": "text", "text": response.content[0].text}]
            })
            logging.info(f"Str response: {response.content[0].text}")
            return response.content[0].text
        
        except Exception as e:
            error_str = f"API Error: {str(e)}"
            self.messages.append(
                {
                    "role": "assistant",
                    "content": [{"type": "text", "text": error_str}]
                }
            )
            logging.error(f"Error in get_str_response: {error_str}")
            return error_str
        
    # NOTE: not supporting json response and tools rn
    def get_json_response(self, response_format: dict, message: str, image_base64: Optional[str] = None) -> dict:
        logging.info(f"get_json_response for message: \"{message}\" {"without" if not image_base64 else "with"} image")
        self._add_message(message, image_base64)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.system_prompt,
                messages=self.messages,
                tools=[{
                    "name": "respond",
                    "description": "Used to respond to the user with the requested JSON format",
                    "input_schema": response_format
                }],
                tool_choice={"type": "tool", "name": "respond"},
            )
            
            assert len(response.content) == 1, "Expected 1 response, got multiple"
            assert response.content[0].type == "tool_use", f"Expected tool use, got {response.content[0].type}"
            
            json_response = response.content[0]
            self.messages.append({
                "role": "assistant",
                "content": [json_response]
            })
            logging.info(f"JSON response: {json_response.input}")
            return json_response.input
        
        except Exception as e:
            error_message = {"type": "text", "text": f"API Error: {str(e)}"}
            self.messages.append(
                {
                    "role": "assistant",
                    "content": [error_message]
                }
            )
            logging.error(f"Error in get_json_response: {error_message}")
            return error_message
        
class OpenAIChatModel(ChatModel):
    def __init__(self, model: str = "gpt-4o-mini", system_prompt: str = "", max_tokens: int = 4096):
        self.client = OpenAI()
        self.messages = []
        if system_prompt != "":
            self.messages.append({"role": "system", "content": system_prompt})
        self.model = model
        self.max_tokens = max_tokens
        
    def get_str_response(self, message: str) -> str:
        logging.info(f"get_str_response for message: \"{message}\"")
        
        self.messages.append({"role": "user", "content": message})
        
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=self.messages,
            max_tokens=self.max_tokens,
        )

        logging.info(f"Str response: {completion.choices[0].message.content}")
        self.messages.append(completion.choices[0].message)
        return completion.choices[0].message.content
