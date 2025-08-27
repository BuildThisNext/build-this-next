import sys
import os
import asyncio
import uvicorn
import logging

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.logging import configure_logging
from app.api.server import app

# Configure logging
configure_logging()
logger = logging.getLogger("app")


async def main():
    logger.info("Starting Build This Next backend application")

    # The scheduler is now managed by the FastAPI lifespan events.
    # No need to create a separate task for it here.

    # Start the FastAPI app
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_config=None)
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
