from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.seed import seed_catalog
import os
from app.db import initialize
from app.api import identity, catalog, booking, payment, testing
from app.services.testing import seed_scenarios

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    seed_scenarios()
    identity.seed_admin()
    if os.getenv("MINTSTAY_SEED", "1") == "1":
        seed_catalog()
    yield

app=FastAPI(title='MintStay — итоговый проект',version='1.0.0',lifespan=lifespan)
for module in (identity,catalog,booking,payment,testing):
    app.include_router(module.router)

@app.get('/health',tags=['Система'])
def health():return {'status':'ok','contexts':5}

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
@app.get('/', include_in_schema=False)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title":"MintStay — бронирование гостиниц", "year":2026})
@app.get('/workspace', include_in_schema=False)
def workspace(request: Request):
    return templates.TemplateResponse(request=request, name="workspace.html", context={"title":"MintStay — рабочий кабинет", "year":2026})
app.mount('/static', StaticFiles(directory=Path(__file__).parent / 'web'), name='static')
