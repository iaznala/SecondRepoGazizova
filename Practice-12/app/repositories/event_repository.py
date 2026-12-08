from beanie import PydanticObjectId

from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate


class EventRepository:
    async def create(self, data: EventCreate) -> Event:
        return await Event(**data.model_dump()).insert()

    async def get_all(self) -> list[Event]:
        return await Event.find_all().to_list()

    async def get(self, event_id: PydanticObjectId) -> Event | None:
        return await Event.get(event_id)

    async def update(self, event_id: PydanticObjectId, data: EventUpdate) -> Event | None:
        event = await self.get(event_id)
        if event is None:
            return None
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if changes:
            await event.update({"$set": changes})
        return await self.get(event_id)

    async def delete(self, event_id: PydanticObjectId) -> bool:
        event = await self.get(event_id)
        if event is None:
            return False
        await event.delete()
        return True
