import networkx as nx
from agent_approach.code_options import Code, get_code_info

from pydantic import BaseModel

# TODO: share this interface with building the tree


NodeID = str
class NodeData(BaseModel):
    title: str = ""
    text: str = ""
    table: str = ""
    image: str = ""

class CodesTree:
    def __init__(self, code: Code) -> None:
        code_info = get_code_info(code)
        self.graph: nx.DiGraph = nx.read_graphml(code_info.file_path)
        self.root_node_id: NodeID = code_info.root_node_id
        
    def get_node_data(self, node_id: NodeID) -> NodeData:
        return NodeData(**self.graph.nodes[node_id])
    
    def get_node_children(self, node_id: NodeID) -> list[NodeID]:
        return list(self.graph.successors(node_id))
    
    def get_node_descendants(self, node_id: NodeID) -> list[NodeID]:
        return list(nx.descendants(self.graph, node_id))
    
    def get_node_path(self, node_id: NodeID) -> list[NodeID]:
        return list(nx.shortest_path(self.graph, node_id))
