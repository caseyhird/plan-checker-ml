from db.supabase_client import SupabaseClient

def do_test(project_id: str):
    supabase_client = SupabaseClient()
    project = supabase_client.get_project(project_id)
    return project

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    project_id = "12f1e69e-3c0e-4b71-9932-97641c41fd5b"
    print(f"Testing project {project_id}")
    project = do_test(project_id)
    print(project)
