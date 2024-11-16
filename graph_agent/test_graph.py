import networkx as nx
import matplotlib.pyplot as plt
from pyvis.network import Network

file_path = "graph_1731729323.24892.graphml"
graph = nx.read_graphml(file_path)

print(f"Nodes: {graph.nodes}")
print()
print(f"Edges: {graph.edges}")

#nx.draw(graph, with_labels=True)
#plt.show()

net = Network(notebook=True)
net.from_nx(graph)
net.show("graph.html")
