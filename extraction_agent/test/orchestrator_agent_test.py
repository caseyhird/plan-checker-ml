from extraction_agent.orchestrator_agent import OrchestratorAgent

if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    pdf_path = "./plans/5214_Diamond_Height_plans.pdf"
    city = "San Francisco"
    address = "5214 Diamond Heights"
    project_description = "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."
    questions = "1. What is the depth of the rear yard of 5214 Diamond Heights?\n2. What is height of the ground floor of 5214 Diamond Heights?\n3. How many signs are being proposed for 5214 Diamond Heights? Describe each sign including its location, dimensions, and material."
    
    agent = OrchestratorAgent(pdf_path, city, address, project_description)
    answer = agent.answer_questions(questions)
    print(answer)