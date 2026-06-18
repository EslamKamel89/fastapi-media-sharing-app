from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query, status

from app.schemas import PostCreate, PostResponse

app = FastAPI(title="Media Sharing 📢")


@app.get("/health")
async def health():
    return {"status": "ok"}


text_posts = {
    1: {
        "title": "Exploring FastAPI Dependency Injection",
        "content": "Today I finally understood why dependency injection is so powerful in FastAPI. It keeps route handlers clean and makes shared logic reusable.",
    },
    2: {
        "title": "Building a Media Sharing API",
        "content": "Started working on a media sharing application with FastAPI. The project includes authentication, image uploads, and user-generated content.",
    },
    3: {
        "title": "Why Pydantic Makes Validation Easy",
        "content": "Pydantic automatically validates incoming request data and provides clear error messages. It saves a lot of manual validation work.",
    },
    4: {
        "title": "Learning Async Programming",
        "content": "Async functions seemed confusing at first, but understanding the event loop helped me see how FastAPI handles many requests efficiently.",
    },
    5: {
        "title": "Database Models vs Schemas",
        "content": "A useful lesson today: SQLAlchemy models represent database tables, while Pydantic schemas define API input and output formats.",
    },
    6: {
        "title": "JWT Authentication Explained",
        "content": "Implemented JWT authentication and learned how access tokens help APIs identify users without storing session data on the server.",
    },
    7: {
        "title": "Uploading Images to the Cloud",
        "content": "Integrated cloud image storage into the application. Uploading files directly to a media service keeps the API lightweight.",
    },
    8: {
        "title": "Understanding HTTP Status Codes",
        "content": "HTTP status codes are more important than I realized. Returning the correct code makes APIs easier to debug and consume.",
    },
    9: {
        "title": "Creating Reusable API Routers",
        "content": "Separated routes into dedicated router modules today. The project structure feels much cleaner and easier to scale.",
    },
    10: {
        "title": "My First Complete CRUD Feature",
        "content": "Finished implementing create, read, update, and delete operations for posts. Seeing the full request-to-database flow was satisfying.",
    },
}


@app.get("/posts")
async def get_all_posts(
    limit: Annotated[int | None, Query(ge=5)] = None,
) -> list[PostResponse]:
    posts = list(text_posts.values())
    if limit:
        posts = posts[:limit]
    return [PostResponse(**post) for post in posts]


@app.get("/posts/{id}")
async def get_post(id: Annotated[int, Path(gt=0)]) -> PostResponse:
    if id not in text_posts:
        raise HTTPException(
            detail="Post not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return PostResponse(**text_posts[id])


@app.post("/posts")
async def create_post(data: PostCreate) -> PostResponse:
    id = max(text_posts.keys()) + 1
    text_posts[id] = data.model_dump()
    return PostResponse(**text_posts[id])
