import networkx as nx
from sf_planning_codes_parser import SFPlanningCodesParser
from knowledge_graph.graph_types import NodeType, EdgeType
import json 

class GraphBuilder:
    def __init__(
        self, 
        codes_path: str, 
        definitions_path: str,
        root_node_id: str = "San Francisco Planning", 
        max_chunk_length: int = 1000, 
        chunk_overlap: int = 200
    ) -> None:
        self.codes_path = codes_path
        self.root_node_id = root_node_id
        self.max_chunk_length = max_chunk_length
        self.chunk_overlap = chunk_overlap
        
        self.graph = nx.DiGraph()
        self.graph.add_node(self.root_node_id, type=NodeType.SECTION.value)
        
        self.sf_codes_parser = SFPlanningCodesParser(codes_path, self.root_node_id, self.graph)
        
        try:
            with open(definitions_path, 'r') as file:
                self.definitions = json.load(file)
        except FileNotFoundError:
            print(f"Error: The file at '{definitions_path}' does not exist.")
        except json.JSONDecodeError:
            print("Error: The file contains invalid JSON.")

    def _chunk_content_node(self, node_id: str) -> list[dict]:
        content = self.graph.nodes[node_id]['content']
        if len(content) <= self.max_chunk_length:
            return []
        
        # TODO: add recursive chunking
        pos = 0
        chunks = []
        while pos < len(content):
            chunks.append(content[pos:pos+self.max_chunk_length])
            pos += self.max_chunk_length - self.chunk_overlap
        
        # remove content from node
        self.graph.nodes[node_id]['content'] = ""
        
        chunked_nodes = []
        for i, chunk in enumerate(chunks):
            chunk_node_id = f"{node_id}.chunk.{i}"
            chunked_nodes.append({'id': chunk_node_id, 'parent_id': node_id, 'content': chunk})
        return chunked_nodes
    
    def _add_definition_edges(self, node_id: str) -> None:
        content = self.graph.nodes[node_id]['content'].lower()
        referenced_definitions = []
        for node_id in self.graph.nodes:
            if self.graph.nodes[node_id]['type'] == NodeType.DEFINITION.value:
                if node_id.lower() in content:
                    referenced_definitions.append(node_id)
                    
        # remove any referenced definition whose text is a substring of another referenced definition
        # TODO: do this better
        to_remove = []
        for definition_node_id in referenced_definitions:
            for other_definition_node_id in referenced_definitions:
                if definition_node_id != other_definition_node_id and definition_node_id.lower() in other_definition_node_id.lower():
                    to_remove.append(definition_node_id)
        referenced_definitions = [id for id in referenced_definitions if id not in to_remove]
                    
        for definition_node_id in referenced_definitions:
            self.graph.add_edge(node_id, definition_node_id, type=EdgeType.DEFINITION.value)

    # TODO: handle references to more specific sections, e.g. 124(h)(2)
    def _add_reference_edges(self, node_id: str) -> None:
        content = self.graph.nodes[node_id]['content']
        
        referenced_section_node_ids = []
        for node_id in self.graph.nodes:
            if self.graph.nodes[node_id]['type'] == NodeType.SECTION.value:
                if node_id in content:
                    referenced_section_node_ids.append(node_id)
        
        # remove any referenced section node ids that are ancestors of the current node
        ancestors = list(nx.ancestors(self.graph, node_id))
        referenced_section_node_ids = [id for id in referenced_section_node_ids if id not in ancestors]
        
        # remove any referenced section node ids that has a descendant that is also a referenced section node id
        # TODO: do this better
        to_remove = []
        for section_node_id in referenced_section_node_ids:
            descendants = list(nx.descendants(self.graph, section_node_id))
            if any(descendant in referenced_section_node_ids for descendant in descendants):
                to_remove.append(section_node_id)
        referenced_section_node_ids = [id for id in referenced_section_node_ids if id not in to_remove]
        
        for section_node_id in referenced_section_node_ids:
            self.graph.add_edge(node_id, section_node_id, type=EdgeType.REFERENCE.value)
    
    def build(self) -> None:
        logging.info("Adding definition nodes")
        # add definition nodes
        for key, value in self.definitions.items():
            self.graph.add_node(key, type=NodeType.DEFINITION.value, definition=value)
            
        num_nodes = len(self.graph.nodes)-1 # exclude root node
        logging.info(f"Added {num_nodes} definition nodes")

        logging.info("Parsing base hierarchy")
        # Add base hierarchy
        self.sf_codes_parser.parse()
        
        num_nodes_by_type = {
            NodeType.CONTENT.value: len([id for id in self.graph.nodes if self.graph.nodes[id]['type'] == NodeType.CONTENT.value]),
            NodeType.SECTION.value: len([id for id in self.graph.nodes if self.graph.nodes[id]['type'] == NodeType.SECTION.value]),
            NodeType.DEFINITION.value: len([id for id in self.graph.nodes if self.graph.nodes[id]['type'] == NodeType.DEFINITION.value]),
        }
        logging.info(f"Added {num_nodes_by_type[NodeType.CONTENT.value]} content nodes, {num_nodes_by_type[NodeType.SECTION.value]} section nodes, and {num_nodes_by_type[NodeType.DEFINITION.value]} definition nodes")

        logging.info("Chunking content nodes")
        # Chunk content nodes
        chunked_nodes = []
        for node in self.graph.nodes:
            if self.graph.nodes[node]['type'] == NodeType.CONTENT.value:
                chunks = self._chunk_content_node(node)
                chunked_nodes.extend(chunks)
        for chunk in chunked_nodes:
            self.graph.add_node(chunk['id'], type=NodeType.CONTENT.value, content=chunk['content'])
            self.graph.add_edge(chunk['parent_id'], chunk['id'], type=EdgeType.CONTENT.value)
            
        logging.info(f"Added {len(chunked_nodes)} chunked nodes.")
        logging.info(f"Now have {len(self.graph.nodes)} nodes.")
        logging.info(f"Now have {len([id for id in self.graph.nodes if self.graph.nodes[id]['type'] == NodeType.CONTENT.value])} content nodes.")
        
        logging.info("Adding definition edges")
        # Add base > definition edges
        for node in self.graph.nodes:
            if self.graph.nodes[node]['type'] == NodeType.CONTENT.value:
                self._add_definition_edges(node)
                
        logging.info(f"Now have {len([id for id in self.graph.edges if self.graph.edges[id]['type'] == EdgeType.DEFINITION.value])} definition edges.")

        logging.info("Adding reference edges")
        # Add reference edges
        for node in self.graph.nodes:
            if self.graph.nodes[node]['type'] == NodeType.CONTENT.value:
                self._add_reference_edges(node)
        
        logging.info(f"Now have {len([id for id in self.graph.edges if self.graph.edges[id]['type'] == EdgeType.REFERENCE.value])} reference edges.")
        
        # Create embeddings, keywords, etc.?
    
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
    
    graph_builder = GraphBuilder(
        codes_path="./codes/san_francisco-ca-planning-code.html", 
        definitions_path="./codes/san-francisco-ca-planning-definitions.json"
    )
    graph_builder.build()
    graph_builder.save("./graph_agent/indexer/graph_builder_output.graphml")
