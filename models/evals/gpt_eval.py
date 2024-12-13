from openai import OpenAI
import base64

if __name__ == "__main__":
    model_names = [
        "gpt-4o-mini",
        "gpt-4o",
    ]
        
    iterations = 5
    image_path = "./models/evals/sign.png"
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()
        base64_string = base64.b64encode(image_data).decode('utf-8')
    text_prompt = """You are part of a pipeline for reviewing architectural drawings. 
An upstream agent is reviewing the project as a whole, and decided to take a screenshot from a page of the plans and pass this screenshot on to you.

You are given the following description of the project:
"The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."

And your job is to answer the following question(s):
Does this image show any signs?
If so, what are the dimensions of the sign?
"""
    
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": text_prompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{base64_string}"
                    }
                },
            ],
        }
    ]
    
    
    client = OpenAI()

    for model_name in model_names:
        print(f"Model: {model_name}")
        for i in range(iterations):
            completion = client.chat.completions.create(
                model=model_name,
                messages=messages
            )
            print(f"Iteration {i+1}: {completion.choices[0].message.content}")
        print()

