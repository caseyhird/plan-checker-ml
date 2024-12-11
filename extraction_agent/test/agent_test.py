from extraction_agent.extraction_agent import ExtractionAgent

if __name__ == "__main__":
    plans_file_path = "./plans/5214_Diamond_Height_plans.pdf"
    plans_page_num = 5
    image_split_steps = (4,3)
    project_description = "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."
    question = "Describe each sign shown in these plans, including the location and dimensions of the sign."
    
    agent = ExtractionAgent(plans_file_path, plans_page_num, image_split_steps)
    answer = agent.answer_question(question, project_description)
    # print(answer)
