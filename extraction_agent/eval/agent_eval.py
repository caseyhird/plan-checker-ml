from extraction_agent.extraction_agent import ExtractionAgent
import logging
import time

if __name__ == "__main__":
    examples = [
        {
            "plans_file_path": "./plans/5214_Diamond_Height_plans.pdf",
            "plans_page_num": 5,
            "image_split_steps": (4,3),
            "project_description": "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested.",
            "address": "5214 Diamond Heights",
            "question": "Does this image show any signs for the project at 5214 Diamond Heights? If so, describe each sign including location, properties, and dimensions."
        },
        {
            "plans_file_path": "./plans/1918_Powell_plans.pdf",
            "plans_page_num": 10,
            "image_split_steps": (4,3),
            "project_description": "Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process.",
            "address": "1918 Powell",
            "question": "Does this image show the rear yard of 1918 Powell? If so, what is the depth of the rear yard of 1918 Powell?"
        },
        {
            "plans_file_path": "./plans/60_Carmelita_plans.pdf",
            "plans_page_num": 1,
            "image_split_steps": (4,3),
            "project_description": "Certificate of Appropriateness for new dormer at gable roof at rear of property with one new window facing the rear yard. New handrail at front stair.",
            "address": "60 Carmelita",
            "question": "Does this image show the rear yard of 60 Carmelita? If so, what is the depth of the rear yard of 60 Carmelita?"
        }
    ]
    num_iterations = 1
    
    for i, example in enumerate(examples):
        plans_file_path = example["plans_file_path"]
        plans_page_num = example["plans_page_num"]
        image_split_steps = example["image_split_steps"]
        project_description = example["project_description"]
        address = example["address"]
        question = example["question"]
        for j in range(num_iterations):
            logging.basicConfig(level=logging.INFO, filename=f"./extraction_agent/eval/output/agent_eval_{time.strftime('%Y-%m-%d_%H-%M-%S')}.log")
            print(f"Example {i+1} Iteration {j+1}:")
            agent = ExtractionAgent(plans_file_path, plans_page_num, image_split_steps)
            answer = agent.answer_question(question, project_description)
            logging.info(f"Final answer: {answer}")
            print(f"Final answer: {answer}")
            print("\n\n")