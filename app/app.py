from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.core.db import dispose_db, init_db
from app.posts.router import router as posts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("startup: performing lightweight app checks and actions")
    await init_db()
    print("startup COMPLETED")
    yield
    print("shutdown: cleaning up")
    await dispose_db()
    print("shutdown COMPLETED")


app = FastAPI(title="Media Sharing 📢", lifespan=lifespan)
app.include_router(posts_router)
app.include_router(auth_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
