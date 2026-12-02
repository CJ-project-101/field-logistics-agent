from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, engine
from .routes import equipment_router, shipments_router, work_orders_router
from .seed import seed


@asynccontextmanager
async def lifespan(app):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed()
    yield


app = FastAPI(title='Field Logistics API', lifespan=lifespan)
for router in (equipment_router, shipments_router, work_orders_router):
    app.include_router(router)