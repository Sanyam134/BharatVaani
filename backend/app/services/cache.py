import redis.asyncio as redis

from app.config.settings import settings


redis_client = redis.from_url(
    settings.redis_url,
    decode_responses=True,
)


def create_cache_key(
    source_language: str,
    target_language: str,
    text: str,
) -> str:

    return (
        f"translation:"
        f"{source_language}:"
        f"{target_language}:"
        f"{text.strip().lower()}"
    )
