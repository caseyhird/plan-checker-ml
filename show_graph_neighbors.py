import networkx as nx

graph = nx.read_graphml("./test_tree.graphml")

# node_id = "San Francisco Planning Code"
# node_id = "ARTICLE.1"
# node_id = "ARTICLE.1.2"
node_id = "121"

print(f"Neighbors of {node_id}:")
for neighbor in graph.neighbors(node_id):
    print(f"  {neighbor}: {graph.nodes[neighbor].get('title', '')}")
