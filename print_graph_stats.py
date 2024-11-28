import networkx as nx

graph = nx.read_graphml("./test_tree.graphml")

print(f"Number of nodes: {len(graph.nodes)}")
print(f"Number of edges: {len(graph.edges)}")
