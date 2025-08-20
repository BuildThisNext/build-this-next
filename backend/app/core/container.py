from app.application.services.news_service import NewsService
from app.application.services.project_service import ProjectService
from app.infrastructure.database.repositories.firestore_news_repository import (
    FirestoreNewsRepository,
)
from app.infrastructure.database.repositories.firestore_project_repository import (
    FirestoreProjectRepository,
)
from app.infrastructure.gateways.event_registry_api import EventRegistryGateway
from app.infrastructure.gateways.vertex_ai_gateway import VertexAIGateway
from app.core.config import settings
from app.infrastructure.database.firestore_client import get_firestore_client


class Container:
    def __init__(self):
        self._db = None
        self._vertex_ai_gateway = None
        self._event_registry_gateway = None

    @property
    def db(self):
        if self._db is None:
            self._db = get_firestore_client()
        return self._db

    @property
    def vertex_ai_gateway(self):
        if self._vertex_ai_gateway is None:
            self._vertex_ai_gateway = VertexAIGateway(
                api_key="",
                project_id=settings.VERTEX_PROJECT_ID,
                model_id=settings.VERTEX_MODEL_ID,
            )
        return self._vertex_ai_gateway

    @property
    def event_registry_gateway(self):
        if self._event_registry_gateway is None:
            self._event_registry_gateway = EventRegistryGateway(
                api_key=settings.EVENT_REGISTRY_API_KEY
            )
        return self._event_registry_gateway

    def get_news_service(self) -> NewsService:
        news_repository = FirestoreNewsRepository(self.db)
        return NewsService(
            news_repository=news_repository,
            event_registry_gateway=self.event_registry_gateway,
            vertex_ai_gateway=self.vertex_ai_gateway,
        )

    def get_project_service(self) -> ProjectService:
        project_repository = FirestoreProjectRepository(self.db)
        return ProjectService(
            project_repository=project_repository,
            vertex_ai_gateway=self.vertex_ai_gateway,
        )


container = Container()
