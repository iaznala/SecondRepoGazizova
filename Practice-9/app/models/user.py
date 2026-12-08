from beanie import Document
from pydantic import EmailStr, Field


class User(Document):
    email: EmailStr
    password_hash: str
    event_ids: list[str] = Field(default_factory=list)

    class Settings:
        name = "users"
