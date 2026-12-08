from pathlib import Path

from beanie import PydanticObjectId
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.schemas.event import EventCreate, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/ui", tags=["Web interface"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


@router.get("/", include_in_schema=False)
async def event_list(request: Request):
    events = await EventService().get_all()
    return templates.TemplateResponse(request, "events.html", {"events": events})


@router.get("/new", include_in_schema=False)
async def new_event_form(request: Request):
    return templates.TemplateResponse(request, "form.html", {"event": None, "mode": "create"})


@router.post("/new", include_in_schema=False)
async def create_event_form(
    title: str = Form(min_length=1),
    image: str = Form(""),
    description: str = Form(min_length=1),
    tags: str = Form(""),
    location: str = Form(min_length=1),
):
    data = EventCreate(
        title=title.strip(), image=image.strip() or "https://placehold.co/800x500?text=Event",
        description=description.strip(), tags=[item.strip() for item in tags.split(",") if item.strip()],
        location=location.strip(),
    )
    event = await EventService().create(data)
    return RedirectResponse(url=f"/ui/{event.id}", status_code=303)


@router.get("/{id}", include_in_schema=False)
async def event_detail(request: Request, id: PydanticObjectId):
    event = await EventService().get(id)
    return templates.TemplateResponse(request, "detail.html", {"event": event})


@router.get("/{id}/edit", include_in_schema=False)
async def edit_event_form(request: Request, id: PydanticObjectId):
    event = await EventService().get(id)
    return templates.TemplateResponse(request, "form.html", {"event": event, "mode": "edit"})


@router.post("/{id}/edit", include_in_schema=False)
async def update_event_form(
    id: PydanticObjectId,
    title: str = Form(min_length=1),
    image: str = Form(""),
    description: str = Form(min_length=1),
    tags: str = Form(""),
    location: str = Form(min_length=1),
):
    data = EventUpdate(
        title=title.strip(), image=image.strip() or "https://placehold.co/800x500?text=Event",
        description=description.strip(), tags=[item.strip() for item in tags.split(",") if item.strip()],
        location=location.strip(),
    )
    await EventService().update(id, data)
    return RedirectResponse(url=f"/ui/{id}", status_code=303)


@router.post("/{id}/delete", include_in_schema=False)
async def delete_event_form(id: PydanticObjectId):
    await EventService().delete(id)
    return RedirectResponse(url="/ui", status_code=303)
