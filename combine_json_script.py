import os
import json
import sys

plans_number = sys.argv[1]
combined_data = []
    
for filename in os.listdir('.'):
    if filename.endswith(".json"):
        file_path = os.path.join('.', filename)
        with open(file_path, "r") as file:
            data = json.load(file)
            combined_data.extend(data)

with open(f'example_results_combined_{plans_number}.json', 'w') as f:
    json.dump(combined_data, f)