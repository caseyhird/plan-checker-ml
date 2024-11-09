import json

CODES_JSON_PATH = './codes/san_francisco-ca-planning.json'

with open(CODES_JSON_PATH, 'r') as file:
    codes_json = json.load(file)

sections = [code['section'] for code in codes_json]

print(sections)