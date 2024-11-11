import os
import json


combined_data = []
    
for filename in os.listdir('.'):
    if filename.endswith(".json"):
        file_path = os.path.join('.', filename)
        with open(file_path, "r") as file:
            data = json.load(file)
            combined_data.extend(data)

with open('example_results_combined.json', 'w') as f:
    json.dump(combined_data, f)