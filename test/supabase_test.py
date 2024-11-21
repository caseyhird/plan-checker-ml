from db.supabase_client import SupabaseClient

def test_get_project(project_id: str):
    supabase_client = SupabaseClient()
    project = supabase_client.get_project(project_id)
    return project

def test_update_project(project_id: str, analysis: str):
    supabase_client = SupabaseClient()
    supabase_client.update_project(project_id, analysis)

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    import sys
    
    test_function = sys.argv[1]
    project_id = "12f1e69e-3c0e-4b71-9932-97641c41fd5b"

    if test_function.startswith("get"):
        print(f"Testing get project {project_id}")
        project = test_get_project(project_id)
        print(project)
    elif test_function.startswith("up"):
        print(f"Testing update project {project_id}")
        analysis = "test my analysis"
        project = test_update_project(project_id, analysis)
        print(project)
