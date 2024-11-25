from models.chat_model import ChatModel
from tables.residential.rh_1d_district import RH1DDistrict

if __name__ == "__main__":
    import logging
    import sys
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    plans_file = "./plans/13_Forest_Knolls_plans.pdf"
    plans_model = ChatModel()

    file_upload = plans_model.client.files.create(
        file=open(plans_file, "rb"),
        purpose="assistants",
    )
    plans_model.file_ids.append(file_upload.id)
    
    rh_1d_district = RH1DDistrict()
    results = rh_1d_district.evaluate(plans_model)
    for rule, result in results.items():
        print(f"{rule}: {result.status}")
        for thought in result.chain_of_thought:
            print(f"  {thought}")
