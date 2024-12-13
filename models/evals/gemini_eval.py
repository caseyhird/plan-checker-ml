from google.generativeai import GenerativeModel
import base64

if __name__ == "__main__":
    model_names = [
        "gemini-1.5-flash",
        "gemini-1.5-pro",
    ]
        
    iterations = 10
    image_path = "./models/evals/sign.png"
    with open(image_path, 'rb') as image_file:
        image_data = image_file.read()
        base64_string = base64.b64encode(image_data).decode('utf-8')
    text_prompt = "Here is a sign from some architectural drawings. What are the dimensions of this sign? "
    
    messages = [
        {
            'mime_type':'image/png', 
            'data': base64_string, 
        },
        text_prompt
    ]
    
    for model_name in model_names:
        print(f"Model: {model_name}")
        for i in range(iterations):
            model = GenerativeModel(model_name=model_name)
            response = model.generate_content(messages)
            print(f"Model: {model_name}, Iteration: {i+1}, Response: {response.text}")
        print()



