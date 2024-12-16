from extraction_agent.orchestrator_agent import OrchestratorAgent
import logging
import time

if __name__ == "__main__":
    examples = [
        {
            "plans_file_path": "./plans/5214_Diamond_Height_plans.pdf",
            "project_description": "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested.",
            "city": "San Francisco",
            "address": "5214 Diamond Heights",
            "question": "1. What is the depth of the rear yard of 5214 Diamond Heights?\n2. What is height of the ground floor of 5214 Diamond Heights?\n3. How many signs are being proposed for 5214 Diamond Heights? Describe each sign including its location, dimensions, and material."
        },
        {
            "plans_file_path": "./plans/1918_Powell_plans.pdf",
            "project_description": "Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process.",
            "city": "San Francisco",
            "address": "1918 Powell",
            "question": "1. What is the depth of the rear yard of 1918 Powell?\n2. What is height of the proposed structure at 1918 Powell?\n3. What is the area of the lot at 1918 Powell?"
        },
        {
            "plans_file_path": "./plans/60_Carmelita_plans.pdf",
            "project_description": "Certificate of Appropriateness for new dormer at gable roof at rear of property with one new window facing the rear yard. New handrail at front stair.",
            "city": "San Francisco",
            "address": "60 Carmelita",
            "question": "1. What is the height of the proposed structure at 60 Carmelita?\n2. What is depth of the rear yard of 60 Carmelita?"
        }
    ]
    num_iterations = 1
    
    for i, example in enumerate(examples):
        plans_file_path = example["plans_file_path"]
        project_description = example["project_description"]
        city = example["city"]
        address = example["address"]
        question = example["question"]
        for j in range(num_iterations):
            logging.basicConfig(level=logging.INFO, filename=f"./extraction_agent/eval/output/orchestrator_agent_eval_{time.strftime('%Y-%m-%d_%H-%M-%S')}.log")
            print(f"Example {i+1} Iteration {j+1}:")
            agent = OrchestratorAgent(plans_file_path, city, address, project_description)
            answer = agent.answer_questions(question)
            logging.info(f"Final answer: {answer}")
            print(f"Final answer: {answer}")
            print("\n\n")