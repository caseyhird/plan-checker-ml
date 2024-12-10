from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

print(llm.invoke("""
Give me all the section id titles from the SF planning code that apply to this project.

[
    address="5214 Diamond Heights Blvd, San Francisco, CA 94131",
    description="The Project proposes a 1,358 sf fitness studio in an existing vacant ground floor retail space, DBA Club Pilates. A Conditional Use Authorization for Formula Retail is requested.",
    zoning_info=ZoneInfo(
        zoning_district="NC-S - neighborhood commercial, shopping center",
        height_bulk_district="40-X",
        special_use_districts=["Central Neighborhoods Large Residence", "Family and Senior Housing Opportunity SUD"]
    )
)
"""))

