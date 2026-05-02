from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CommentCreateSchema(BaseModel):
    text: str

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "text": "Bu juda yaxshi post!"
            }
        }
    }


class CommentUpdateSchema(BaseModel):
    text: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {
                "text": "Yangilangan izoh"
            }
        }
    }


class CommentResponseSchema(BaseModel):
    id: int
    user_id: int
    post_id: int
    text: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}