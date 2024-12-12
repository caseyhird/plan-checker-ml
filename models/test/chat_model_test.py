from models.chat_model import AnthropicChatModel

def test_chat_model_anthropic():
    chat_model = AnthropicChatModel()
    print(chat_model.get_str_response("What is the capital of the United States?"))
    print(chat_model.get_str_response("Say that again."))

if __name__ == "__main__":
    test_chat_model_anthropic()