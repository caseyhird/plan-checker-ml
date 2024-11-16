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

    def extract_dictionary(self):
        for div in self.soup.find_all('div'):
            if div.get('id') and div.get('id').startswith('section'):
                dictionary = self._extract_dictionary_per_letter(div)
                print(dictionary)

if __name__ == "__main__":
    parser = DictionaryParser("./codes/san_francisco-ca-planning.html")
    parser.parse()