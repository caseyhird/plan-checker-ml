import networkx as nx

def inspect_graph(graph: nx.Graph):
    print(f"Num Nodes: {len(graph.nodes)}")
    print(f"Num Edges: {len(graph.edges)}")
    print(graph.nodes)

if __name__ == "__main__":
    graph = nx.read_graphml("./subgraph.graphml")
    inspect_graph(graph)
