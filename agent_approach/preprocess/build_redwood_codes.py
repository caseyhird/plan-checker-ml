from numbers_parser import Document
import networkx as nx

CODES_FILE_PATH = './codes/redwood-city-zoning-code-raw.numbers'
ROOT_NODE_ID = "Redwood City Zoning Code"

class RedwoodCodesParser:
    def __init__(self, file_path: str) -> None:
        # Load the .numbers document
        doc = Document(file_path)
        sheets = doc.sheets

        # Extract data from the first sheet
        sheet = sheets[0]
        table = sheet.tables[0]
        data = table.rows(values_only=True)

        # Get column headers and rows
        headers = data[0]
        self.rows = data[1:]

        # Find the indices of "Title" and "Content" columns
        self.title_idx = headers.index("Title")
        self.sub_title_idx = headers.index("Subtitle")
        self.content_idx = headers.index("Content")

        # Create a NetworkX graph
        self.graph = nx.DiGraph()
        self.graph.add_node(ROOT_NODE_ID, title=ROOT_NODE_ID)

    def parse(self) -> None:
        # Add nodes to the graph using "Title" as ID and "Content" as attribute
        for row in self.rows:
            node_id = row[self.title_idx].strip()
            if "Article" in node_id:
                node_id = node_id.upper().replace(" ", ".")
            node_title = row[self.sub_title_idx].strip() if row[self.sub_title_idx] else ""
            node_text = row[self.content_idx].strip() if row[self.content_idx] else ""
            self.graph.add_node(node_id, title=node_title, text=node_text)
            if "ARTICLE" in node_id:
                self.graph.add_edge(ROOT_NODE_ID, node_id)
            else:
                article_id = "ARTICLE." + node_id.split(".")[0]
                self.graph.add_edge(article_id, node_id)
            
    def save_graph(self, file_path: str) -> None:
        nx.write_graphml(self.graph, file_path)


if __name__ == "__main__":
    parser = RedwoodCodesParser(CODES_FILE_PATH)
    parser.parse()
    parser.save_graph("./redwood_zoning_tree.graphml")