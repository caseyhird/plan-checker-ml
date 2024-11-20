import networkx as nx
from knowledge_graph.node import NodeType
from knowledge_graph.edge import EdgeType

def add_reference_edges(graph: nx.DiGraph, node_id: str) -> None:
    # print(f"Adding reference edges for {node_id}")
    
    content = graph.nodes[node_id]['content']
    
    ref_ids = []
    for ref_id in graph.nodes:
        if graph.nodes[ref_id]['type'] == NodeType.SECTION.value:
            if ref_id in content:
                ref_ids.append(ref_id)

    # print(f"Found references: {referenced_section_node_ids}")
    
    # remove references to any section <3 digits
    ref_ids = [id for id in ref_ids if len(id) >= 3]
    # print(f"After removing short references: {referenced_section_node_ids}")
    
    # remove any referenced section node ids that are ancestors of the current node
    ancestors = list(nx.ancestors(graph, node_id))
    ref_ids = [id for id in ref_ids if id not in ancestors]
    # print(f"After removing ancestors: {referenced_section_node_ids}")

    # remove any referenced section node ids that has a descendant that is also a referenced section node id
    # TODO: do this better
    to_remove = []
    for ref_id in ref_ids:
        descendants = list(nx.descendants(graph, ref_id))
        if any(descendant in ref_ids for descendant in descendants):
            to_remove.append(ref_id)
    ref_ids = [id for id in ref_ids if id not in to_remove]
    # print(f"After removing descendants: {referenced_section_node_ids}")
    
    for ref_id in ref_ids:
        # print(f"Adding reference edge: {node_id} -> {ref_id}")
        graph.add_edge(node_id, ref_id, type=EdgeType.REFERENCE.value)

if __name__ == "__main__":
    graph = nx.read_graphml("./codes/graph_embedder_output.graphml")
    for node_id in graph.nodes:
        if graph.nodes[node_id]['type'] == NodeType.CONTENT.value:
            if "5.d" not in node_id:
                add_reference_edges(graph, node_id)
    nx.write_graphml(graph, "./codes/graph_embedder_output_fixed.graphml")