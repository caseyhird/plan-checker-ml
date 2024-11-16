from model import ChatModel
import networkx as nx
from langchain_text_splitters import RecursiveCharacterTextSplitter
import logging

PROMPT = """
Here is a selection from the document:
{document}

Extract the hierarchical nodes from the document. Return the nodes in this JSON format.
{json_example}

Return the JSON only.

"""
JSON_EXAMPLE = """
[
    {
        "type": "article",
        "id": "1",
        "title": "GENERAL ZONING PROVISIONS",
        "parent_id": "null"
    },
    {
        "type": "section",
        "id": "103",
        "title": "HOUSING BALANCE MONITORING AND REPORTING",
        "parent_id": "1"
    },
    {
        "type": "subsection",
        "id": "103_a",
        "title": "Purposes",
        "parent_id": "103"
    },
    {
        "type": "subsection",
        "id": "103_b_1",
        "title": "null",
        "parent_id": "103_b"
    },
    {
        "type": "subsection",
        "id": "103_c_3_E",
        "title": "null", 
        "parent_id": "103_c_3"
    }
]
"""

# TODO: This is dumb. Don't use LLM. Just do it ourselves.
# If we need to, just create every node 100 > 1500 and (a) > (z) etc.
# Then move on to next step where we attach content to nodes.
# then remove all nodes that don't have any content.
class HierarchyParser:
    def __init__(self, file_path: str):
        # TODO: figure out parsing errors
        with open(file_path, "r", errors="ignore") as f:
            self.text = f.read()
            # TODO: remove this line
            self.text = self.text[:1000000]
        self.chat_model = ChatModel()

    def parse(
            self, 
            graph: nx.DiGraph, 
            chunk_size: int = 1e5, 
            chunk_overlap: int = 2000,
            verbose: bool = False
        ) -> None:
        """
        Input: graph

        Returns: 
        """
        if verbose:
            logging.info(f"Parsing hierarchy. File size: {len(self.text)} characters.")
        
        # create chunks
        text_chunks = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap).split_text(self.text)
        if verbose:
            logging.info(f"Created {len(text_chunks)} chunks.")
        
        for i, chunk in enumerate(text_chunks):
            if verbose:
                logging.info(f"Parsing chunk {i+1} of {len(text_chunks)}.")
            num_success, error = self._parse_chunk(graph, chunk, verbose)
            if verbose:
                logging.info(f"Added {num_success} nodes to the graph.")
                if error and error != "":
                    logging.error(f"Error: {error}")  

    def _parse_chunk(self, graph: nx.DiGraph, chunk: str, verbose: bool) -> tuple[int, str]:
        """
        Input: graph, chunk
        Returns: tuple[int, str]
            int: number of nodes added to the graph
            str: error message if the chunk was not successfully parsed

        Prompts the LLM to parse the given chunk for hierarchical nodes and adds them to the graph.
        """
        try:
            prompt = PROMPT.format(document=chunk, json_example=JSON_EXAMPLE)
            nodes = self.chat_model.get_json_response(prompt)
            assert isinstance(nodes, list)
        except Exception as e:
            return 0, str(e)
        finally:
            if verbose:
                logging.info(f"Model response: {nodes}")
        
        num_success = 0
        errors = []
        for node in nodes:
            try:
                graph.add_node(
                    node["id"], 
                    type=node["type"],
                    title=node["title"],
                )
                if node["parent_id"] != "null":
                    graph.add_edge(node["parent_id"], node["id"])
                num_success += 1
            except Exception as e:
                errors.append(str(e))
        
        return num_success, "\n".join(errors)

if __name__ == "__main__":
    import time
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        filename=f"hierarchy_parser_{time.time()}.log",
        filemode="w"
    )
    parser = HierarchyParser("./codes/san_francisco-ca-planning.txt")
    graph = nx.DiGraph()
    parser.parse(graph, verbose=True)
    import time
    nx.write_graphml(graph, f"graph_{time.time()}.graphml")
