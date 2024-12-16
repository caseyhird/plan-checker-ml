from extraction_agent.text_agent import TextAgent

if __name__ == "__main__":
    pdf_path = "./plans/5214_Diamond_Height_plans.pdf"
    page_num = 1
    city = "San Francisco"
    address = "5214 Diamond Heights"
    project_description = "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."
    questions = "What is the depth of the rear yard of 5214 Diamond Heights?"
    
    agent = TextAgent(pdf_path, city, address, project_description)
    answer = agent.check_page_for_answers(page_num, questions)
    print(answer)