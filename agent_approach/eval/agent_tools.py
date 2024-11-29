import networkx as nx
import json
from agent_approach.vector_store import VectorStore

CODES_FILE = "./test_tree.graphml"
ROOT_NODE_ID = "San Francisco Planning Code"
codes_graph: nx.DiGraph = nx.read_graphml(CODES_FILE)

DICTIONARY_FILE = "./codes/san-francisco-ca-planning-definitions.json"
dictionary = json.load(open(DICTIONARY_FILE))

vector_store = VectorStore()

def embedding_search(query: str, top_n: int = 20) -> str:
    """
    Find the top N sections by content embedding similarity.
    
    Args:
        query: The query to search for. This will be embedded and compared to the section contents.
        top_n: The number of sections to return.
    """
    search_results = vector_store.search(query, top_n)
    ids = [result.metadata["id"] for result in search_results]
    results = []
    for id in ids:
        title = codes_graph.nodes[id].get('title', 'No title')
        path = " --> ".join(_get_section_path(id))
        results.append(f"{id}: {title}\nPath: {path}")
    return "\n".join(results)

def get_section_contents(section_id: str) -> str:
    """
    Get the contents of a section, including any title, text, table, or image in this section, plus references to any children.
    
    Args:
        section_id: The ID of the section to get the contents of.
        Articles can be searched with id="ARTICLE.<num>" (e.g. "ARTICLE.1"), sections or subsections can be searched with id="<num>" or "<num>.<letter>" (e.g. "124", "124.1", "124.2.a")
        Tables can be searched with id="<num>.table.<num>" (e.g. "124.table.1") and images with id="<num>.image.<num>" (e.g. "124.image.1")
    """
    # TODO: only show parts that should exist in the section
    # TODO: maybe show children/descendants too?
    node = codes_graph.nodes[section_id]
    id_str = f"ID: {section_id}"
    title_str = f"Title: {node.get('title', '')}" if node.get('title', '') != '' else None
    text_str = f"Text: {node.get('text', '')}" if node.get('text', '') != '' else None
    table_str = f"Table: {node.get('table', '')}" if node.get('table', '') != '' else None
    image_str = f"Image: {node.get('image', '')}" if node.get('image', '') != '' else None
    children = view_section_children(section_id)
    children_str = f"Children: {children}" if children != '' else None
    return "\n".join(filter(lambda x: x is not None, [id_str, title_str, text_str, table_str, image_str, children_str]))

def view_section_children(section_id: str) -> str:
    """
    For the graph-structured planning code, get the id and title of each child of a section.
    
    Args:
        section_id: The ID of the section to get the children of, e.g. 124, 125.1, 324.2.a, etc.
    """
    children = codes_graph.successors(section_id)
    results = []
    for child in sorted(children):
        title = codes_graph.nodes[child].get('title', '')
        if title == '':
            title = 'No title'
        results.append(f"{child}: {title}")
    return "\n".join(results)

def view_section_descendants(section_id: str) -> str:
    """
    For the graph-structured planning code, get the id and title of each descendant of a section.
    
    Args:
        section_id: The ID of the section to get the descendants of, e.g. 124, 125.1, 324.2.a, etc.
    """
    descendants = nx.descendants(codes_graph, section_id)
    return "\n".join(f"{descendant}: {codes_graph.nodes[descendant].get('title', 'No title')}" for descendant in descendants)

def _get_section_path(section_id: str) -> list[str]:
    path = nx.shortest_path(codes_graph, ROOT_NODE_ID, section_id)
    steps = []
    for i in range(len(path)):
        node_id = path[i]
        node_title = codes_graph.nodes[node_id].get('title', '')
        if node_title == '':
            node_title = 'No title'
        steps.append(f"{node_id}: {node_title}")
    return steps

def view_section_path(section_id: str) -> str:
    """
    Get the id and title of each section in the path from the root to the given section.
    
    Args:
        section_id: The ID of the section to get the path to, e.g. 124, 125.1, 324.2.a, etc.
    """
    return "\n".join(_get_section_path(section_id))

def view_root_section() -> str:
    """
    Get the id and title of the root section.
    """
    node_title = codes_graph.nodes[ROOT_NODE_ID].get('title', 'No title')
    return f"{ROOT_NODE_ID}: {node_title}"

def get_dictionary_definition(term: str) -> str:
    """
    Gets the definition of a term from the SF Planning Code dictionary.
    
    Args:
        term: The term to get the definition of.
    
    Returns:
        The definition of the term, or "" if the term is not found.
    """
    return dictionary.get(term, "")

# TODO: maybe add a generic search engine API for other definitions, concepts?

# TODO: figure out functions for accessing BIM/IFC data