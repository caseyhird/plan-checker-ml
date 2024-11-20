import os
from supabase import create_client, Client
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Project:
    id: str
    name: str
    description: str
    creation_time: datetime
    analysis: dict
    file_urls: list[str]
    owner_id: str
    address: str
    zoning_districts: list[str]
    height_bulk_districts: list[str]
    special_use_districts: list[str]


class SupabaseClient:
    def __init__(self):
        url: str = os.getenv("SUPABASE_URL")
        key: str = os.getenv("SUPABASE_SECRET_KEY") # TODO: use normal key with some kind of auth
        self.supabase: Client = create_client(url, key)
        
    def get_project(self, project_id: str) -> Project:
        try:
            response = self.supabase.table("projects").select("*").eq("id", project_id).execute()
            project_data = list(response)[0][1][0]
            return Project(**project_data)
        except Exception as e:
            print(f"Error getting project {project_id}: {e}")
            raise e
