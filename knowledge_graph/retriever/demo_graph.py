import networkx as nx
from io import BytesIO
from db.supabase_client import SupabaseClient
from concurrent.futures import ThreadPoolExecutor
import logging

def fetch_graph(i: int) -> tuple[int, bytes]:
    logging.info(f"Fetching graph part {i}")
    client = SupabaseClient()
    response = client.get_file(f"graph/graph.part{i}")
    return i, response

def load_demo_graph() -> nx.DiGraph:
    file_parts = []
    with ThreadPoolExecutor(max_workers=30) as executor:
        futures = [executor.submit(fetch_graph, i) for i in range(1, 29)]
        for future in futures:
            i, file_part = future.result()
            file_parts.append((i, file_part))
            logging.info(f"Loaded graph part {i}")

    sorted_file_parts = sorted(file_parts, key=lambda x: x[0])
    rec_file_bytes = b''.join([part[1] for part in sorted_file_parts])
    return nx.read_graphml(BytesIO(rec_file_bytes))
    
    
DEMO_GRAPH = load_demo_graph()
