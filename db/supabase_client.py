from enum import Enum
import os
from typing import Optional
from supabase import create_client, Client
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from extraction_agent.extraction_agent import FinalAnswerResponse

class Project(BaseModel):
    id: str
    name: str
    description: str
    creation_time: datetime
    analysis: str
    file_urls: list[str]
    owner_id: str
    address: str
    
    def _to_bullet_points(self, items: list[str]) -> str:
        return "\n- " + "\n- ".join(items)
    
    def to_string(self) -> str:
        result = f"Address: {self.address}\n"
        result += f"Description: {self.description}\n"
        return result
    
    # TODO: get actual city from address
    @property
    def city(self) -> str:
        return "San Francisco"
    
class TemplateItemType(Enum):
    ATOMIC = "atomic"
    COMPOSITE = "composite"

class TemplateItemInsert(BaseModel):
    template_id: str
    title: str
    type: TemplateItemType
    content: str
    question: Optional[str] = None
    
    # Tell Pydantic to convert Enums to their values when dumping
    model_config = ConfigDict(use_enum_values=True)


class TemplateItem(TemplateItemInsert):
    id: str

class TemplateInsert(BaseModel):
    name: str

class Template(TemplateInsert):
    id: str

class FinalAnswerStatus(Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_MORE_INFORMATION = "needs more information"
    NOT_APPLICABLE = "not applicable"

class FinalAnswer(FinalAnswerResponse):
    status: FinalAnswerStatus = Field(description="The status of the project, e.g. 'approved', 'rejected', 'needs more information'")
    
    # Tell Pydantic to convert Enums to their values when dumping
    model_config = ConfigDict(use_enum_values=True)


class AnswerBase(BaseModel):
    project_id: str
    template_item_id: str

class CompletedAnswer(AnswerBase, FinalAnswer):
    pass

class SupabaseClient:
    def __init__(self):
        url: str = os.getenv("SUPABASE_URL")
        key: str = os.getenv("SUPABASE_SECRET_KEY") # TODO: use normal key with some kind of auth
        self.supabase: Client = create_client(url, key)
        
    def get_project(self, project_id: str) -> Project:
        try:
            response = self.supabase.table("projects").select("*").eq("id", project_id).execute()
            project_data = response.data[0]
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
        
    def create_template(self, template: TemplateInsert) -> Template:
        try:
            template_dict = template.model_dump()
            response = self.supabase.table("plan_analysis_templates").insert(template_dict).execute()
            return Template(**response.data[0])
        except Exception as e:
            print(f"Error adding template {template}: {e}")
            raise e
        
    def create_template_items(self, template_items: list[TemplateItemInsert]) -> list[TemplateItem]:
        try:
            template_items_dicts = [item.model_dump() for item in template_items]
            print(f"dumped to dicts: {template_items_dicts}")
            response = self.supabase.table("plan_analysis_template_items").insert(template_items_dicts).execute()
            return [TemplateItem(**item) for item in response.data]
        except Exception as e:
            print(f"Error adding template items {template_items}: {e}")
            raise e
        
    def get_template_items(self, template_id: str) -> list[TemplateItem]:
        try:
            response = self.supabase.table("plan_analysis_template_items").select("*").eq("template_id", template_id).execute()
            return [TemplateItem(**item) for item in response.data]
        except Exception as e:
            print(f"Error getting template items for template {template_id}: {e}")
            raise e
        
    def get_template_item(self, template_item_id: str) -> TemplateItem:
        try:
            response = self.supabase.table("plan_analysis_template_items").select("*").eq("id", template_item_id).execute()
            return TemplateItem(**response.data[0])
        except Exception as e:
            print(f"Error getting template item {template_item_id}: {e}")
            raise e

    def create_empty_answers(self, answers: list[AnswerBase]) -> list[AnswerBase]:
        try:
            answers_dicts = [answer.model_dump() for answer in answers]
            print(answers_dicts)
            response = self.supabase.table("plan_analysis_template_item_answers").insert(answers_dicts).execute()
            print(response)
            # TODO: find better way to dump this
            return [AnswerBase(project_id=item["project_id"], template_item_id=item["template_item_id"]) for item in response.data]
        except Exception as e:
            print(f"Error creating answers: {e}")
            raise e
        
    def update_answer(self, answer: CompletedAnswer) -> None:
        try:
            self.supabase.table("plan_analysis_template_item_answers").update(answer.model_dump()).eq("project_id", answer.project_id).eq("template_item_id", answer.template_item_id).execute()
        except Exception as e:
            print(f"Error updating answer for template item {answer.template_item_id} and project {answer.project_id}: {e}")
            raise e
        
    def upload_file(self, local_file_path: str, remote_file_path: str):
        with open(local_file_path, 'rb') as f:
            response = self.supabase.storage.from_("plan-checker-files").upload(
                file=f,
                path=remote_file_path,
                file_options={"cache-control": "3600", "upsert": "false"},
            )
            return response
