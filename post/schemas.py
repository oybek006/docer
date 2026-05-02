from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class PostCreateSchema(BaseModel):
    title: str
    content: str
    image: Optional[str] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "title": "",
                "content": "",
                "image": ""
            }
        }
    }


class PostUpdateSchema(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image: Optional[str] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "title": "",
                "content": "",
            }
        }
    }


class PostResponseSchema(BaseModel):
    id: int
    title: str
    content: str
    image: Optional[str] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}