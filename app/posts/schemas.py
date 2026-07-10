from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.auth.schemas import UserRead


class PostBase(BaseModel):
    caption: str
    url: str
    file_type: str
    file_name: str
    owner_id: int
    imagekit_file_id: str


class PostCreate(PostBase):
    pass


class PostRead(PostBase):
    id: int
    created_at: datetime
    updated_at: datetime
    owner: UserRead
    is_owner: bool = False
    model_config = ConfigDict(from_attributes=True)
