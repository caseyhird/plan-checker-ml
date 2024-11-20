from enum import Enum
import networkx as nx
from bs4 import BeautifulSoup, element
import re
import networkx as nx
from knowledge_graph.graph_types import NodeType, EdgeType

class SFPlanningCodesParser:
    def __init__(self, file_path: str, root_node_id: str, graph: nx.DiGraph):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()
        self.soup = BeautifulSoup(html_content, "html.parser")
        
        self.graph = graph
        self.root_node_id = root_node_id
        
    def _add_section_node(self, node_id: str):
        """
        Add a section node to the graph.
        
        Locates the appropriate parent node for this section based on its id 
        and adds the section node to the graph and an edge from the parent to this new node.
        """
        # Check that path to this node exists
        parent_node_id = self.root_node_id
        period_positions = [i for i, char in enumerate(node_id) if char == "."]
        for period_pos in period_positions:
            new_node_id = node_id[:period_pos]
            if new_node_id not in self.graph.nodes:
                self.graph.add_node(new_node_id, type=NodeType.SECTION.value)
                self.graph.add_edge(parent_node_id, new_node_id, type=EdgeType.HIERARCHY.value)
            parent_node_id = new_node_id
        self.graph.add_node(node_id, type=NodeType.SECTION.value)
        self.graph.add_edge(parent_node_id, node_id, type=EdgeType.HIERARCHY.value)
        
    def _add_content_node(self, parent_node_id: str, content: str):
        """
        Add a content node to the graph beneath the given parent node.
        
        Assigns a new id to this content node based on the number of existing content nodes
        beneath this parent node.
        """
        # check for existing content nodes as children of this parent
        existing_content_nodes = [n for n in self.graph.neighbors(parent_node_id) if self.graph.nodes[n]["type"] == NodeType.CONTENT.value]
        if len(existing_content_nodes) > 0:
            max_index = max([int(n.split(".")[-1]) for n in existing_content_nodes])
            new_index = max_index + 1
        else:
            new_index = 0
        node_id = f"{parent_node_id}.content.{new_index}"
        self.graph.add_node(node_id, type=NodeType.CONTENT.value, content=content)
        self.graph.add_edge(parent_node_id, node_id, type=EdgeType.CONTENT.value)
        
    class SubSectionType(Enum):
        TOP_LEVEL = 0
        LOWER_CASE = 1
        NUMBER = 2
        UPPER_CASE = 3
        ROMAN_NUMERAL = 4
        
    def _get_subsection_type(self, text: str) -> tuple[int, str]:
        """
        Identify the type of subsection based on the given text.
        
        Does so by checking for a prefix matching either
        "(<lower case letter>)", "(<number>)", "(<upper case letter>)", or "(<roman numeral>)"
        """
        # if starts with lower case letter
        if match := re.match(r"^\([a-z]\)\s.", text):
            return self.SubSectionType.LOWER_CASE, match.group(0).strip()[1:-1]
        # if starts with a number
        elif match := re.match(r"^\(\d+\)\s.", text):
            return self.SubSectionType.NUMBER, match.group(0).strip()[1:-1]
        # if starts with upper case letter
        elif match := re.match(r"^\([A-Z]\)\s.", text):
            return self.SubSectionType.UPPER_CASE, match.group(0).strip()[1:-1]
        # if starts with roman numeral #TODO need more checks?
        elif match := re.match(r"^\((i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii|xix|xx)\)\s.", text):
            return self.SubSectionType.ROMAN_NUMERAL, match.group(0).strip()[1:-1]
        else:
            return None, None
    
    def _get_content(self, text: str) -> str:
        """
        Extracts the content from the given text by removing any prefix that matches
        "(<lower case letter>)", "(<number>)", "(<upper case letter>)", or "(<roman numeral>)"
        """
        if text[0] == "(":
            end_parenthesis = text.find(")")
            return text[end_parenthesis+1:].strip()
        return text.strip()
    
    def _parse_section_header(self, text: str) -> tuple[str, str]:
        """
        Parses the given text to extract the section number and the remaining content.
        """
        match = re.match(r"^SEC\. \d+(\.\d+)?\.", text)
        if match:
            section_number = match.group(0)[4:]  # Extract the matched part
            remaining_content = text[match.end():]  # Extract the rest of the string
            return section_number.strip()[:-1], remaining_content.strip()
        else:
            return None, None
        
    def _is_section_end(self, text: str) -> bool:
        """
        Checks if the given text indicates the end of a section.
        """
        return (
            "(Added by Ord." in text or
            "Amended by Ord." in text or
            "amended by Ord." in text or
            "AMENDMENT HISTORY" in text
        )
    
    def _clean_table(self, table: element.Tag) -> str | None:
        """
        Cleans a BeautifulSoup table element by removing unnecessary attributes
        like styling and returns the cleaned table as a string.
        
        Args:
            table (bs4.element.Tag): The BeautifulSoup table element to clean.
        
        Returns:
            str: The cleaned table as a string.
        """
        # Check if the table has any rows or meaningful content
        rows = table.find_all('tr')
        if not rows:  # If no rows exist, return None
            return None

        # Remove all attributes from the table, its rows, and cells
        for element in table.find_all(True):  # Iterate over all descendants
            element.attrs = {}  # Clear all attributes
            
        def remove_empty_tags(tag):
            """
            Recursively remove tags with no meaningful content.
            """
            for child in tag.find_all(True):  # Find all child tags
                remove_empty_tags(child)  # Recursively process children
            # If a tag has no children and no text, decompose it
            if not tag.contents and (not tag.string or not tag.string.strip()):
                tag.decompose()

        remove_empty_tags(table)
        
        # Return None if the table becomes empty after cleanup
        if not table.find_all(True):  # If the table has no remaining tags
            return None

        # Return the cleaned table as a string
        return str(table)
    
    def _get_node_id(self, stack: list[tuple[int, str]]) -> str:
        """
        Generates a unique id for a node based on the given stack of subsection types and ids.
        """
        return ".".join([item[1] for item in stack])

    def parse(self) -> None:
        # find all div tags that are 1 level beneath body
        top_level_divs = self.soup.select('body > div')
        for section in list(top_level_divs):
            # Step 1: Find the section title
            children = list(section.children)
            children_pos = 0
            while children_pos < len(children) and children[children_pos].text.strip() == "":
                children_pos += 1
            
            title_element = children[children_pos]
            section_number, section_title = self._parse_section_header(title_element.text.strip())
            if section_number is None:
                continue
            if "[REPEALED.]" in section_title:
                continue
            self._add_section_node(section_number)
            
            # Step 2: Add all the children of this section
            section_stack = [(self.SubSectionType.TOP_LEVEL, section_number)]
            while children_pos < len(children):
                element = children[children_pos]
                children_pos += 1
                
                # Case 1: Element contains tables
                tables = element.find_all("table")
                for i, table in enumerate(tables):
                    table_content = self._clean_table(table)
                    if table_content is None:
                        continue
                    parent_node_id = self._get_node_id(section_stack)
                    self._add_content_node(parent_node_id, table_content)
                # If we had tables, skip the rest of the loop
                if len(tables) > 0:
                    continue

                # Case 2: Element contains text
                text = element.text.strip()
                if len(text) == 0:
                    continue
                if self._is_section_end(text):
                    # Break out of top level loop
                    children_pos = len(children)
                    continue
                
                content = self._get_content(text)
                if len(content) == 0:
                    continue
                
                # Step 3: Identify subsection for this block of text
                subsection_type, subsection_id = self._get_subsection_type(text)
                if subsection_type is None:
                    parent_node_id = self._get_node_id(section_stack)
                    self._add_content_node(parent_node_id, content)
                else:
                    # Need to add a new section node
                    for i, stack_item in enumerate(section_stack):
                        if stack_item[0] == subsection_type:
                            section_stack = section_stack[:i]
                            break
                    
                    section_stack.append((subsection_type, subsection_id))
                    new_section_node_id = self._get_node_id(section_stack)
                    self._add_section_node(new_section_node_id)
                    self._add_content_node(new_section_node_id, content)

if __name__ == "__main__":
    graph = nx.DiGraph()
    graph.add_node("San Francisco Planning", type=NodeType.SECTION.value)
    parser = SFPlanningCodesParser("./codes/san_francisco-ca-planning.html", "San Francisco Planning", graph)
    parser.parse()
    # save graph to file
    nx.write_graphml(graph, "./codes/sf_planning_codes_graph.graphml")
