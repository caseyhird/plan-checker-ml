from openai import OpenAI
client = OpenAI()

class EmbeddingModel:       
    def __init__(self):
        self.client = OpenAI()
        self.model = "text-embedding-3-small"

    def get_embedding(self, text: str) -> list[float]:
        return self.client.embeddings.create(input=[text], model=self.model).data[0].embedding

