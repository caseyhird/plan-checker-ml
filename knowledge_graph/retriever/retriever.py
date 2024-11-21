import networkx as nx
import numpy as np
from models.embedding_model import EmbeddingModel
from knowledge_graph.retriever.max_priority_queue import MaxPriorityQueue
from knowledge_graph.graph_types import Node
from numpy.linalg import norm
from dataclasses import dataclass
from knowledge_graph.retriever.demo_graph import DEMO_GRAPH

@dataclass
class Query:
    text: str
    text_embedding: list[float]

class Retriever:
    def __init__(self):
        self.graph = DEMO_GRAPH
        self.embedding_model = EmbeddingModel()
        
    def _should_stop(self, collected_content: list[tuple[float, Node]]) -> bool:
        """
        Check whether we should stop the retrieval process.
        
        Returns a boolean.
        """
        if len(collected_content) > 20:
            return True
        return False
    
    def _get_emb_similarity_score(self, emb1: list[float], emb2: list[float]) -> float:
        """
        Get the similarity score between two embeddings.
        """
        return np.dot(emb1, emb2) / (norm(emb1) * norm(emb2))
    
    def _get_query_node_score(self, query: Query, node: Node) -> float:
        """
        Get the score for a node.
        """
        # TODO: use other inputs, e.g. position in the tree, graph structure and tune weights
        content_weight = 0.5
        tree_weight = 0.5
        content_embedding = node.get_content_embedding()
        if content_embedding is None:
            content_similarity_score = 0
        else:
            content_similarity_score = self._get_emb_similarity_score(query.text_embedding, node.get_content_embedding())
        tree_embedding = node.get_tree_embedding()
        if tree_embedding is None:
            tree_similarity_score = 0
        else:
            tree_similarity_score = self._get_emb_similarity_score(query.text_embedding, node.get_tree_embedding())
            
        return content_weight * content_similarity_score + tree_weight * tree_similarity_score
    
    def _should_add_to_context(self, query: Query, node: Node) -> bool:
        """
        Decide whether to add a node to the context.
        """
        if node.get_content() is None:
            return False
        # TODO: tune threshold, use other inputs
        threshold = 0.2
        content_score = self._get_emb_similarity_score(query.text_embedding, node.get_content_embedding())
        return content_score > threshold

    def _find_next_nodes(self, query: Query, current_node: Node, visited_ids: set[str]) -> list[tuple[str, float]]:
        """
        Find the next nodes to visit.
        
        Returns a list of tuples of node ids and scores.
        """        
        # start with all non-visited neighbors
        neighbors = [neighbor for neighbor in current_node.get_neighbors() if neighbor not in visited_ids]
        scored_neighbors = []
        for neighbor in neighbors:
            score = self._get_query_node_score(query, Node(current_node.graph, neighbor))
            scored_neighbors.append((neighbor, score))
        return scored_neighbors
    
    def _retrieve_context(self, query: Query, node: Node) -> list[tuple[Node, float]]:
        to_visit = MaxPriorityQueue[str, float]()
        to_visit.push(node.node_id, MaxPriorityQueue.MAX_PRIORITY)
        
        visited_ids = set[str]()
        collected_content = list[tuple[float, Node]]()

        while not to_visit.is_empty():
            current_node_id, score = to_visit.pop()
            visited_ids.add(current_node_id)
            
            current_node = Node(node.graph, current_node_id)
            if self._should_add_to_context(query, current_node):
                collected_content.append((score, current_node))
            
            if self._should_stop(collected_content):
                break
            
            neighbors_with_score = self._find_next_nodes(query, current_node, visited_ids)
            for neighbor, score in neighbors_with_score:
                to_visit.push(neighbor, score)
        
        print(f"Visited ids: {visited_ids}\n\n")
        # get top 10 results
        collected_content.sort(key=lambda x: x[0], reverse=True)
        return collected_content[:10]

    def retrieve(self, question: str, start_node_id: str) -> str:
        query = Query(question, self.embedding_model.get_embedding(question))
        node = Node(self.graph, start_node_id)
        
        context = self._retrieve_context(query, node)
        
        result = ""
        for (score, node) in context:
            result += f"Section {node.get_id()}, relevance score {score:.2f}, content: {node.get_content()}\n\n"
        return result
