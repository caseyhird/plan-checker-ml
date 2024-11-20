import json
from enum import Enum

CODES_JSON_PATH = './codes/san_francisco-ca-planning.json'

class CodeApplicabilityAssessor:
    class Part(Enum):
        FUNDAMENTAL_APPLICABILITY = "fundamental_applicability"
        SPECIFIED_APPLICABILITY = "specified_applicability"

    def __init__(self):
        self.codes_json = self._get_codes_json()

    def _get_codes_json(self) -> list[dict]:
        with open(CODES_JSON_PATH, 'r') as file:
            return json.load(file)
        
    def get_section(self, section_number: str, part: Part) -> str | None:
        section = [code for code in self.codes_json if code['section'] == section_number]
        if len(section) == 0:
            return None
        return section[0]['response'][part.value]
    
    def get_section_keys(self, min: int, max: int) -> list[str]:
        def to_int(key: str) -> int:
            try:
                return int(key)
            except ValueError:
                pass
            try:
                return int(key[:3])
            except ValueError:
                return 0
            
        return [code['section'] for code in self.codes_json if min <= to_int(code['section']) <= max]
 