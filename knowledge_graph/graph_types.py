from enum import Enum
import networkx as nx
import json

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

class NodeType(Enum):
    SECTION = 0
    CONTENT = 1
    DEFINITION = 2
    
# TODO: class per node type?
class Node:
    def __init__(self, graph: nx.DiGraph, node_id: str):
        self.graph = graph
        self.node_id = node_id
        self._content = None
        
    def get_id(self) -> str:
        return self.node_id
        
    def get_type(self) -> NodeType:
        try:
            node_type = self.graph.nodes[self.node_id]["type"]
            return NodeType(node_type)
        except Exception as e:
            print(f"Node {self.node_id} does not have a type")
            # print(self.graph.nodes[self.node_id])
            raise e
    
    def get_content(self) -> str:
        if self._content is None:
            self._content = self.graph.nodes[self.node_id].get("content")
        return self._content
    
    def get_content_embedding(self) -> list[float] | None:
        """
        Only content and section nodes have content embeddings.
        Content embeddings are embeddings of the content of the node.
        """
        node_type = self.get_type()
        if node_type in [NodeType.CONTENT, NodeType.SECTION]:
            content_embedding_serialized = self.graph.nodes[self.node_id]["content_embedding"]
            return json.loads(content_embedding_serialized)
        return None
    
    def get_tree_embedding(self) -> list[float] | None:
        """
        Only sections have tree embeddings.
        Tree embeddings are embeddings of the section and all its descendants.
        """
        if self.get_type() == NodeType.SECTION:
            tree_embedding_serialized = self.graph.nodes[self.node_id]["tree_embedding"]
            return json.loads(tree_embedding_serialized)
        return None
    
    def get_neighbors(self) -> list[str]:
        return list(self.graph.neighbors(self.node_id))
    
    def get_outgoing_edges(self) -> list[Edge]:
        return [Edge(self.graph, edge_id) for edge_id in self.graph.out_edges(self.node_id)]
