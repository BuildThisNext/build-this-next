from app.application.services.news_service import NewsService
from app.application.services.project_service import ProjectService
from app.core.container import container


def get_news_service() -> NewsService:
    return container.get_news_service()


def get_project_service() -> ProjectService:
    return container.get_project_service() 
