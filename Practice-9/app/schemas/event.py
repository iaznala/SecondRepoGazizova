from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    title: str
    image: str
    description: str
    tags: list[str] = Field(default_factory=list)
    location: str

    model_config = ConfigDict(json_schema_extra={"example": {
        "title": "FastAPI Book Launch",
        "image": "https://example.com/image.png",
        "description": "Testing modular FastAPI application",
        "tags": ["python", "fastapi"],
        "location": "Ufa"
    }})


class EventUpdate(BaseModel):
    title: str | None = None
    image: str | None = None
    description: str | None = None
    tags: list[str] | None = None
    location: str | None = None
