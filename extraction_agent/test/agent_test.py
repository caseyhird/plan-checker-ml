from extraction_agent.extraction_agent import ExtractionAgent

if __name__ == "__main__":
    # plans_file_path = "./plans/5214_Diamond_Height_plans.pdf"
    # plans_file_path = "./plans/1918_Powell_plans.pdf"
    plans_file_path = "./plans/60_Carmelita_plans.pdf"
    # plans_page_num = 5
    # plans_page_num = 10
    plans_page_num = 1
    image_split_steps = (4,3)
    # project_description = "The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested."
    # project_description = "Revised scope of work to not demolish existing one-story garage. Construct a 3-story over basement two-family residence with off-street parking. Legalize legal nonconforming structure in rear through DBI unit verification process."
    project_description = "Certificate of Appropriateness for new dormer at gable roof at rear of property with one new window facing the rear yard. New handrail at front stair."
    # address = "5214 Diamond Heights"
    # address = "1918 Powell"
    address = "60 Carmelita"
    
    q1 = f"Does this image show the rear yard of {address}? If so, what is the depth of the rear yard of {address}?"
    q2 = f"Does this image show the front setback of {address}? If so, what is the depth of the front setback of {address}?"
    q3 = f"Does this image show any signs for the project at {address}? If so, describe each sign including location, properties, and dimensions."
    question = ""
    for i, q in enumerate([q1]):#, q2, q3]):
        question += f"{i+1}. {q}\n"
    
    agent = ExtractionAgent(plans_file_path, plans_page_num, image_split_steps)
    answer = agent.answer_question(question, project_description)
    for y, row in enumerate(agent.page_info.split_image_info):
        for x, image_info in enumerate(row):
            import base64
            import io
            from PIL import Image
            pil_image = Image.open(io.BytesIO(base64.b64decode(image_info.base64)))
            pil_image.save(f"./extraction_agent/test/output/piece_x{x}_y{y}.png")
    # print(answer)
