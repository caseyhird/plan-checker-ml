import networkx as nx
import numpy as np
from dataclasses import dataclass
from graph_agent.embedding_model import EmbeddingModel
from graph_agent.retriever.max_priority_queue import MaxPriorityQueue
from graph_agent.query import Query
from graph_agent.node import Node

class Retriever:
    
    @dataclass
    class NodeContext:
        node_id: str
        node_context: str
        
    def _should_stop(self, prompt_context: list[NodeContext]) -> bool:
        """
        Check whether we should stop the retrieval process.
        
        Returns a boolean.
        """

        # THOUGHTS:
        # stop if
        # 1. there is enough context already as assesed by LLM
        # 2. prompt_context reaches a certain length
        # 3. a certain number of nodes has been reached
        # 4. check whether added embeddings are relevant or not
        # Going with 3 for now naively

        # check length of prompt
        if len(prompt_context) > 10:
            return True
        
        return False
    
    def _get_emb_similarity_score(self, emb1: list[float], emb2: list[float]) -> float:
        """
        Get the similarity score between two embeddings.
        """
        return np.dot(emb1, emb2)
    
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

    def _find_next_nodes(self, query: Query, current_node: Node, visited: set[str]) -> list[tuple[str, float]]:
        """
        Find the next nodes to visit.
        
        Returns a list of tuples of node ids and scores.
        """        
        # start with all non-visited neighbors
        neighbors = [neighbor for neighbor in current_node.get_neighbors() if neighbor not in visited]
        scored_neighbors = []
        for neighbor in neighbors:
            score = self._get_query_node_score(query, Node(current_node.graph, neighbor))
            scored_neighbors.append((neighbor, score))
        return scored_neighbors
    
    def _retrieve_context(self, query: Query, node: Node) -> list[NodeContext]:
        to_visit = MaxPriorityQueue()
        to_visit.push(node.node_id, MaxPriorityQueue.MAX_PRIORITY)
        visited = set([node.node_id])
        prompt_context = []
        while not to_visit.is_empty():
            current_node_id = to_visit.pop()
            visited.add(current_node_id)
            current_node = Node(node.graph, current_node_id)
            # check stopping conditions
            # size of context, number of nodes visited, time, LLM
            if self._should_stop(prompt_context):
                break
            
            # TODO: decide whether to add the content from this node
            if self._should_add_to_context(query, current_node):
                prompt_context.append(self.NodeContext(node_id=current_node.node_id, node_context=current_node.get_content()))
            
            # add next nodes to visit
            neighbors_with_score = self._find_next_nodes(query, current_node, visited)
            for neighbor, score in neighbors_with_score:
                to_visit.push(neighbor, score)
                visited.add(neighbor)
                
        return prompt_context
            
    # TODO: query/project type
    def retrieve(self, query: Query, node: Node) -> str:
        context = self._retrieve_context(query, node)
        # TODO: format context, e.g. add dividers, headers
        result = ""
        for i, node_context in enumerate(context):
            result += f"{i+1}. {node_context.node_context}\n\n"
        return result

if __name__ == "__main__":
    graph = nx.read_graphml("./codes/graph_embedder_output.graphml")
    embedding_model = EmbeddingModel()
    
    section_number = "124"
    question = f"Is this project compliant with section {section_number} of the SF planning code?"
    query = Query(question, embedding_model.get_embedding(question))
    start_node = Node(graph, section_number)
    
    retriever = Retriever()
    print(retriever.retrieve(query, start_node))
    
    
# TODO: add "search" to get initial nodes for query