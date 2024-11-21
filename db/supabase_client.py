import os
from supabase import create_client, Client
from datetime import datetime
from pydantic import BaseModel

class Project(BaseModel):
    id: str
    name: str
    description: str
    creation_time: datetime
    analysis: str
    file_urls: list[str]
    owner_id: str
    address: str
    zoning_districts: list[str]
    height_bulk_districts: list[str]
    special_use_districts: list[str]
    
    def _to_bullet_points(self, items: list[str]) -> str:
        return "\n- " + "\n- ".join(items)
    
    def to_string(self) -> str:
        result = f"Address: {self.address}\n"
        result += f"Description: {self.description}\n"
        result += f"Zoning districts: {self._to_bullet_points(self.zoning_districts)}\n"
        result += f"Height bulk districts: {self._to_bullet_points(self.height_bulk_districts)}\n"
        result += f"Special use districts: {self._to_bullet_points(self.special_use_districts)}\n"
        return result
    
    
class TemplateSection(BaseModel):
    id: str
    title: str

class TemplateInsert(BaseModel):
    type: str
    template: list[TemplateSection]

class Template(TemplateInsert):
    id: str
    


class SupabaseClient:
    def __init__(self):
        url: str = os.getenv("SUPABASE_URL")
        key: str = os.getenv("SUPABASE_SECRET_KEY") # TODO: use normal key with some kind of auth
        self.supabase: Client = create_client(url, key)
        
    def get_project(self, project_id: str) -> Project:
        try:
            response = self.supabase.table("projects").select("*").eq("id", project_id).execute()
            project_data = response.data[0]
            print(project_data)
            return Project(**project_data)
        except Exception as e:
            print(f"Error getting project {project_id}: {e}")
            raise e
        
    # TODO: setup real ORM
    def update_project(self, project_id: str, analysis: str) -> None:
        try:
            self.supabase.table("projects").update({"analysis": analysis}).eq("id", project_id).execute()
        except Exception as e:
            print(f"Error updating project {project_id}: {e}")
            raise e
        
    def get_template(self, template_id: str) -> Template:
        try:
            response = self.supabase.table("plan_analysis_templates").select("*").eq("id", template_id).execute()
            template_data = response.data[0]
            return Template.model_validate(template_data)
        except Exception as e:
            print(f"Error getting template {template_id}: {e}")
            raise e
        
    def add_template(self, template: Template):
        try:
            template_dict = template.model_dump()
            response = self.supabase.table("plan_analysis_templates").insert(template_dict).execute()
            return response.data[0]["id"]
        except Exception as e:
            print(f"Error adding template {template}: {e}")
            raise e
        
    def upload_file(self, local_file_path: str, remote_file_path: str):
        with open(local_file_path, 'rb') as f:
            response = self.supabase.storage.from_("plan-checker-files").upload(
                file=f,
                path=remote_file_path,
                file_options={"cache-control": "3600", "upsert": "false"},
            )
            return response

    def get_file(self, remote_file_path: str):
        response = self.supabase.storage.from_("plan-checker-files").download(
            remote_file_path
        )
        return response