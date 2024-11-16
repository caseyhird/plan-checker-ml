import networkx as nx
from bs4 import BeautifulSoup
import re

class ContentParser:
    def __init__(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()

        self.soup = BeautifulSoup(html_content, "html.parser")
        
    def _move_level(self, prev_level: int, text: str) -> tuple[int, str]:
        id = None
        # if starts with lower case letter
        if match := re.match(r"^\([a-z]\)\s.*", text):
            new_level = 1
            id = match.group(0)
        # if starts with a number
        elif match := re.match(r"^\(\d+\)\s.*", text):
            new_level = 2
            id = match.group(0)
        # if starts with upper case letter
        elif match := re.match(r"^\([A-Z]\)\s.*", text):
            new_level = 3
            id = match.group(0)
        # if starts with roman numeral #TODO need more checks?
        elif match := re.match(r"^\((i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii|xix|xx)\)\s.*", text):
            new_level = 4
            id = match.group(0)
        else:
            new_level = prev_level
        
        if abs(new_level - prev_level) > 1:
            raise ValueError(f"Invalid move from level {prev_level} to {new_level}")
        
        return new_level, id
    
    def _get_content(self, text: str) -> str:
        if text[0] == "(":
            end_parenthesis = text.find(")")
            return text[end_parenthesis+1:].strip()
        return text.strip()
    
    def _get_section_header(self, text: str) -> tuple[str, str]:
        match = re.match(r"^SEC\. \d+(\.\d+)?\.", text)
        if match:
            section_number = match.group(0)[4:]  # Extract the matched part
            remaining_content = text[match.end():]  # Extract the rest of the string
            return section_number, remaining_content.strip()
        else:
            return None, None

    # TODO: Once level goes above 0, if it goes back to 0 that's just the garbage at the 
    # end of the section so we can ignore it
    # TODO: Need to find some way of parsing out tables, e.g. 124, 136
    # identify with table or scrolltable tags. Get title from div at beginning. Content in tr tags
    def parse(self) -> None:
        # find all div tags that are 1 level beneath body
        top_level_divs = self.soup.select('body > div')
        for section in list(top_level_divs)[5:6]:
            # loop until we find first child div with text
            for i, child in enumerate(section.children):
                # check for section title, otherwise skip this top-level div
                text = child.text.strip()
                if len(text) == 0:
                    continue
                section_number, title = self._get_section_header(text)
                if section_number is None:
                    restart_pos = -1
                else:
                    restart_pos = i+1
                    # Create section node
                    print(f"Section number: {section_number}, Title: {title}")
                break
            
            # if no section title was found, skip this top-level div
            if restart_pos == -1:
                continue
            
            level = 0
            # Restart the loop through this section and check all children
            for child in list(section.children)[restart_pos:]:
                text = child.text.strip()
                if len(text) > 0:
                    level, id = self._move_level(level, text)
                    content = self._get_content(text)
                    if len(content) == 0:
                        continue
                    # If id not None Create subsection node
                    # else create content node
                    print(f"Level: {level}, ID: {id}, Content: {content}")
            
            print("-" * 100)

if __name__ == "__main__":
    parser = ContentParser("./codes/san_francisco-ca-planning.html")
    parser.parse()
