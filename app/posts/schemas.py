from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PostBase(BaseModel):
    caption: str
    url: str
    file_type: str
    file_name: str
    imagekit_file_id: str


class PostCreate(PostBase):
    pass


class PostRead(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
