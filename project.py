from pydantic import BaseModel
from fastapi import UploadFile, File

class Project(BaseModel):
    file_path: str
    address: str
    description: str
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
