import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.container import container


logger = logging.getLogger(__name__)


async def run_news_pull():
    logger.info("Running scheduled news pull and processing...")
    
    try:
        # 1. Pull news articles
        pull_use_case = container.get_pull_news_articles_use_case()
        articles = await pull_use_case.execute()
        
        if articles:
            logger.info(f"Pulled {len(articles)} new articles.")
            # 2. Trigger the processing of all unprocessed articles
            process_use_case = container.get_process_news_into_problems_use_case()
            await process_use_case.execute()
        else:
            logger.info("No new articles pulled. Checking for any remaining unprocessed articles.")
            # Also run process in case there are leftover unprocessed articles from a previous failed run
            process_use_case = container.get_process_news_into_problems_use_case()
            await process_use_case.execute()

    except Exception as e:
        logger.error(f"An error occurred during the scheduled news run: {e}", exc_info=True)
    
    logger.info("Scheduled news pull and processing finished.")


class NewsScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    async def start(self):
        self.scheduler.add_job(run_news_pull, "interval", minutes=30)
        self.scheduler.start()
        logger.info("Scheduler started.")
