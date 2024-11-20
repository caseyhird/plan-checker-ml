from bs4 import BeautifulSoup
import re

# optimized using section 102 of the codes
class DictionaryParser:
    def __init__(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as file:
            html_content = file.read()

        self.soup = BeautifulSoup(html_content, "html.parser")

    # TODO: make this more robust to different subheadings
    # Honestly, the definitions sections are short enough that maybe this can be parsed manually
    def _extract_dictionary_per_letter(self, subsoup):
        dictionary = {}

        for div in subsoup.find_all('div'):
            for span in div.find_all('span'):
                if span.get('style') and re.search(r'font-weight: bold;font-style: italic', span.get('style')):
                    key = span.text.strip()
                elif span.get('style') and re.search(r'font-weight: normal;font-style: normal', span.get('style')):
                    value = span.text.strip()
                    dictionary[key] = value

        return dictionary

    # TODO: a few sections of H still violate this
    def extract_dictionary(self):
        top_level_divs = self.soup.select('body > div')
        # no Q definitions, so have to skip over this
        # top_level_divs = top_level_divs[1:17] + top_level_divs[18:-1]

        top_level_divs = top_level_divs[20]

        for div in top_level_divs:
            dictionary = self._extract_dictionary_per_letter(div)
            print(dictionary)

if __name__ == "__main__":
    parser = DictionaryParser("./codes/san_francisco-ca-sec102.html")
    parser.extract_dictionary()
