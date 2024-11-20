from knowledge_graph.retriever.retriever import Retriever
from test.test_projects_data import get_project
import sys

retriever = Retriever("./codes/graph_embedder_output.graphml")
    
project_id = sys.argv[1]
if project_id is None:
    project_summary = ""
else:
    project_summary = get_project(project_id).to_string()
    
question = f"Is this project compliant with applicable height limits?\n\n{project_summary}"
start_node_id = "260.a"

retrieval_result = retriever.retrieve(question, start_node_id)
print(f"Results length: {len(retrieval_result)}")
print(f"Results: {retrieval_result}")
