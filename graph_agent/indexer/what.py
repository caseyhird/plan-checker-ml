import networkx as nx

graph = nx.DiGraph()

graph.add_node("1", content="Hello, world!")
print("Before: ")
for node in graph.nodes:
    print(graph.nodes[node])
print("\n\n")

nx.set_node_attributes(graph, {"1": {"other_attr": "other_value"}})
graph.nodes["1"]["another_attr"] = "another_value"

print("After: ")
for node in graph.nodes:
    print(graph.nodes[node])