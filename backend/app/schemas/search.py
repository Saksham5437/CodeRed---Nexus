import uuid
from typing import Literal

from pydantic import BaseModel


SearchScope = Literal[
    "all",
    "programs",
    "tables",
    "fields",
    "rules",
    "entities",
    "workspaces",
]


class SearchResultItemOut(BaseModel):
    id: str
    category: Literal["workspace", "program", "table", "field", "rule", "entity"]
    title: str
    subtitle: str
    target_path: str
    workspace_id: uuid.UUID | None = None


class GlobalSearchResponse(BaseModel):
    query: str
    scope: SearchScope
    graph_connected: bool
    items: list[SearchResultItemOut]
