import networkx as nx

graph = nx.read_graphml("./test_tree.graphml")

node_id = "138.1.c.2.A.i"

print(graph.nodes[node_id])