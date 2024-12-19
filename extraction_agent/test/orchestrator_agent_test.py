from extraction_agent.orchestrator_agent import OrchestratorAgent

def test_full_review(pdf_path: str, city: str, address: str, project_description: str, questions: str):
    agent = OrchestratorAgent(pdf_path, city, address, project_description)
    answer = agent.full_review(questions)
    print(answer)
    
def test_text_review(pdf_path: str, city: str, address: str, project_description: str, questions: str):
    agent = OrchestratorAgent(pdf_path, city, address, project_description)
    answer = agent.text_review(questions)
    print(answer)

if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO, filename="./extraction_agent/test/output/orchestrator_agent_test.log")
    
    pdf_path = "./plans/5214_Diamond_Height_plans.pdf"
    city = "San Francisco"
    address = "5214 Diamond Heights"
    project_description = "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."
    questions = "1. What is the depth of the rear yard of 5214 Diamond Heights?\n2. What is height of the ground floor of 5214 Diamond Heights?\n3. How many signs are being proposed for 5214 Diamond Heights? Describe each sign including its location, dimensions, and material."
    
    # test_full_review(pdf_path, city, address, project_description, questions)
    test_text_review(pdf_path, city, address, project_description, questions)