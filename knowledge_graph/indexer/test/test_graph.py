import networkx as nx
from pyvis.network import Network
import matplotlib.pyplot as plt
from knowledge_graph.edge import EdgeType
from knowledge_graph.node import NodeType

file_path = "./codes/graph_embedder_output_fixed.graphml"
graph = nx.read_graphml(file_path)

def print_graph_stats():
    print(f"Num Nodes: {len(graph.nodes)}")
    print()
    print(f"Num Edges: {len(graph.edges)}")

def print_definitions(node_id):
    ingoing_neighbors = list(graph.successors(node_id))
    for nei in ingoing_neighbors:
        print(nei)

def visualize_graph_graphml():
    net = Network(notebook=True)
    net.from_nx(graph)
    net.show("graph.html")

def print_node_neighbors(node_ids):
    for node_id in node_ids:
        node = graph.nodes.get(node_id)
        print(node)
        print(graph.adj[node_id])
        print("\n\n\n") 
    
def print_node_dfs(start_node_id):
    next_node_id = start_node_id
    while next_node_id != '':
        print(next_node_id)
        print_node_content(next_node_id)
        print("\n\n")
        neighbors = list(graph.adj[next_node_id].items())
        if len(neighbors) > 0:
            next_node_id = neighbors[0][0]
        else:
            next_node_id = ''
            
def create_and_visualize_subgraph(start_node, original_graph=graph):
    # Ensure the start node exists in the graph
    if start_node not in original_graph.nodes:
        raise ValueError(f"Node {start_node} does not exist in the graph.")
    
    # Get all nodes reachable from the start node
    reachable_nodes = nx.descendants(original_graph, start_node) | {start_node}
    
    # Create a new graph with only the reachable nodes and corresponding edges
    subgraph = original_graph.subgraph(reachable_nodes).copy()
    
    # Visualize the subgraph
    visualize_graph_plt(subgraph, f"Subgraph from node {start_node}")
    
def visualize_graph_plt(subgraph, title):
    plt.figure(figsize=(8, 6))
    pos = nx.spring_layout(subgraph)  # Spring layout for visualization
    nx.draw(subgraph, pos, with_labels=True, node_color="lightblue", edge_color="gray", node_size=700, font_size=10)
    plt.title(title)
    plt.show()
    
def visualize_neighbors(node_id):
    ingoing_neighbors = list(graph.predecessors(node_id))
    outgoing_neighbors = list(graph.successors(node_id))
    subgraph = graph.subgraph([node_id] + ingoing_neighbors + outgoing_neighbors)
    visualize_graph_plt(subgraph, f"Neighbors of {node_id}")
    
def print_neighbors(node_id):
    ingoing_neighbors = list(graph.predecessors(node_id))
    outgoing_neighbors = list(graph.successors(node_id))
    print("Ingoing neighbors:")
    for neighbor in ingoing_neighbors:
        print(neighbor)
        print(graph.nodes[neighbor])
    print("\n\n")
    print("Outgoing neighbors:")
    for neighbor in outgoing_neighbors:
        print(neighbor)
        print(graph.nodes[neighbor])
    print("\n\n")
    
def print_node_content(node_id):
    node = graph.nodes[node_id]
    if node['type'] == NodeType.CONTENT.value:
        print(node['content'])
    elif node['type'] == NodeType.DEFINITION.value:
        print(node['definition'])
    else:
        print(f"Node {node_id} does not have content")
        
        
if __name__ == "__main__":
    # print_graph_stats()
    # print_node_dfs('145')
    
    # create_and_visualize_subgraph('145.1.b')
    # create_and_visualize_subgraph('145')
    # create_and_visualize_subgraph('124.1.a')
    
    # print_definitions('Entertainment')
    # visualize_neighbors('102.content.1')
    # print_node_content('260.a.content.0')
    # visualize_neighbors('260.a.content.0')
    
    edges = list(graph.edges(data=True))
    reference_edges = [edge for edge in edges if edge[2]['type'] == EdgeType.REFERENCE.value]
    print(f"Num edges: {len(edges)}")
    print(f"Num reference edges: {len(reference_edges)}")
    real_reference_edges = [edge for edge in reference_edges if "5.d" not in edge[0]]
    print(f"Num real reference edges: {len(real_reference_edges)}")
    for edge in real_reference_edges[:100]:
        print(f"{edge[0]} -> {edge[1]}")
    
    
    # print_node_content('5.content.53')
    
    
    """ definition_edges = [id for id in graph.edges if graph.edges[id].get('type') == EdgeType.DEFINITION.value]
    print(f"Num definition edges: {len(definition_edges)}")
    for edge in definition_edges[:10]:
        print(edge)
        print(graph.edges[edge]) """
    
    """ nodes = ['124.a']
    while len(nodes) > 0:
        node_id = nodes.pop()
        print(node_id)
        print_node_content(node_id)
        print("\n\n")
        neighbors = list(graph.adj[node_id].keys())
        nodes.extend(neighbors) """
        
    """ type_counts = {}
    for node in graph.nodes:
        try:
            node_type = graph.nodes[node]['type']
            if node_type in type_counts:
                type_counts[node_type] += 1
            else:
                type_counts[node_type] = 1
        except:
            print(f"Node {node} does not have type")
            
    print(type_counts) """
    
    # print("Content of 124:")
    # print_node_content('124')
    # print("\n\n")
    # print("Content of 124.a.table.1:")
    # print_node_content('124.a.table.1')
    
    # visualize_neighbors('San Francisco Planning')
    # visualize_neighbors(' 124.')
            
# TODO: 
# add interpretation edges (e.g. "Planning code - Interpretations" has per-section interpretations)
# add appendices -- every e.g. appendix "5" (article 10 > "Appendices to article 10") is treated as one big section right now
# 