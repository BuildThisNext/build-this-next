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
            logger.info(
                f"Pulled {len(articles)} new articles. Starting one-by-one processing."
            )
            # 2. Trigger the processing for each new article
            process_use_case = container.get_process_news_into_problems_use_case()
            for _ in range(len(articles)):
                try:
                    await process_use_case.execute()
                except Exception as e:
                    logger.error(
                        f"An error occurred during single article processing in scheduler: {e}",
                        exc_info=True,
                    )
                    # Continue to the next article even if one fails
                    continue
        else:
            logger.info("No new articles pulled.")

    except Exception as e:
        logger.error(
            f"An error occurred during the scheduled news run: {e}", exc_info=True
        )

    logger.info("Scheduled news pull and processing finished.")


# Create a single scheduler instance
scheduler = AsyncIOScheduler()


def setup_scheduler():
    """Adds jobs to the scheduler."""
    scheduler.add_job(run_news_pull, "interval", minutes=30, id="run_news_pull")
    logger.info("News pull job added to the scheduler.")
