from retrieval.plans.plans_retriever import PlansRetriever
from hardcode_approach.project import PlansInfo

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # plans_file = "./plans/100_Carmelita_plans.pdf"
    # plans_file = "./plans/13_Forest_Knolls_plans.pdf"
    # plans_file = "./plans/263_Lee_plans.pdf"
    plans_file = "./plans/1918_Powell_plans.pdf"
    plans_info = PlansInfo()
    
    retriever = PlansRetriever(plans_file)
    print("Retrieving project info for plans file: ", plans_file)
    plans_info = retriever.retrieve_info_from_pdf(plans_info)
    print("Plans info retrieved:")
    print(plans_info)