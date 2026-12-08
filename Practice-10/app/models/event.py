from beanie import Document
from pydantic import Field


class Event(Document):
    title: str
    image: str
    description: str
    tags: list[str] = Field(default_factory=list)
    location: str

    class Settings:
        name = "events"
