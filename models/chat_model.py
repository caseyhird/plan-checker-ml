from abc import ABC, abstractmethod
from anthropic import Anthropic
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

    def get_str_response(self, message: str, image_base64: Optional[str] = None) -> str:
        logging.info(f"Received message: \"{message}\" {"without" if not image_base64 else "with"} image")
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
            return response.content[0].text
        
        except Exception as e:
            error_str = f"API Error: {str(e)}"
            self.messages.append(
                {
                    "role": "assistant",
                    "content": [{"type": "text", "text": error_str}]
                }
            )
            return error_str