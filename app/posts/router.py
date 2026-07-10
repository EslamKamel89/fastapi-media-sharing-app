from typing import cast

import imagekitio
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Path,
    UploadFile,
    status,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.auth.models import User
from app.auth.users import current_active_user
from app.core.db import get_session
from app.core.images import image_kit
from app.posts.models import Post
from app.posts.schemas import PostRead

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(current_active_user),
):
    upload = None
    try:
        file_bytes = await file.read()
        upload = await image_kit.files.upload(
            file=file_bytes,
            file_name=file.filename or "",
        )
        post = Post(
            owner_id=user.id,
            caption=caption,
            url=upload.url,
            file_type=file.content_type,
            file_name=upload.name,
            imagekit_file_id=upload.file_id,
        )
        session.add(post)
        await session.commit()
        await session.refresh(post)
        return post
    except imagekitio.APIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )
    except Exception as exc:
        await session.rollback()
        if upload is not None:
            try:
                await image_kit.files.delete(upload.file_id or "")
            except Exception:
                pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )
    finally:
        await file.close()


@router.get("/feed", response_model=list[PostRead])
async def get_feed(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(current_active_user),
):
    stmt = select(Post).order_by(Post.id.desc()).options(joinedload(Post.owner))
    posts = (await session.execute(stmt)).scalars().all()
    for post in posts:
        post.is_owner = post.owner_id == user.id  # type: ignore
    return posts


@router.delete("/remove/{post_id}")
async def delete_post(
    post_id: int = Path(ge=1),
    session: AsyncSession = Depends(get_session),
    user: User = Depends(current_active_user),
):
    stmt = select(Post).where(Post.id == post_id, Post.owner_id == user.id)
    post = (await session.execute(stmt)).scalar_one_or_none()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="There is not post with this id",
        )
    try:
        await image_kit.files.delete(cast(str, post.imagekit_file_id))
    except imagekitio.APIError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    await session.delete(post)
    try:
        await session.commit()
    except Exception as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)
        )
    return {"message": "post deleted"}
