import datetime
from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging

from app.api.v1.router import api_router
from app.infrastructure.scheduling.news_scheduler import scheduler, setup_scheduler

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Setting up and starting scheduler...")
    setup_scheduler()
    scheduler.start()
    yield
    # Shutdown
    logger.info("Shutting down scheduler...")
    scheduler.shutdown()


app = FastAPI(
    title="Build This Next API",
    description="API for the Build This Next application, processing news into project ideas.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api")


@app.get("/", name="Health Check")
async def health_check():
    scheduler_ready = getattr(app.state, "scheduler_ready", False)

    return {
        "status": "ok" if scheduler_ready else "starting",
        "components": {"scheduler": "ready" if scheduler_ready else "not ready"},
    }
