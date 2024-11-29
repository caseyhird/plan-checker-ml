from agent_approach.vector_store import VectorStore
from agent_approach.eval.agent_tools import view_section_path

if __name__ == "__main__":
    vector_store = VectorStore()
    # question = "What are the open area requirements for residential building in the RH-2 zoning district?"
    # question = "open space requirements for NCD - mission bernal neighborhood commercial district"
    question = "open space requirements for RM-4 - residential- mixed, high density"
    results = vector_store.search(question, 5)
    for result in results:
        print(f"ID: {result.metadata['id']}")
        print(f"Path: {view_section_path(result.metadata['id'])}")
        print()
