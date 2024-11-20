from dataclasses import dataclass

@dataclass
class Query:
    text: str
    text_embedding: list[float]
