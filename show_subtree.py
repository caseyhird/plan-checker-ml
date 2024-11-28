import networkx as nx
import matplotlib.pyplot as plt

graph = nx.read_graphml("./test_tree.graphml")

node_id = "121.2"
print(f"Subtree of {node_id}")
subgraph = graph.subgraph(nx.descendants(graph, node_id))
plt.figure(figsize=(8, 6))
pos = nx.spring_layout(subgraph)  # Spring layout for visualization
nx.draw(subgraph, pos, with_labels=True, node_color="lightblue", edge_color="gray", node_size=700, font_size=10)
plt.title(f"Subtree of {node_id}")
plt.show()