import os

def split_file(file_path, chunk_size, output_dir):
    """
    Splits a file into smaller chunks.
    
    :param file_path: Path to the input file.
    :param chunk_size: Size of each chunk in bytes.
    :param output_dir: Directory to save the output chunks.
    :return: List of output file paths.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    output_files = []
    with open(file_path, 'rb') as file:
        part_number = 1
        while chunk := file.read(chunk_size):
            output_file = os.path.join(output_dir, f"graph.part{part_number}")
            with open(output_file, 'wb') as chunk_file:
                chunk_file.write(chunk)
            output_files.append(output_file)
            part_number += 1
    
    return output_files

def recombine_files(file_parts):
    """
    Combines smaller files into a single file.
    
    :param file_parts: List of file parts in order.
    :param output_file: Path for the recombined output file.
    :return: Path to the recombined file.
    """
    combined_data = bytearray()

    for part in file_parts:
        with open(part, 'rb') as file_part:
            combined_data.extend(file_part.read())
    
    return bytes(combined_data)


if __name__ == "__main__":
    """ rec_file_bytes = recombine_files([f"./small_graph/small_graph.part{i}" for i in range(1, 4)])
    import networkx as nx
    import io
    graph = nx.read_graphml(io.BytesIO(rec_file_bytes))
    print(len(graph.nodes))
    print(len(graph.edges)) """
    
    NUM_BYTES_MB = 1e6
    split_file("./codes/graph_embedder_output_fixed.graphml", int(NUM_BYTES_MB*45), "graph_parts")

