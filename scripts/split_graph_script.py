import networkx as nx

def split_graph(graph: nx.Graph, num_splits: int) -> list[nx.Graph]:
    all_nodes = list(graph.nodes)
    split_size = len(all_nodes) // num_splits
    splits = [all_nodes[i:i+split_size] for i in range(0, len(all_nodes), split_size)]
    return [graph.subgraph(split).copy() for split in splits]


if __name__ == "__main__":
    graph = nx.read_graphml("./subgraph.graphml")
    splits = split_graph(graph, 20)
    for i, split in enumerate(splits):
        nx.write_graphml(split, f"./split_{i}.graphml")
