import json
from db.supabase_client import SupabaseClient, TemplateInsert

def add_template_to_supabase(template: TemplateInsert):
    supabase_client = SupabaseClient()
    return supabase_client.add_template(template)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    template_id = add_template_to_supabase(
        TemplateInsert(
            type="test",
            template=[
                {"id": "124", "title": "BASIC FLOOR AREA RATIO."},
                {"id": "136", "title": "OBSTRUCTIONS OVER STREETS AND ALLEYS AND IN REQUIRED SETBACKS, YARDS, AND USABLE OPEN SPACE."},
                {"id": "145.1", "title": "FRONTAGES, OUTDOOR ACTIVITY AREAS, WALKUP FACILITIES, AND GROUND FLOOR USES AND STANDARDS IN COMMERCIAL, RESIDENTIAL-COMMERCIAL, NEIGHBORHOOD COMMERCIAL, MIXED USE, AND INDUSTRIAL DISTRICTS. > SEC. 145.1. STREET FRONTAGES IN NEIGHBORHOOD COMMERCIAL, RESIDENTIAL-COMMERCIAL, COMMERCIAL, AND MIXED USE DISTRICTS."}
            ]
        )
    )
    
    print(f"Template added with id: {template_id}")
