
from db.supabase_client import SupabaseClient

def upload_file(local_file_path: str, remote_file_path: str):
    supabase_client = SupabaseClient()
    supabase_client.upload_file(local_file_path, remote_file_path)

    
if __name__ == "__main__":
    for i in range(1, 29):
        print(f"Uploading split {i}")
        upload_file(f"./graph_parts/graph.part{i}", f"graph/graph.part{i}")
        print(f"Uploaded split {i}")
