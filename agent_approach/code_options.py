from enum import Enum

from pydantic import BaseModel

class Code(Enum):
    SF_PLANNING_CODE = "sf_planning_code"
    REDWOOD_ZONING_CODE = "redwood_zoning_code"

class CodeInfo(BaseModel):
    file_path: str
    root_node_id: str
    vector_store_path: str
    vector_store_collection_name: str

def get_code_info(code: Code) -> CodeInfo:
    return {
        Code.SF_PLANNING_CODE: CodeInfo(
            file_path="./sf_planning_tree.graphml", 
            root_node_id="San Francisco Planning Code", 
            vector_store_path="./chroma_db/sf_planning_chroma_db",
            vector_store_collection_name="sf_planning_code"
        ),
        Code.REDWOOD_ZONING_CODE: CodeInfo(
            file_path="./redwood_zoning_tree.graphml",
            root_node_id="Redwood City Zoning Code",
            # TODO: add vector store
            vector_store_path="./chroma_db/redwood_zoning_chroma_db",
            vector_store_collection_name="redwood_zoning_code"
        )
    }[code]

