import networkx as nx
import logging
import sys
from agent_approach.eval.agent_tools import _get_section_path
from agent_approach.vector_store import VectorStore
from langchain_core.documents import Document
from typing import Optional

CODES_FILE = "./sf_planning_tree.graphml"

class VectorDBBuilder:
    def __init__(self):
        self.codes_graph = nx.read_graphml(CODES_FILE)
        self.vector_store = VectorStore()

    # TODO: should consider including context of this node in embedding, e.g. add the section path to the content
    def _node_to_document(self, node_id: str) -> Optional[Document]:
        title = self.codes_graph.nodes[node_id].get("title", "")
        text = self.codes_graph.nodes[node_id].get("text", "")
        table = self.codes_graph.nodes[node_id].get("table", "")
        path = " -> ".join(_get_section_path(node_id)[1:])
        
        # skipping over image nodes for now
        if text == "" and table == "":
            return None
        content = f"ID: {node_id}\n" + f"Path: {path}\n" + (f"Title: {title}\n" if title != "" else "") + (f"Text: {text}\n" if text != "" else "") + (f"Table: {table}\n" if table != "" else "")

        # TODO: additional metadata
        return Document(id=node_id, page_content=content, metadata={"id": node_id, "has_table": table != ""})

    def build(self) -> None:
        documents = [self._node_to_document(node_id) for node_id in self.codes_graph.nodes]
        documents = [doc for doc in documents if doc is not None]
        logging.info(f"Adding {len(documents)} documents to vector store")
        self.vector_store.add_documents(documents)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    builder = VectorDBBuilder()
    builder.build()
