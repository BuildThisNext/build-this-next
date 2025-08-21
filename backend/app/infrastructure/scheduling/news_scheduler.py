import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.core.container import container


logger = logging.getLogger(__name__)


async def run_news_pull():
    logger.info("Running scheduled news pull and processing...")
    
    # Pull news articles first
    pull_use_case = container.get_pull_news_articles_use_case()
    articles = await pull_use_case.execute()
    
    if articles:
        logger.info(f"Pulled {len(articles)} articles, now processing...")
        # Process the articles into problem spaces
        process_use_case = container.get_process_news_into_problems_use_case()
        problem_spaces = await process_use_case.execute(articles)
        logger.info(f"Processed {len(problem_spaces)} problem spaces")
    else:
        logger.info("No articles to process")
    
    logger.info("Scheduled news pull and processing finished.")


class NewsScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    async def start(self):
        self.scheduler.add_job(run_news_pull, "interval", minutes=30)
        self.scheduler.start()
        logger.info("Scheduler started.")
