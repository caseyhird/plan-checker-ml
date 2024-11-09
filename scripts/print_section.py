import json
import sys

section_number = sys.argv[1]

CODES_JSON_PATH = './codes/san_francisco-ca-planning.json'

with open(CODES_JSON_PATH, 'r') as file:
    codes_json = json.load(file)

section = [code for code in codes_json if code['section'] == section_number][0]
print(section)
