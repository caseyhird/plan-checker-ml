import json

definitions_path = './codes/dictionary_definitions.json'

with open(definitions_path, 'r') as file:
    definitions = json.load(file)
 
for key, value in definitions.items():
    print(f"Key: {key}, Value: {value}")
