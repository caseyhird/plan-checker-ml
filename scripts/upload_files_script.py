
from db.supabase_client import SupabaseClient

def upload_file(local_file_path: str, remote_file_path: str):
    supabase_client = SupabaseClient()
    supabase_client.upload_file(local_file_path, remote_file_path)

    
if __name__ == "__main__":
    for i in range(20):
        print(f"Uploading split {i}")
        upload_file(f"./split_{i}.graphml", f"graph/split_{i}.graphml")
        print(f"Uploaded split {i}")
