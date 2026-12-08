from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import initialize
from app.api import identity, catalog, booking, payment, testing
from app.services.testing import seed_scenarios

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    seed_scenarios()
    yield

app=FastAPI(title='MintStay — ЛР №2. Микросервисные контексты',version='0.1.0',lifespan=lifespan)
for module in (identity,catalog,booking,payment,testing):
    app.include_router(module.router)

@app.get('/health',tags=['Система'])
def health():return {'status':'ok','contexts':5}
