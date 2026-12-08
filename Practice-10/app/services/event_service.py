from beanie import PydanticObjectId
from fastapi import HTTPException, status

from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    def __init__(self):
        self.repository = EventRepository()

    async def create(self, data: EventCreate):
        return await self.repository.create(data)

    async def get_all(self):
        return await self.repository.get_all()

    async def get(self, event_id: PydanticObjectId):
        event = await self.repository.get(event_id)
        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")
        return event

    async def update(self, event_id: PydanticObjectId, data: EventUpdate):
        event = await self.repository.update(event_id, data)
        if event is None:
            raise HTTPException(status_code=404, detail="Event not found")
        return event

    async def delete(self, event_id: PydanticObjectId):
        if not await self.repository.delete(event_id):
            raise HTTPException(status_code=404, detail="Event not found")
        return {"message": "Event deleted successfully"}
