import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.container import container


logger = logging.getLogger(__name__)


async def run_news_pull():
    logger.info("Running scheduled news pull...")
    news_service = container.get_news_service()
    await news_service.pull_and_process_news()
    logger.info("Scheduled news pull finished.")


class NewsScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    async def start(self):
        self.scheduler.add_job(run_news_pull, "interval", minutes=30)
        self.scheduler.start()
        logger.info("Scheduler started.")
