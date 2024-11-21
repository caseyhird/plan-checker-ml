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
                {"id": "121", "title": "MINIMUM LOT WIDTH AND AREA."},
                {"id": "124", "title": "BASIC FLOOR AREA RATIO."},
                {"id": "132", "title": "FRONT SETBACK AREAS IN RTO, RH, AND RM DISTRICTS AND FOR REQUIRED SETBACKS FOR PLANNED UNIT DEVELOPMENTS."},
                {"id": "134", "title": "REAR YARDS IN R, RC, NC, M, CMUO, MUG, MUO, MUR, RED, RED-MX, SPD, UMU, and WMUG DISTRICTS; AND LOT COVERAGE REQUIREMENTS IN C DISTRICTS."},
                {"id": "136", "title": "OBSTRUCTIONS OVER STREETS AND ALLEYS AND IN REQUIRED SETBACKS, YARDS, AND USABLE OPEN SPACE."},
                {"id": "140", "title": "ALL DWELLING UNITS IN ALL USE DISTRICTS TO FACE ON AN OPEN AREA."},
                {"id": "145.1", "title": "FRONTAGES, OUTDOOR ACTIVITY AREAS, WALKUP FACILITIES, AND GROUND FLOOR USES AND STANDARDS IN COMMERCIAL, RESIDENTIAL-COMMERCIAL, NEIGHBORHOOD COMMERCIAL, MIXED USE, AND INDUSTRIAL DISTRICTS. > SEC. 145.1. STREET FRONTAGES IN NEIGHBORHOOD COMMERCIAL, RESIDENTIAL-COMMERCIAL, COMMERCIAL, AND MIXED USE DISTRICTS."},
                {"id": "149", "title": "BETTER ROOFS; LIVING ROOF ALTERNATIVE."},
                {"id": "151", "title": "SCHEDULE OF REQUIRED OFF-STREET PARKING SPACES."},
                {"id": "155.2", "title": "BICYCLE PARKING: APPLICABILITY AND REQUIREMENTS FOR SPECIFIC USES."},
                {"id": "260.a", "title": "HEIGHT LIMITS: MEASUREMENT. > Method of Measurement."},
                {"id": "260.b", "title": "HEIGHT LIMITS: MEASUREMENT. > Exemptions."},
            ]
        )
    )
    
    print(f"Template added with id: {template_id}")
