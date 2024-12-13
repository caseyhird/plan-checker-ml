from models.chat_model import AnthropicChatModel
import base64 

if __name__ == "__main__":
    image_path = "./models/evals/sign.png"
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()
        base64_string = base64.b64encode(image_data).decode('utf-8')
    # text_prompt = "Here is a sign from some architectural drawings. What are the dimensions of this sign? "
    text_prompt = """You are part of a pipeline for reviewing architectural drawings. 
An upstream agent is reviewing the project as a whole, and decided to take a screenshot from a page of the plans and pass this screenshot on to you.

You are given the following description of the project:
"The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."

And your job is to answer the following question(s):
Does this image show any signs?
If so, what are the dimensions of the sign?
"""

    models = [
        "claude-3-haiku-20240307",
        "claude-3-5-sonnet-20241022"
    ]
    iterations = 5
    
    for model in models:
        print(f"Model: {model}")
        for i in range(iterations): 
            chat_model = AnthropicChatModel(model=model)
            response = chat_model.get_str_response(text_prompt, base64_string)
            print(f"Iteration {i+1}: {response}")
        print()