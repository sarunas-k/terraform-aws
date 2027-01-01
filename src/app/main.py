from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.imds import fetch_metadata
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.instance_id = fetch_metadata("instance-id")
    app.state.availability_zone = fetch_metadata("placement/availability-zone")
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)
