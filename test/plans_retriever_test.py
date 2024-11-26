from retrieval.plans.plans_retriever import PlansRetriever
from project import Project

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # plans_file = "./plans/100_Carmelita_plans.pdf"
    # plans_file = "./plans/13_Forest_Knolls_plans.pdf"
    plans_file = "./plans/263_Lee_plans.pdf"
    project = Project()
    
    retriever = PlansRetriever(plans_file)
    print("Retrieving project info for plans file: ", plans_file)
    project = retriever.retrieve_info_from_pdf(project)
    print("Project info retrieved:")
    print(project)
