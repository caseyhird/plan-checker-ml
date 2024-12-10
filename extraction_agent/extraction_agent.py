from extraction_agent.pdf_png_converter import PDFPNGConverter
from extraction_agent.extraction_tools import ExtractionTools
from models.chat_model import AnthropicChatModel, Message
from anthropic.types import TextBlock, ToolUseBlock, ToolResultBlockParam, ImageBlockParam

SYSTEM_PROMPT = """
You are a helpful AI agent that is part of a system for evaluating building projects in San Francisco.
Your role in this system is to answer specific questions about the plans of a project.

You are given a question and a page from the plans. Please answer the question based on the image, or explain why the question cannot be answered.
Use the tools available to you as you see fit to answer the question. You can use the "final_answer" tool to return the final answer to the user.

Use the following format:
QUESTION: [The input question you must answer]
IMAGE INFO: [Metadata about the image to help you use tools]
TASK REQUIREMENT: [You should provide a comprehensive analysis of the steps you will take to answer the question. Include key factors to focus on in solving this task, and be as granular as possible so at each step you only have to focus on a single small task.]

THOUGHT: [Your reasoning about the question or the last step's observations. Make sure you think about which tools to use (and which parameters to input), as well as using your own knowledge to reason towards the final answer.]
TOOL RESULT: [The output of the called tools.]
... (Repeat Thought and tool calls as needed and will receive a tool result for each tool call. You may want spend several iterations thinking and you may want to call tools several times) 

FINAL ANSWER: [Your final answer to the question]
"""

AGENT_PROMPT = """
Begin! Let’s work on the following question -- remember to use the tools available to you and to check your answers. Make sure that any specific information you provide is coming from the image. If there is some information that is missing from the image which is needed to answer the question, you should say so. Use the "final_answer" tool to return the final answer to the user.
QUESTION: {question}
IMAGE INFO: {image_info}
TASK REQUIREMENT: 

"""

FOLLOW_UP_SYSTEM_PROMPT = """
You are on a team of helpful AI agents that is part of a system for evaluating building projects in San Francisco.
Your team's role in this system is to answer specific questions about the plans of a project.

One of your teammates was given the following question and page from the plans, and the produced the given answer.
Please fact check and critique this answer, then provide your own refined answer to the original question. Look specifically for areas where your teammate may have 'hallucinated' and included information that is not visible in the plans. If there are reasons you can't answer the question that's fine, just say so and explain why.

Use the tools available to you as you see fit to answer the question. Use the "final_answer" tool to return the final answer to the user.

Use the following format:
QUESTION: [The input question you must answer]
IMAGE INFO: [Metadata about the image to help you use tools]
TEAMMATE ANSWER: [The answer provided by your teammate]
TASK REQUIREMENT: [You should provide a comprehensive analysis of the steps you will take to answer the question. Include key factors to focus on in solving this task, and be as granular as possible so at each step you only have to focus on a single small task.]

THOUGHT: [Your reasoning about the question or the last step's observations. Make sure you think about which tools to use (and which parameters to input), as well as using your own knowledge to reason towards the final answer.]
TOOL RESULT: [The output of the called tools.]
... (Repeat Thought and tool calls as needed and will receive a tool result for each tool call. You may want spend several iterations thinking and you may want to call tools several times) 

FINAL ANSWER: [Your final answer to the question]

"""

FOLLOW_UP_AGENT_PROMPT = """
Begin! Let’s work on the following question -- remember to use the tools available to you and to check your answers. Make sure that any specific information you provide is coming from the image. If there is some information that is missing from the image which is needed to answer the question, you should say so. Use the "final_answer" tool to return the final answer to the user.
QUESTION: {question}
IMAGE INFO: {image_info}
TEAMMATE ANSWER: {teammate_answer}
TASK REQUIREMENT:

"""

class ExtractionAgent:
    
    # TODO: use better model "claude-3-haiku-20240307" "claude-3-5-sonnet-20241022"
    def __init__(self, pdf_path: str, page_num: int, model: str = "claude-3-haiku-20240307", max_steps: int = 10):
        self.image_info = PDFPNGConverter().convert(pdf_path, page_num)
        self.tools = ExtractionTools(pdf_path, page_num, self.image_info)
        
        self.chat_model = AnthropicChatModel(model=model, tools=self.tools.get_tools())
        self.max_steps = max_steps
    
    def _execute_tool_call(self, tool_call: ToolUseBlock) -> ToolResultBlockParam:
        try:
            tool_name = tool_call.name
            tool_args = tool_call.input
            
            # TODO: get claude to call function with no args
            if tool_name == "get_all_text":
                tool_args = {}
            
            tool_function = getattr(self.tools, tool_name, None)
            if tool_function is None or not callable(tool_function):
                raise ValueError(f"Tool '{tool_name}' not found in ExtractionTools.")
            
            result = tool_function(**tool_args)
            return ToolResultBlockParam(
                type="tool_result",
                tool_use_id=tool_call.id,
                content=result
            )
        except Exception as e:
            return ToolResultBlockParam(
                type="tool_result",
                tool_use_id=tool_call.id,
                content=f"Error: {str(e)}",
                is_error=True
            )
        
    def answer_question(self, question: str, num_iterations: int = 1) -> str:
        answer = self._generate_final_answer(SYSTEM_PROMPT, AGENT_PROMPT.format(question=question, image_info=self.image_info.get_summary()))
        for _ in range(num_iterations-1):
            answer = self._generate_final_answer(FOLLOW_UP_SYSTEM_PROMPT, FOLLOW_UP_AGENT_PROMPT.format(question=question, teammate_answer=answer, image_info=self.image_info.get_summary()))
        return answer

    def _generate_final_answer(self, system_prompt: str, agent_prompt: str) -> str:
        messages = [
            Message(role="user", content=[
                ImageBlockParam(
                    type="image",
                    source={
                        "type": "base64",
                        "media_type": "image/png",
                        "data": self.image_info.base64,
                    },
                ),
                TextBlock(
                    type="text",
                    text=agent_prompt
                )
            ])
        ]

        # print intial messages
        messages[0].pretty_print()

        for _ in range(self.max_steps):
            # send initial prompt
            stop_reason, response = self.chat_model.get_str_response(system_prompt, messages)
            messages.append(response)
            response.pretty_print()
            
            if stop_reason == "error":
                print(f"Error: {response.content}")
                return f"Error: {response.content}"
            
            if hasattr(response.content[0], "text") and "FINAL ANSWER" in response.content[0].text:
                return response.content[0].text.split("FINAL ANSWER")[1].strip()
            
            if stop_reason == "tool_use":
                tool_calls = [c for c in response.content if c.type == "tool_use"]
                combined_content = []
                for tool_call in tool_calls:
                    if tool_call.name == "final_answer":
                        return tool_call.input["answer"]
                    else:
                        combined_content.append(self._execute_tool_call(tool_call))
                observation_message = Message(role="user", content=combined_content)
                observation_message.pretty_print()
                messages.append(observation_message)
            elif stop_reason == "end_turn":
                messages.append(Message(role="user", content=[
                    TextBlock(type="text", text="Please continue...")
                ]))
        
        return f"No answer found after {self.max_steps} steps"
