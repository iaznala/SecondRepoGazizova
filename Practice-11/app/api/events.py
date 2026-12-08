from beanie import PydanticObjectId
from fastapi import APIRouter

from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/event", tags=["Events"])


@router.get("/", response_model=list[Event])
async def get_events():
    return await EventService().get_all()


@router.get("/{id}", response_model=Event)
async def get_event(id: PydanticObjectId):
    return await EventService().get(id)


@router.post("/new", status_code=201, response_model=Event)
async def create_event(data: EventCreate):
    return await EventService().create(data)


@router.put("/{id}", response_model=Event)
async def update_event(id: PydanticObjectId, data: EventUpdate):
    return await EventService().update(id, data)


@router.delete("/{id}")
async def delete_event(id: PydanticObjectId):
    return await EventService().delete(id)
