from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.events import router as events_router
from app.api.users import router as users_router
from app.db.connection import init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = await init_database()
    try:
        yield
    finally:
        await client.close()


app = FastAPI(title="Event Planner — Practice 9", lifespan=lifespan)
app.include_router(events_router)
app.include_router(users_router)


@app.get("/", include_in_schema=False)
async def home():
    return RedirectResponse(url="/docs")
