import sys
import os
import asyncio
import uvicorn
import logging

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.logging import configure_logging
from app.api.server import app
from app.infrastructure.scheduling.news_scheduler import NewsScheduler

# Configure logging
configure_logging()
logger = logging.getLogger("app")


async def main():
    logger.info("Starting Build This Next backend application")

    # Start the scheduler
    scheduler = NewsScheduler()
    scheduler_task = asyncio.create_task(scheduler.start())

    # Start the FastAPI app
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_config=None)
    server = uvicorn.Server(config)
    server_task = asyncio.create_task(server.serve())

    await asyncio.gather(scheduler_task, server_task)


if __name__ == "__main__":
    asyncio.run(main())
