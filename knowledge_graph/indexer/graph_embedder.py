import networkx as nx
import json
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from knowledge_graph.node import NodeType
from knowledge_graph.embedding_model import EmbeddingModel

class GraphEmbedder:
    def __init__(self, graph: nx.DiGraph) -> None:
        self.graph = graph
        self.embedding_model = EmbeddingModel()

    def add_content_embeddings(self) -> None:
        """
        Add embeddings to the graph.
        
        Each content node gets 1 embedding of its content.
        
        Each section node gets 2 embeddings:
        1) Content embedding: embedding of all the content *directly* in the section.
        2) Tree embedding: embedding of this section and all its descendants.
        """
        logging.info("Adding content embeddings to the graph")
        # Get all content nodes
        content_nodes = [node_id for node_id in self.graph.nodes.keys() if self.graph.nodes[node_id]["type"] == NodeType.CONTENT.value]
        logging.info(f"Found {len(content_nodes)} content nodes")
        nodes_without_embedding = [node_id for node_id in content_nodes if "content_embedding" not in self.graph.nodes[node_id]]
        logging.info(f"Found {len(nodes_without_embedding)} content nodes without embeddings")
        nodes_with_content_without_embedding = [node_id for node_id in nodes_without_embedding if "content" in self.graph.nodes[node_id] and self.graph.nodes[node_id]["content"] != ""]
        logging.info(f"Found {len(nodes_with_content_without_embedding)} content nodes with content but without embeddings")
        
        def add_content_embedding(node_id: str) -> None:
            # if already has content embedding, skip
            if "content_embedding" in self.graph.nodes[node_id]:
                # logging.info(f"Node {node_id} already has content embedding, skipping")
                return
            # if empty content, skip
            if not self.graph.nodes[node_id].get("content") or self.graph.nodes[node_id]["content"] == "":
                logging.info(f"Node {node_id} has empty content, skipping")
                return
            try:    
                content = self.graph.nodes[node_id]["content"]
                content_embedding = self.embedding_model.get_embedding(content)
                content_embedding_serialized = json.dumps(content_embedding)
                self.graph.nodes[node_id]["content_embedding"] = content_embedding_serialized
            except Exception as e:
                logging.error(f"Error adding content embedding to node {node_id}: {e}")

        # add concurrency
        # TODO: bail if we have too many exceptions
        with ThreadPoolExecutor(max_workers=8) as executor:
            executor.map(add_content_embedding, nodes_with_content_without_embedding)

    def add_missing_content_embeddings(self) -> None:
        """
        Should have handled this in add_content_embeddings.
        
        For all content nodes with no content, add content embedding by
        aggregating the content of all its children.
        """
        content_nodes_without_embedding = []
        for node_id in self.graph.nodes.keys():
            if self.graph.nodes[node_id]["type"] == NodeType.CONTENT.value:
                if self.graph.nodes[node_id].get("content_embedding") is None:
                    content_nodes_without_embedding.append(node_id)
        
        logging.info(f"Found {len(content_nodes_without_embedding)} content nodes without embeddings.")
        
        content_nodes_without_embedding_or_content = []
        for node_id in content_nodes_without_embedding:
            if self.graph.nodes[node_id].get("content") is None or self.graph.nodes[node_id]["content"] == "":
                content_nodes_without_embedding_or_content.append(node_id)
        logging.info(f"Found {len(content_nodes_without_embedding_or_content)} content nodes without embeddings or content.")

        for node_id in content_nodes_without_embedding_or_content:
            try:
                children = [child for child in self.graph.successors(node_id) if self.graph.nodes[child]["type"] == NodeType.CONTENT.value]
                if len(children) == 0:
                    logging.warning(f"Node {node_id} has no children, skipping")
                    continue
                serialized_embeddings = [self.graph.nodes[child]["content_embedding"] for child in children]
                embeddings = [json.loads(serialized_embedding) for serialized_embedding in serialized_embeddings]
                # using mean pooling
                content_embedding = np.mean(embeddings, axis=0)
                content_embedding_serialized = json.dumps(list(content_embedding))
                self.graph.nodes[node_id]["content_embedding"] = content_embedding_serialized
            except Exception as e:
                logging.error(f"Error adding content embedding to node {node_id}: {e}")

    def add_section_content_embeddings(self) -> None:
        # add content embeddings using all direct content children
        section_nodes = [node_id for node_id in self.graph.nodes.keys() if self.graph.nodes[node_id]["type"] == NodeType.SECTION.value]
        logging.info(f"Found {len(section_nodes)} section nodes")
        nodes_without_content_embedding = [node_id for node_id in section_nodes if "content_embedding" not in self.graph.nodes[node_id]]
        logging.info(f"Found {len(nodes_without_content_embedding)} section nodes without content embedding")
        
        for node_id in nodes_without_content_embedding:
            content_children = [child for child in self.graph.successors(node_id) if self.graph.nodes[child]["type"] == NodeType.CONTENT.value]
            # if no content children, set to embedding of all zeros
            if len(content_children) == 0:
                section_embedding = np.zeros(1536)
            else:
                serialized_content_embeddings = [self.graph.nodes[child]["content_embedding"] for child in content_children]
                content_embeddings = [json.loads(serialized_content_embedding) for serialized_content_embedding in serialized_content_embeddings]
                # using mean pooling
                section_embedding = np.mean(content_embeddings, axis=0)
            section_embedding_serialized = json.dumps(list(section_embedding))
            self.graph.nodes[node_id]["content_embedding"] = section_embedding_serialized
    
    def add_section_tree_embeddings(self, root_node_id: str) -> None:
        """
        If node has no "section" type descendants, tree_embedding == content_embedding.
        Otherwise, tree_embedding is mean pooled from all section children.
        """
        section_nodes = [node_id for node_id in self.graph.nodes.keys() if self.graph.nodes[node_id]["type"] == NodeType.SECTION.value]
        logging.info(f"Found {len(section_nodes)} section nodes")
        nodes_without_tree_embedding = [node_id for node_id in section_nodes if "tree_embedding" not in self.graph.nodes[node_id]]
        logging.info(f"Found {len(nodes_without_tree_embedding)} section nodes without tree embedding")
        
        # add tree embeddings using all descendants
        stack = [root_node_id]
        while stack:
            node_id = stack.pop()
            if self.graph.nodes[node_id].get("tree_embedding") is not None:
                logging.info(f"Node {node_id} already has tree embedding, skipping")
                continue
            section_children = [child for child in self.graph.successors(node_id) if self.graph.nodes[child]["type"] == NodeType.SECTION.value]
            # leaf node
            if len(section_children) == 0:
                logging.info(f"Node {node_id} is a leaf node, setting tree embedding to content embedding")
                self.graph.nodes[node_id]["tree_embedding"] = self.graph.nodes[node_id]["content_embedding"]
                continue
            
            # need to visit children first
            not_visited_children = [child for child in section_children if self.graph.nodes[child].get("tree_embedding") is None]
            if len(not_visited_children) > 0:
                stack.append(node_id)
                stack.extend(not_visited_children)
                continue
            
            # all children finished, get embedding here
            serialized_embeddings = [self.graph.nodes[child]["content_embedding"] for child in section_children]
            embeddings = [json.loads(serialized_embedding) for serialized_embedding in serialized_embeddings]
            # using mean pooling
            section_embedding = np.mean(embeddings, axis=0)
            section_embedding_serialized = json.dumps(list(section_embedding))
            logging.info(f"Node {node_id} has tree embedding")
            self.graph.nodes[node_id]["tree_embedding"] = section_embedding_serialized

# Need to run as module so use "python -m graph_agent.indexer.graph_embedder"
if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(
        level=logging.INFO, 
        format="%(asctime)s - %(levelname)s - %(message)s", 
        stream=sys.stdout
    )
    
    graph = nx.read_graphml("./graph_agent/indexer/graph_embedder_output.graphml")
    logging.info(f"Read graph with {len(graph.nodes)} nodes and {len(graph.edges)} edges")
    graph_embedder = GraphEmbedder(graph)
    try:
        graph_embedder.add_section_tree_embeddings("San Francisco Planning")
    except Exception as e:
        print(e)
    finally:
        nx.write_graphml(graph, "./graph_agent/indexer/graph_embedder_output.graphml")
