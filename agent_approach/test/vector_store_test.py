from agent_approach.vector_store import VectorStore

if __name__ == "__main__":
    vector_store = VectorStore()
    # question = "What are the open area requirements for residential building in the RH-2 zoning district?"
    question = "NCD - mission bernal neighborhood commercial district open space requirements"
    results = vector_store.search(question, 3)
    for result in results:
        print(f"ID: {result.metadata['id']}")
        print(f"Content: {result.page_content}")
        print()
