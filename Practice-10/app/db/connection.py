from beanie import init_beanie
from pymongo import AsyncMongoClient

from app.core.config import settings
from app.models.event import Event
from app.models.user import User


async def init_database():
    client = AsyncMongoClient(settings.DATABASE_URL)
    try:
        await client.admin.command("ping")
        await init_beanie(
            database=client.get_default_database(),
            document_models=[Event, User],
        )
    except Exception:
        await client.close()
        raise
    return client
