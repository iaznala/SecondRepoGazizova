from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.events import router as events_router
from app.api.users import router as users_router
from app.api.web import router as web_router
from app.db.connection import init_database

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = await init_database()
    try:
        yield
    finally:
        await client.close()


app = FastAPI(title="Event Planner — Practice 12", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(web_router)
app.include_router(events_router)
app.include_router(users_router)


@app.get("/", include_in_schema=False)
async def home():
    return RedirectResponse(url="/ui", status_code=302)
