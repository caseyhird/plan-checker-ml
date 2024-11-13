from bs4 import BeautifulSoup
from bs4.element import Tag, ResultSet
from dotenv import load_dotenv
import json
from openai import OpenAI
import concurrent.futures
import time

load_dotenv()

CODES_HTML_PATH = './codes/san_francisco-ca-planning.html'
CODES_JSON_PATH = './codes/san_francisco-ca-planning.json'

STRUCTURED_CODES_PROMPT = """

{full_code_section}

Above is a section of the SF planning code. Take this information and generate a detailed description in following json format: 

{structured_codes_json_example}

'fundamental_applicability' should not include anything written in the code, it should be criteria that help determine whether this code should be applied at all.
'specified_applicability' should be criteria actually given in the code that further determine whether this section needs to be reviewed for a given project
'requirements' should be logical statements that capture the restrictions imposed when this section of the code is applied to a project. Each statement should further help determine whether a specific requirement applies to a project, and if so how to determine if that requirement is being met. The 'source' should be an identifier for where in the full codes this requirement came from, e.g. 121, 232.1, or 245.3 (c) (3)

This output is going to be used downstream as input to another automated system, so don't include references to external information. Make sure that any information needed to make decisions is included in your response.
Also make sure that your response is 100% valid json so it can be parsed correctly, e.g. don't include any '```json' or '```' in your response.

"""

STRUCTURED_CODES_JSON_EXAMPLE = """
{
'fundamental_applicability': [str],
'specified_applicability': [str],
'requirements': [{
'requirement': str,
'source': str
}]
}
"""

class CodesHTMLParser:
    def _get_sections(self) -> ResultSet:
        with open(CODES_HTML_PATH, 'r') as f:
            html = f.read()
        soup = BeautifulSoup(html, 'html.parser')
        return soup.find_all('div', class_='Section')

    def _parse_section(self, section: Tag) -> list[str | None, list[str]]:
        section_title = section.find('a')
        if not section_title:
            return None, []

        key = section_title['title']
        vals = [section_title.parent.text.strip()]

        section_elements = section.find_next_sibling('div')
        while section_elements:
            text = section_elements.text.strip()
            if text and len(text) > 0:
                vals.append(text)
            section_elements = section_elements.find_next_sibling('div')

        return key, vals

    def __init__(self):
        sections_html = self._get_sections()

        self.sections_map: dict[str, list[str]] = {}

        for section in sections_html:
            key, vals = self._parse_section(section)
            if key is not None:
                self.sections_map[key] = vals

        # self.sections_map = self._base_filters()

    # Have some hardcoded sections that don't really need to be parsed
    def _base_filters(self) -> dict[str, list[str]]:
        # Anything less than 110 is just intro, definitions, etc.
        # Only do 100s for now since not really sure what we need
        def to_int(key: str) -> int:
            try:
                return int(key)
            except ValueError:
                pass
            try:
                return int(key[:3])
            except ValueError:
                return 0
        return {key: self.sections_map[key] for key in self.sections_map.keys() if to_int(key) >= 200 and to_int(key) < 300}
    

    def filter_out_sections(self, keys_to_remove: list[str]) -> None:
        self.sections_map = {key: self.sections_map[key] for key in list(self.sections_map.keys()) if key not in keys_to_remove}

    def get_section(self, key: str) -> list[str]:
        return self.sections_map.get(key, [])
    
    def get_section_keys(self) -> list[str]:
        return list(self.sections_map.keys())

class ChatModel:
    def __init__(self):
        self.client = OpenAI()

    def get_code_json(self, section: str) -> str:
        prompt = STRUCTURED_CODES_PROMPT.format(full_code_section=section, structured_codes_json_example=STRUCTURED_CODES_JSON_EXAMPLE)
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content

def process_section(section: str, parser: CodesHTMLParser, chat_model: ChatModel) -> dict:
    try:
        print(f"Getting JSON for section: {section}")
        section_text = "\n".join(parser.get_section(section))
        response = chat_model.get_code_json(section_text)
        json_response = json.loads(response)
        return {"section": section, "response": json_response}
    except Exception as e:
        print(f"Error getting JSON for section {section}: {e}")
        return {"section": section, "response": None, "error": str(e)}


def main():
    # first arg is num to do
    import sys
    num_to_do = int(sys.argv[1]) if len(sys.argv) > 1 else None
    if num_to_do is None:
        raise Exception("Must provide number of sections to do")

    print("Loading existing codes json...")
    with open(CODES_JSON_PATH, 'r') as f:
        codes_json: list[dict[str, str]] = json.load(f)

    print("Parsing codes...")
    parser = CodesHTMLParser()
    print(f"Found {len(parser.sections_map)} sections")

    print("Filtering sections already in json...")
    keys_to_remove = [code["section"] for code in codes_json]
    parser.filter_out_sections(keys_to_remove)

    print(f"Found {len(parser.sections_map)} sections after filtering")

    # get first num_to_do sections
    sections_to_do = list(parser.sections_map.keys())[:num_to_do]
    print(f"Doing {len(sections_to_do)} sections")


    print("Getting json from chat model...")
    chat_model = ChatModel()

    # TODO: reintroduce concurrency
    """ with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(process_section, section, parser, chat_model): section for section in sections_to_do}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result['response'] is not None:
                codes_json.append(result) """

    for section in sections_to_do:
        result = process_section(section, parser, chat_model)
        if result['response'] is not None:
            codes_json.append(result)
        if result.get('error', None) is not None and 'rate_limit_exceeded' in result['error']:
            # sleep 5 seconds
            time.sleep(5)

    print("Writing to json file...")
    with open(CODES_JSON_PATH, 'w') as f:
        json.dump(codes_json, f)

if __name__ == '__main__':
    main()