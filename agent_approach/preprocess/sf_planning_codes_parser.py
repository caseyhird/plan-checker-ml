from enum import Enum
from typing import Optional
import networkx as nx
from bs4 import BeautifulSoup, element
import re
import networkx as nx
from knowledge_graph.graph_types import NodeType, EdgeType


"""
Exception sections:
- 102: all the definition sections are in top level divs (X, Y, Z is empty)
- 136: whole section is in a table for some reason
- 138: New Ordinance Notice (seems like there are a bunch of these)
- 167: New Ordinance Notice + contains next (repealed) section
- 249.19: New Ordinance Notice + it's empty
- Any "REPEALED" or "REDESIGNATED" sections
- 401: more definitions + has a New Ordinance Notice
- 401A: new way of formatting section id. Followed up with 411A.1, 411A.2, etc.
- 419.3, 419.5: double New Ordinance Notice, second actually contains content
- Article 9: change header format. Start having "Part <roman numeral>" before section titles.
- Article 10: change header format. Start having "Appendix <number> to Article <number>" before section titles.



"""


class SFPlanningCodesParser:
    def __init__(self, file_path: str, root_node_id: str, graph: nx.DiGraph):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()
        self.soup = BeautifulSoup(html_content, "html.parser")
        
        self.graph = graph
        self.root_node_id = root_node_id
        
    def _find_section_parent(self, node_id: str, current_article_id: str) -> str:
        """
        Find the parent node for a section node.
        
        Locates the appropriate parent node for this section based on its id.
        """
        # Check that path to this node exists
        parent_node_id = current_article_id
        period_positions = [i for i, char in enumerate(node_id) if char == "."]
        for period_pos in period_positions:
            new_node_id = node_id[:period_pos]
            if new_node_id in self.graph.nodes:
                parent_node_id = new_node_id
        return parent_node_id
        
    class SubSectionType(Enum):
        TOP_LEVEL = 0
        LOWER_CASE = 1
        NUMBER = 2
        UPPER_CASE = 3
        ROMAN_NUMERAL = 4
        
    def _get_subsection_type(self, text: str, raw_text: int) -> tuple[int, str]:
        """
        Identify the type of subsection based on the given text.
        
        Does so by checking for a prefix matching either
        "(<lower case letter>)", "(<number>)", "(<upper case letter>)", or "(<roman numeral>)"
        """
        # (i) can be used as roman numeral or lower case letter. Check how many \xa0 precede it and make a guess
        if match := re.match(r"^\(i\)\s.", text):
            num_nbsp_at_start = 0
            for char in raw_text:
                if char == '\xa0':  
                    num_nbsp_at_start += 1
                else:
                    break
            if num_nbsp_at_start >= 5:
                return self.SubSectionType.ROMAN_NUMERAL, "i"
            else:
                return self.SubSectionType.LOWER_CASE, "i"
        # if starts with roman numeral #TODO need more checks?
        elif match := re.match(r"^\((i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii|xix|xx)\)\s.", text):
            return self.SubSectionType.ROMAN_NUMERAL, match.group(0).strip()[1:-1]
        # if starts with lower case letter
        elif match := re.match(r"^\([a-z]\)\s.", text):
            return self.SubSectionType.LOWER_CASE, match.group(0).strip()[1:-1]
        # if starts with a number
        elif match := re.match(r"^\(\d+\)\s.", text):
            return self.SubSectionType.NUMBER, match.group(0).strip()[1:-1]
        # if starts with upper case letter
        elif match := re.match(r"^\([A-Z]\)\s.", text):
            return self.SubSectionType.UPPER_CASE, match.group(0).strip()[1:-1]
        else:
            return None, None
    
    def _get_content(self, text: str) -> str:
        """
        Extracts the content from the given text by removing any prefix that matches
        "(<lower case letter>)", "(<number>)", "(<upper case letter>)", or "(<roman numeral>)"
        """
        if len(text) == 0:
            return ""
        if text[0] == "(":
            end_parenthesis = text.find(")")
            return text[end_parenthesis+1:].strip()
        return text.strip()
    
    class SectionType(Enum):
        SECTION = 0
        ARTICLE = 1
        NEW_ORDINANCE_NOTICE = 2
    
    def _parse_section_header(self, text: str, current_node_id: str) -> tuple[Optional[SectionType], list[str]]:
        """
        Parse the text from first element in a section, to figure out what this section is and where it goes in the tree.
        
        Args:
            text: The text from the first element in a section.
            current_node_id: The id of the current node (before this one we are parsing).
        Returns:
            A list of strings:
            - section node id
            - section title
        """
        if match := re.match(r"^SEC\. \d+(\.\d+)?\.", text):
            section_id = match.group(0)[4:].strip()[:-1]  # Extract the matched part
            remaining_content = text[match.end():].strip()  # Extract the rest of the string
            if "[REPEALED.]" in remaining_content:
                return None, [None, None]
            return self.SectionType.SECTION, [section_id, remaining_content]
        # match: starts with "Article <anything>:"
        elif match := re.match(r"^ARTICLE .*:", text):
            article_id = match.group(0).strip()[:-1].replace(" ", ".")  # Extract the matched part and replace space with -
            remaining_content = text[match.end():].strip()  # Extract the rest of the string
            return self.SectionType.ARTICLE, [article_id, remaining_content]
        # match: "New Ordinance Notice"
        elif match := re.match(r"^New Ordinance Notice", text):
            return self.SectionType.NEW_ORDINANCE_NOTICE, [None, None]
        else:
            return None, [None, None]
        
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
    
    def _parse_section_tables(self, children: list[element.Tag], current_node_id: str, max_title_search: int = 5) -> list[element.Tag]:
        """
        Parse all the tables in a section. Returns remaining children after elements with tables are removed.
        """
        children_pos = 0
        indices_to_remove = []
        table_num = 1
        
        while children_pos < len(children):
            element = children[children_pos]
            children_pos += 1
            
            table_contents = []
            table_elements = element.find_all("scrolltable")
            if len(table_elements) == 0:
                continue
            
            indices_to_remove.append(children_pos-1)
            for table_element in table_elements:
                table_content = self._clean_table(table_element)
                if table_content is not None:
                    table_contents.append(table_content)
            
            if len(table_contents) == 0:
                continue
                    
            table_node_title = ""
            table_node_text = ""
                    
            if len(table_contents) > 1:
                # handle this special case
                if current_node_id == "249.80":
                    # second table is really just text
                    table_node_text = table_contents[1]
                    table_node_title = "Table 249.80-MR1 Land Uses(1)"
                    table_contents.pop(1)
                else:
                    print(f"Found multiple tables in 1 child div in section {current_node_id}. Skipping.")
                    continue

            # search backward for a div containing a title, starting from current element
            # check current element first
            
            if table_node_title == "":
                text = element.text.strip()
                title_pos = text.find("Table")
                if title_pos == -1:
                    title_pos = text.find("TABLE")
                if title_pos != -1:
                    # get start of "table" and assume space + 3 digits after (from 124)
                    # table_node_title = text[title_pos:title_pos+9].strip()
                    # search for <span> descendant of element that contains "Table" or "TABLE"
                    for child in element.descendants:
                        if ("Table" in child.text or "TABLE" in child.text):
                            # judgement call of whether this is a title or just text
                            child_text = child.text.strip()
                            if len(child_text) < 100:
                                table_node_title = child_text
                            else:
                                table_node_title = child_text[title_pos:title_pos+9].strip()
                            break
                # look backward if we didn't find a title
                if len(table_node_title) == 0:
                    title_search_pos = children_pos-1
                    while title_search_pos >= 0 and title_search_pos >= children_pos - max_title_search:
                        text = children[title_search_pos].text.strip()
                        title_search_pos -= 1   
                        title_pos = text.find("Table")
                        if title_pos == -1:
                            title_pos = text.find("TABLE")
                        if title_pos != -1:
                            # found it. Use all text from this div as title. Use text from other divs we searched as node "text", and remove all these elements
                            table_node_title = text
                            table_node_text += "\n".join([child.text.strip() for child in children[title_search_pos+1:children_pos-1]])
                            indices_to_remove.extend(range(title_search_pos+1, children_pos-1))
                            break

            table_node_id = f"{current_node_id}.table.{table_num}"
            table_num += 1
            self.graph.add_node(table_node_id, title=table_node_title, text=table_node_text, table=table_contents[0])
            self.graph.add_edge(current_node_id, table_node_id)

        """ for i in sorted(indices_to_remove, reverse=True):
            print(f"Removing child {i} from section {current_node_id}")
            print(children[i]) """
        return [child for i, child in enumerate(children) if i not in indices_to_remove]
    
    def _parse_section_images(self, element: element.Tag, current_node_id: str) -> None:
        images_urls = []
        for child in element.descendants:
            if child.name == "img":
                images_urls.append(child.attrs.get("src", ""))
        if len(images_urls) == 0:
            return
        
        # check if current node already has any image children
        num_existing_images = 0
        for child in self.graph.neighbors(current_node_id):
            if child.startswith(f"{current_node_id}.image."):
                num_existing_images += 1
        # add all images
        for i, url in enumerate(images_urls):
            image_node_id = f"{current_node_id}.image.{i+1+num_existing_images}"
            self.graph.add_node(image_node_id, image=url)
            self.graph.add_edge(current_node_id, image_node_id)
    
    def _parse_section_contents(self, children: list[element.Tag], current_node_id: str) -> None:
        children = self._parse_section_tables(children, current_node_id)
        section_stack = [(self.SubSectionType.TOP_LEVEL, current_node_id)]
        children_pos = 0
        while children_pos < len(children):
            element = children[children_pos]
            children_pos += 1
            
            self._parse_section_images(element, current_node_id)
            
            text = element.text.strip()
            if self._is_section_end(text):
                # Break out of top level loop
                children_pos = len(children)
                continue
            text_contents = self._get_content(text)
            
            if len(text_contents) == 0:
                continue
            
            # add new node if needed for this content. Include raw text bc we may need to count \xa0 (which replaces &nbsp;)
            subsection_type, subsection_id = self._get_subsection_type(text, element.text)
            if subsection_type is not None:
                for i, stack_item in enumerate(section_stack):
                    if stack_item[0] == subsection_type:
                        section_stack = section_stack[:i]
                        break
                
                new_node_title = ""
                # search for title by looking for any descendant of element that is a <span> with "font-weight: bold" style
                for child in element.descendants:
                    if child.name == "span" and "font-weight: bold" in child.attrs.get("style", ""):
                        new_node_title = child.text.strip()
                        break
                
                new_parent_id = ".".join([item[1] for item in section_stack])
                section_stack.append((subsection_type, subsection_id))
                new_node_id =  ".".join([item[1] for item in section_stack])
                self.graph.add_node(new_node_id, title=new_node_title)
                self.graph.add_edge(new_parent_id, new_node_id)
                current_node_id = new_node_id

            self.graph.nodes[current_node_id]["text"] = self.graph.nodes[current_node_id].get("text", "") + text_contents


    def parse(self) -> None:
        # find all div tags that are 1 level beneath body
        top_level_divs = self.soup.select('body > div')
        current_article_id = None
        current_node_id = None
        
        for section in list(top_level_divs):
            # First find the section title to figure out how to parse
            children = list(section.children)
            children_pos = 0
            while children_pos < len(children) and children[children_pos].text.strip() == "":
                children_pos += 1
            
            title_element = children[children_pos]
            section_type, parsed_header = self._parse_section_header(title_element.text.strip(), current_node_id)
            section_id, section_title = parsed_header
            
            if section_type is self.SectionType.ARTICLE and section_id == "ARTICLE.4":
                break
            elif section_id in ["102"]:
                continue
            elif section_type is None:
                continue
            elif section_type is self.SectionType.ARTICLE:
                self.graph.add_node(section_id, title=section_title)
                self.graph.add_edge(self.root_node_id, section_id)
                current_article_id = section_id
                current_node_id = section_id
                continue
            elif section_type is self.SectionType.SECTION:
                self.graph.add_node(section_id, title=section_title)
                self.graph.add_edge(self._find_section_parent(section_id, current_article_id), section_id)
                current_node_id = section_id
                self._parse_section_contents(children[children_pos+1:], section_id)
