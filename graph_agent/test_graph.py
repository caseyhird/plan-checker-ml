import networkx as nx
from pyvis.network import Network
import matplotlib.pyplot as plt

file_path = "./codes/sf_planning_codes_graph.graphml"
graph = nx.read_graphml(file_path)

def print_graph_stats():
    print(f"Num Nodes: {len(graph.nodes)}")
    print()
    print(f"Num Edges: {len(graph.edges)}")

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
    neighbors = list(graph.adj[node_id].keys())
    subgraph = graph.subgraph(neighbors).copy()
    visualize_graph_plt(subgraph, f"Neighbors of {node_id}")
    
def print_node_content(node_id):
    node = graph.nodes[node_id]
    print(node['content'])
    
if __name__ == "__main__":
    # print_graph_stats()
    # print_node_dfs('124')
    
    # create_and_visualize_subgraph('145.1')
    create_and_visualize_subgraph('145')
    
    # print("Content of 124:")
    # print_node_content('124')
    # print("\n\n")
    # print("Content of 124.a.table.1:")
    # print_node_content('124.a.table.1')
    
    # visualize_neighbors('San Francisco Planning')
    # visualize_neighbors(' 124.')
            
# TODO: 
# - put table in child node *only* -- adding to current node as well right now (e.g. 124)
# - Find better visualization
# - add edges and node types 
# - get depth 2 children -- e.g. should have 124.f.3 but not 124.3