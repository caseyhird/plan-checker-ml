import networkx as nx

class Indexer:
    def __init__(self, file_path: str) -> None:
        self.file_path = file_path
        self.graph = nx.DiGraph()

    def index(self) -> None:
        # build hierarchy from file
        # for each node in heirarchy
        #   - get contents and split into chunks (if needed)
        #   - add chunk as a node to the graph
        #   - add edge between chunk and parent node based on heirarchy
        #   - Find references to other nodes in the heirarchy
        #   - For each reference
        #     - add edge between chunk and referenced node
        #   - create chunk embedding, keywords, etc.
        # create node embeddings, keywords, etc.
        raise NotImplementedError()
    
    def save(self) -> None:
        # save graph to file
        raise NotImplementedError()
