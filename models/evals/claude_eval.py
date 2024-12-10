from models.chat_model import AnthropicChatModel, Message, ImageBlockParam, TextBlock
import base64 

if __name__ == "__main__":
    image_path = "./models/evals/not_rear_yard.png"
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()
        base64_string = base64.b64encode(image_data).decode('utf-8')
    # text_prompt = "Here is a sign from some architectural drawings. What are the dimensions of this sign? "
    text_prompt = """You are part of a pipeline for reviewing architectural drawings. 
An upstream agent is reviewing the project as a whole, and decided to take a screenshot from a page of the plans and pass this screenshot on to you.

You are given the following description of the project:
"Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process."

And your job is to answer the following question(s):
Does this image show the rear yard of the project?
If so, what is the depth of the rear yard?
"""

    models = [
        # "claude-3-haiku-20240307",
        "claude-3-5-sonnet-20241022"
    ]
    iterations = 5
    message = Message(
        role="user",
        content=[
            ImageBlockParam(
                type="image",
                source={
                    "type": "base64",
                    "media_type": "image/png",
                    "data": base64_string,
                },
            ),
            TextBlock(
                type="text",
                text=text_prompt
            )
        ]
    )
    
    for model in models:
        print(f"Model: {model}")
        for i in range(iterations): 
            chat_model = AnthropicChatModel(model=model)
            _, response = chat_model.get_str_response("", [message])
            print(f"Iteration {i+1}: {response.content[0].text}")
        print()
