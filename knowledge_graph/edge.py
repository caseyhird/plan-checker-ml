from enum import Enum
import networkx as nx
# TODO: add real edge class

class EdgeType(Enum):
    HIERARCHY = 0 # From section to subsection
    CONTENT = 1 # From section to content
    REFERENCE = 2 # From content to section or content
    DEFINITION = 3 # From content to definition

class Edge:
    def __init__(self, graph: nx.DiGraph, edge_id: str):
        self.graph = graph
        self.edge_id = edge_id
        
    def get_type(self) -> EdgeType:
        return self.graph.edges[self.edge_id]["type"]
    
    def get_source(self) -> str:
        return self.graph.edges[self.edge_id]["source"]
    
    def get_target(self) -> str:
        return self.graph.edges[self.edge_id]["target"]