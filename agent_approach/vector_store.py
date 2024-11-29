import logging
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from pydantic import BaseModel

COLLECTION_NAME = "sf_planning_code"
CHROMA_DIRECTORY = "./chroma_db"

class VectorStore:
    def __init__(self, model: str = "text-embedding-3-small"):
        embedding_func = OpenAIEmbeddings(model=model)
        self.vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embedding_func,
            persist_directory=CHROMA_DIRECTORY,
        )
        
    def search(self, query: str, k: int) -> list[Document]:
        return self.vector_store.similarity_search(query, k=k)

    def add_documents(self, documents: list[Document]) -> None:
        """
        Add documents to the vector store.
        
        This should **not** be used to update the vector store, so any documents with IDs that already exist will be skipped.
        """
        logging.info(f"Received {len(documents)} documents to add to vector store")
        existing_ids = set(self.vector_store.get()["ids"])
        logging.info(f"Found {len(existing_ids)} existing documents")
        new_documents = [doc for doc in documents if doc.id not in existing_ids]
        logging.info(f"Adding {len(new_documents)} new documents")
        
        if len(new_documents) == 0:
            return
        
        self.vector_store.add_documents(new_documents)
