import networkx as nx
from sf_planning_codes_parser import SFPlanningCodesParser
from graph_types import NodeType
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
        root_node_id = "San Francisco Planning"
        self.graph.add_node(root_node_id, type=NodeType.SECTION.value)

        # Add base hierarchy
        sf_codes_parser = SFPlanningCodesParser(self.file_path, root_node_id, self.graph)
        sf_codes_parser.parse()
        
        
        print(f"Graph has {len(self.graph.nodes)} nodes")
        print(f"Graph has {len(self.graph.edges)} edges")
        
        type_counts = {}
        for node in self.graph.nodes:
            try:
                node_type = self.graph.nodes[node]['type']
                if node_type in type_counts:
                    type_counts[node_type] += 1
                else:
                    type_counts[node_type] = 1
            except:
                print(f"Node {node} does not have type")
            
        print(type_counts)
        
        # find longest content node
        max_content_node_length = 0
        for node in self.graph.nodes:
            print(type(node))
            if node['type'] == NodeType.CONTENT.value:
                if len(node) > max_content_node_length:
                    max_content_node_length = len(node)
                    
        print(f"Max content node length: {max_content_node_length}")
        
        # Chunk content nodes
        # Add definition nodes
        # Add definition edges
        # Add reference edges

    
    def save(self) -> None:
        # save graph to file
        nx.write_graphml(self.graph, "./codes/sf_planning_codes_graph.graphml")


if __name__ == "__main__":
    indexer = Indexer("./codes/san_francisco-ca-planning.html")
    indexer.index()
