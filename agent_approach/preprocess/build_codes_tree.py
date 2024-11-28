import networkx as nx
from pydantic import BaseModel
from agent_approach.preprocess.sf_planning_codes_parser import SFPlanningCodesParser

class TreeNodeContents(BaseModel):
    title: str = ""
    text: str = ""
    table: str = ""

class TreeBuilder:
    def __init__(
        self, 
        codes_path: str, 
        root_node_id: str,
        root_node_contents: TreeNodeContents
    ) -> None:
        self.codes_path = codes_path
        self.root_node_id = root_node_id
        
        self.graph = nx.DiGraph()
        self.graph.add_node(self.root_node_id, **root_node_contents.model_dump())
        
        self.sf_codes_parser = SFPlanningCodesParser(codes_path, self.root_node_id, self.graph)

    def build(self) -> None:
        logging.info("Parsing SF codes")
        self.sf_codes_parser.parse()
    
    def save(self, path: str) -> None:
        # save graph to file
        nx.write_graphml(self.graph, path)

if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - %(message)s', 
        stream=sys.stdout
    )
    
    tree_builder = TreeBuilder(
        codes_path="./codes/san_francisco-ca-planning-full.html", 
        root_node_id="San Francisco Planning Code",
        root_node_contents=TreeNodeContents(title="San Francisco Planning Code")
    )
    tree_builder.build()
    tree_builder.save("./test_tree.graphml")
