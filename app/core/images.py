from imagekitio import AsyncImageKit

from app.core.settings import settings

image_kit = AsyncImageKit(
    private_key=settings.IMAGEKIT_PRIVATE_KEY,
)
