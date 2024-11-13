from chat_model import ChatModel

chat_model = ChatModel()


print("Basic string response")
for i in range(5):
    print(f"Iteration {i}")
    print(chat_model.get_str_response("Tell me something I don't know."))

print("\n\n")
print("Uploading file")
chat_model.upload_file("./plans/263_Lee_plans.pdf")
print("\n\n")

print("Checking with file")
for i in range(5):
    print(f"Iteration {i}")
    print(chat_model.get_str_response("What is the project address?"))

