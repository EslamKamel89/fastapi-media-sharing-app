from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.posts.models import Post

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_session),
):
    post = Post(
        caption=caption,
        url="dummy_url",
        file_type=file.content_type,
        file_name=file.filename,
    )
    session.add(post)
    await session.commit()
    await session.refresh(post)
    return post
