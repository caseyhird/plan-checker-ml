import networkx as nx

def extract_subgraph_with_depth(graph: nx.Graph, depth: int, initial_nodes: list[str]) -> nx.Graph:
    """
    Extracts a subgraph containing the initial nodes and all reachable nodes and edges
    up to a depth of N from any of the initial nodes.
    
    Parameters:
        graph (nx.Graph): The input NetworkX graph (can be directed or undirected).
        initial_nodes (list): A list of node IDs to start the search from.
        depth (int): The maximum depth to explore from the initial nodes.
        
    Returns:
        nx.Graph: A subgraph containing the initial nodes and all nodes/edges within depth N.
    """
    reachable_nodes = set()
    
    for start_node in initial_nodes:
        if start_node in graph:
            # Perform BFS up to the specified depth
            for node, distance in nx.single_source_shortest_path_length(graph, start_node).items():
                if distance <= depth:
                    reachable_nodes.add(node)
        else:
            print(f"Warning: Node {start_node} is not in the graph.")
    
    # Create a subgraph containing the reachable nodes
    subgraph = graph.subgraph(reachable_nodes).copy()
    return subgraph


def extract_reachable_subgraph(graph: nx.DiGraph, initial_nodes: list[str]) -> nx.Graph:
    """
    Extracts a subgraph containing the initial nodes and all reachable nodes and edges
    from the given initial nodes.
    
    Parameters:
        graph (nx.Graph): The input NetworkX graph (can be directed or undirected).
        initial_nodes (list): A list of node IDs to include in the new graph.
        
    Returns:
        nx.Graph: A subgraph containing the initial nodes and all reachable nodes and edges.
    """
    # Initialize an empty set for all reachable nodes
    reachable_nodes = set()
    
    # Iterate over the initial nodes to find all reachable nodes
    for node in initial_nodes:
        if node in graph:  # Check if the node exists in the graph
            reachable_nodes.update(nx.descendants(graph, node))
        else:
            print(f"Warning: Node {node} is not in the graph.")
    
    # Include the initial nodes themselves
    reachable_nodes.update(initial_nodes)
    
    # Create a subgraph containing all reachable nodes
    subgraph = graph.subgraph(reachable_nodes).copy()
    
    return subgraph


if __name__ == "__main__":
    graph = nx.read_graphml("./codes/graph_embedder_output_fixed.graphml")
    subgraph = extract_subgraph_with_depth(graph, 10, ["121", "124", "132", "134", "136", "140", "145.1", "149", "151", "155.2", "260.a", "260.b"])
    nx.write_graphml(subgraph, "subgraph.graphml")
