from app.application.services.news_service import NewsService
from app.application.services.project_service import ProjectService
from app.application.use_cases.news.pull_news_articles_use_case import PullNewsArticlesUseCase
from app.application.use_cases.news.process_news_into_problems_use_case import ProcessNewsIntoProblemsUseCase
from app.application.use_cases.firestore.fetch_firestore_data_use_case import FetchFirestoreDataUseCase
# Note: LLM use cases removed - functionality moved to specialized agents
from app.infrastructure.database.repositories.firestore_news_repository import (
    FirestoreNewsRepository,
)
from app.infrastructure.database.repositories.firestore_project_repository import (
    FirestoreProjectRepository,
)
from app.infrastructure.database.repositories.firestore_data_repository import (
    FirestoreDataRepository,
)
from app.infrastructure.gateways.event_registry_api import EventRegistryGateway
from app.infrastructure.llm.llm_factory import ConcreteLLMProviderFactory
from app.infrastructure.agents.agent_pipeline import AgentPipeline
from app.core.agent_config import AgentConfigManager
from app.domain.entities.llm import ModelProvider
from app.core.config import settings
from app.infrastructure.database.firestore_client import get_firestore_client


class Container:
    def __init__(self):
        self._db = None
        self._event_registry_gateway = None
        self._llm_factory = None
        self._agent_config_manager = None
        self._agent_pipeline = None

    @property
    def db(self):
        if self._db is None:
            self._db = get_firestore_client()
        return self._db



    @property
    def event_registry_gateway(self):
        if self._event_registry_gateway is None:
            self._event_registry_gateway = EventRegistryGateway(
                api_key=settings.EVENT_REGISTRY_API_KEY
            )
        return self._event_registry_gateway

    @property
    def llm_factory(self):
        if self._llm_factory is None:
            self._llm_factory = ConcreteLLMProviderFactory(
                config=settings.get_llm_provider_config()
            )
        return self._llm_factory

    @property
    def agent_config_manager(self):
        if self._agent_config_manager is None:
            self._agent_config_manager = AgentConfigManager()
        return self._agent_config_manager

    @property
    def agent_pipeline(self):
        if self._agent_pipeline is None:
            # Create LLM repository for agents (using default provider)
            llm_repository = self.llm_factory.create_llm(
                model_name=settings.OPENAI_DEFAULT_MODEL,
                provider=ModelProvider.OPENAI
            )
            self._agent_pipeline = AgentPipeline(
                llm_repository=llm_repository,
                config_manager=self.agent_config_manager,
                news_repository=FirestoreNewsRepository(self.db)
            )
        return self._agent_pipeline

    def get_news_service(self) -> NewsService:
        news_repository = FirestoreNewsRepository(self.db)
        return NewsService(
            news_repository=news_repository,
            event_registry_gateway=self.event_registry_gateway,
        )

    def get_project_service(self) -> ProjectService:
        project_repository = FirestoreProjectRepository(self.db)
        return ProjectService(
            project_repository=project_repository,
        )

    # Use Cases
    def get_pull_news_articles_use_case(self) -> PullNewsArticlesUseCase:
        news_repository = FirestoreNewsRepository(self.db)
        return PullNewsArticlesUseCase(
            news_repository=news_repository,
            event_registry_gateway=self.event_registry_gateway,
        )

    def get_process_news_into_problems_use_case(self) -> ProcessNewsIntoProblemsUseCase:
        news_repository = FirestoreNewsRepository(self.db)
        return ProcessNewsIntoProblemsUseCase(
            news_repository=news_repository,
            agent_pipeline=self.agent_pipeline
        )

    def get_fetch_firestore_data_use_case(self) -> FetchFirestoreDataUseCase:
        firestore_data_repository = FirestoreDataRepository(self.db)
        return FetchFirestoreDataUseCase(
            firestore_data_repository=firestore_data_repository
        )

    # Agent Pipeline Use Cases
    # Note: LLM functionality is now handled through the agent pipeline
    # Individual agents handle specialized text generation, chat, and embedding needs






container = Container()
