import networkx as nx
from langchain_openai import ChatOpenAI
import os
import time

class AddMissingSectionTitles:
    def __init__(self, graph_path: str):
        self.graph = nx.read_graphml(graph_path)
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))
        
    def _find_nodes_without_titles(self) -> list[str]:
        nodes_without_titles = []
        for node in self.graph.nodes:
            title = self.graph.nodes[node].get("title", "")
            if title == "":
                nodes_without_titles.append(node)
        return nodes_without_titles
    
    def _add_node_title_from_text(self, node: str) -> None:
        text = self.graph.nodes[node]["text"]
        prompt = f"Here is the text from a section from the SF Planning Code. What should be the title of this section?: {text}\n\nThis will be used in an automated system, so please answer with exactly the title and include nothing else in your response."
        response = self.llm.invoke(prompt)
        title = response.content.strip()
        self.graph.nodes[node]["title"] = title
    
    # TODO: might be better to prompt with context about where this section sits in the code
    # TODO: for some min length of text should maybe just use the text as the title
    def _add_node_title_from_table(self, node: str) -> None:
        table = self.graph.nodes[node]["table"]
        prompt = f"Here is the table from a section from the SF Planning Code. What should be the title of this section?: {table}\n\nThis will be used in an automated system, so please answer with exactly the title and include nothing else in your response."
        response = self.llm.invoke(prompt)
        title = response.content.strip()
        self.graph.nodes[node]["title"] = title
    
    def _add_node_title_from_image(self, node: str) -> None:
        print(f"Skipping node {node} with image")
    
    def _add_node_title(self, node: str) -> None:
        # NOTE: nodes with text, table, image should be mutually exclusive. Should add some typing to enforce this.
        try:
            if self.graph.nodes[node].get("text", "") != "":
                self._add_node_title_from_text(node)
            elif self.graph.nodes[node].get("table", "") != "":
                self._add_node_title_from_table(node)
            elif self.graph.nodes[node].get("image", "") != "":
                self._add_node_title_from_image(node)
        except Exception as e:
            print(f"Error adding title for node {node}: {e}")
            print("Assuming errors will be rate limits, so sleeping for 10 seconds")
            time.sleep(10)
            
    def _count_nodes_with_titles(self) -> list[str]:
        print(f"Have {len(self.graph.nodes)} total nodes")
        nodes_without_titles = self._find_nodes_without_titles()
        print(f"Found {len(nodes_without_titles)} nodes without titles")
        return nodes_without_titles
        
    def add_titles(self) -> None:
        nodes_without_titles = self._count_nodes_with_titles()
        
        for i, node in enumerate(nodes_without_titles):
            if i % 100 == 0:
                print(f"Processed {i} nodes")
            self._add_node_title(node)
            
    def save(self, path: str) -> None:
        nx.write_graphml(self.graph, path)
            
if __name__ == "__main__":
    # add_missing_section_titles = AddMissingSectionTitles(graph_path="./test_tree.graphml")
    # add_missing_section_titles.add_titles()
    # add_missing_section_titles.save("./sf_planning_tree.graphml")
    add_missing_section_titles = AddMissingSectionTitles(graph_path="./sf_planning_tree.graphml")
    add_missing_section_titles._count_nodes_with_titles()
