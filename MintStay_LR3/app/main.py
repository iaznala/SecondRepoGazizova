from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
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
    if os.getenv("MINTSTAY_SEED", "1") == "1":
        seed_catalog()
    yield

app=FastAPI(title='MintStay — ЛР №3. Подключение базы данных',version='0.1.0',lifespan=lifespan)
for module in (identity,catalog,booking,payment,testing):
    app.include_router(module.router)

@app.get('/health',tags=['Система'])
def health():return {'status':'ok','contexts':5}

app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True), name="web")
