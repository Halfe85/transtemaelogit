import re
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal, Any

class ContentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    content_path: Literal["loadcontent", "loadscript"]
    content_key: str = Field(pattern=r"^[a-z][a-z0-9_]{0,47}$")
    action_key: str = Field(pattern=r"^[a-z][a-z0-9_]{0,47}$")
    content_data: dict[str, Any]

def valid_login(data):
    return set(data) == {"username", "password"} and all(isinstance(v, str) for v in data.values())

def valid_empty(data):
    return not data
