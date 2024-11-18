from enum import Enum
import networkx as nx
from bs4 import BeautifulSoup, element
import re
import networkx as nx

class SFPlanningCodesParser:
    def __init__(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()

        self.soup = BeautifulSoup(html_content, "html.parser")
        self.graph = nx.DiGraph()
        self.root_node_id = "San Francisco Planning"
        self.graph.add_node(self.root_node_id)
        
    class SubSectionType(Enum):
        TOP_LEVEL = 0
        LOWER_CASE = 1
        NUMBER = 2
        UPPER_CASE = 3
        ROMAN_NUMERAL = 4
        
    def _get_subsection_type(self, text: str) -> tuple[int, str]:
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
        if text[0] == "(":
            end_parenthesis = text.find(")")
            return text[end_parenthesis+1:].strip()
        return text.strip()
    
    def _parse_section_header(self, text: str) -> tuple[str, str]:
        match = re.match(r"^SEC\. \d+(\.\d+)?\.", text)
        if match:
            section_number = match.group(0)[4:]  # Extract the matched part
            remaining_content = text[match.end():]  # Extract the rest of the string
            return section_number.strip()[:-1], remaining_content.strip()
        else:
            return None, None
        
    def _is_section_end(self, text: str) -> bool:
        return "(Added by Ord." in text or "Amended by Ord." in text or "amended by Ord." in text
    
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
        return ".".join([item[1] for item in stack])

    def parse(self) -> None:
        # find all div tags that are 1 level beneath body
        top_level_divs = self.soup.select('body > div')
        for section in list(top_level_divs):
            # loop until we find first child div with text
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
            
            # Create section node
            self.graph.add_node(section_number)
            # account for being under another section
            # if we have 2 periods in section_number, get item up to and including first period
            if section_number.find(".") != -1:
                period_pos = section_number.find(".")
                base_section_number = section_number[:period_pos]
                self.graph.add_edge(base_section_number, section_number)
            else:
                self.graph.add_edge(self.root_node_id, section_number)
            
            section_stack = [(self.SubSectionType.TOP_LEVEL, section_number)]
            # Continue the loop through this section and check all children
            while children_pos < len(children):
                element = children[children_pos]
                children_pos += 1
                
                # Search for tables within the current element
                tables = element.find_all("table")
                for i, table in enumerate(tables):
                    table_content = self._clean_table(table)
                    if table_content is None:
                        continue
                    parent_node_id = self._get_node_id(section_stack)
                    table_node_id = f"{parent_node_id}.table.{i}"
                    self.graph.add_node(table_node_id, content=table_content)
                    self.graph.add_edge(parent_node_id, table_node_id)
                # don't want ot add table as plain text too
                if len(tables) > 0:
                    continue

                text = element.text.strip()
                if len(text) == 0:
                    continue
                if self._is_section_end(text):
                    continue
                
                content = self._get_content(text)
                if len(content) == 0:
                    continue
                
                # Identify subsection for this block of text
                subsection_type, subsection_id = self._get_subsection_type(text)
                if subsection_type is None:
                    current_node_id = self._get_node_id(section_stack)
                    if self.graph.nodes[current_node_id].get("content") is None:
                        self.graph.nodes[current_node_id]["content"] = content
                    else:
                        self.graph.nodes[current_node_id]["content"] += content
                    continue
                # Adjust stack if needed
                # If stack has an item of the same type, pop this and everything above it
                for i, stack_item in enumerate(section_stack):
                    if stack_item[0] == subsection_type:
                        section_stack = section_stack[:i]
                        break
                
                parent_node_id = self._get_node_id(section_stack)
                section_stack.append((subsection_type, subsection_id))
                new_node_id = self._get_node_id(section_stack)
                self.graph.add_node(new_node_id, content=content)
                self.graph.add_edge(parent_node_id, new_node_id)

if __name__ == "__main__":
    parser = SFPlanningCodesParser("./codes/san_francisco-ca-planning.html")
    parser.parse()
    # save graph to file
    nx.write_graphml(parser.graph, "./codes/sf_planning_codes_graph.graphml")
