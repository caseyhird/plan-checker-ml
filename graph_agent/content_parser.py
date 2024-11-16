import networkx as nx
from bs4 import BeautifulSoup

class ContentParser:
    def __init__(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()

        self.soup = BeautifulSoup(html_content, "html.parser")
        
    def _move_level(self, id: str) -> int:
        # if id is lower case letter
        if len(id) == 1 and id.islower():
            return 1
        # if id is a number
        elif id.isdigit():
            return 2
        # if id is upper case letter
        elif len(id) == 1 and id.isupper():
            return 3
        # if id is roman numeral #TODO need more checks?
        elif id.startswith("i") or id.startswith("v"):
            return 4
        else:
            return 0

    def parse(self) -> None:
        # find all div tags that are 1 level beneath body
        body_children = self.soup.select('body > div')
        level = 0
        for section in list(body_children)[5:6]:
            # loop through all children of section
            for child in section.children:
                text = child.text.strip()
                if len(text) > 0:
                    if text[0] == "(" and text[2] == ")":
                        level = self._move_level(text[1])
                    elif text[0] == "(" and text[1] == "i":
                        end_parenthesis = text.find(")")
                        level = self._move_level(text[1:end_parenthesis])
                    print(level)
                    print(text)
            print("-" * 100)


if __name__ == "__main__":
    parser = ContentParser("./codes/san_francisco-ca-planning.html")
    parser.parse()
