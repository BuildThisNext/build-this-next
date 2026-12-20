from app.application.services.news_service import NewsService
from app.application.services.project_service import ProjectService
from app.application.use_cases.projects.match_problem_spaces_use_case import (
    MatchProblemSpacesUseCase,
)
from app.domain.services.problem_space_matching import MatchSettings
from app.application.services.feedback_service import FeedbackService
from app.application.use_cases.news.pull_news_articles_use_case import (
    PullNewsArticlesUseCase,
)
from app.application.use_cases.news.process_news_into_problems_use_case import (
    ProcessNewsIntoProblemsUseCase,
)
from app.application.use_cases.news.get_articles_use_case import GetArticlesUseCase
from app.application.use_cases.firestore.fetch_firestore_data_use_case import (
    FetchFirestoreDataUseCase,
)
from app.application.use_cases.user_submissions.process_user_submission_use_case import (
    ProcessUserSubmissionUseCase,
)
from app.infrastructure.database.repositories.firestore_news_repository import (
    FirestoreNewsRepository,
)
from app.infrastructure.database.repositories.firestore_project_repository import (
    FirestoreProjectRepository,
)
from app.infrastructure.database.repositories.firestore_data_repository import (
    FirestoreDataRepository,
)
from app.infrastructure.database.repositories.firestore_feedback_repository import (
    FirestoreFeedbackRepository,
)
from app.infrastructure.gateways.event_registry_api import EventRegistryGateway
from app.infrastructure.llm.llm_factory import ConcreteLLMProviderFactory
from app.infrastructure.agents.agent_pipeline import AgentPipeline
from app.infrastructure.agents.user_submission_pipeline import UserSubmissionPipeline
from app.infrastructure.embedding.embedding_service import EmbeddingService
from app.core.agent_config import AgentConfigManager
from app.core.config import settings
from app.infrastructure.database.firestore_client import get_firestore_client


class Container:
    def __init__(self):
        self._db = None
        self._event_registry_gateway = None
        self._llm_factory = None
        self._agent_config_manager = None
        self._agent_pipeline = None
        self._user_submission_pipeline = None
        self._embedding_service = None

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
    def embedding_service(self):
        if self._embedding_service is None:
            self._embedding_service = EmbeddingService(
                llm_factory=self.llm_factory,
                embedding_model=settings.get_embedding_model(),
                embedding_provider=settings.get_embedding_provider(),
                max_retries=3,
                retry_delay=1.0
            )
        return self._embedding_service

    @property
    def agent_pipeline(self):
        if self._agent_pipeline is None:
            self._agent_pipeline = AgentPipeline(
                llm_factory=self.llm_factory,
                news_repository=FirestoreNewsRepository(self.db),
                config_manager=self.agent_config_manager,
                embedding_service=self.embedding_service,
            )
        return self._agent_pipeline

    @property
    def user_submission_pipeline(self):
        if self._user_submission_pipeline is None:
            self._user_submission_pipeline = UserSubmissionPipeline(
                llm_factory=self.llm_factory,
                config_manager=self.agent_config_manager,
                embedding_service=self.embedding_service,
            )
        return self._user_submission_pipeline

    def get_news_service(self) -> NewsService:
        news_repository = FirestoreNewsRepository(self.db)
        return NewsService(
            news_repository=news_repository,
            event_registry_gateway=self.event_registry_gateway,
        )

    def get_project_service(self) -> ProjectService:
        project_repository = FirestoreProjectRepository(self.db)
        news_repository = FirestoreNewsRepository(self.db)
        return ProjectService(
            project_repository=project_repository,
            news_repository=news_repository,
            embedding_service=self.embedding_service,
        )

    def get_match_problem_spaces_use_case(self) -> MatchProblemSpacesUseCase:
        return MatchProblemSpacesUseCase(
            store=FirestoreNewsRepository(self.db),
            embedder=self.embedding_service,
            settings=MatchSettings(
                relevance_threshold=settings.MATCH_RELEVANCE_THRESHOLD,
                max_work_hours=settings.MAX_WORK_HOURS_LIMIT,
            ),
        )

    def get_feedback_service(self) -> FeedbackService:
        feedback_repository = FirestoreFeedbackRepository(self.db)
        return FeedbackService(feedback_repository=feedback_repository)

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
            news_repository=news_repository, agent_pipeline=self.agent_pipeline
        )

    def get_fetch_firestore_data_use_case(self) -> FetchFirestoreDataUseCase:
        firestore_data_repository = FirestoreDataRepository(self.db)
        return FetchFirestoreDataUseCase(
            firestore_data_repository=firestore_data_repository
        )

    def get_articles_use_case(self) -> GetArticlesUseCase:
        news_repository = FirestoreNewsRepository(self.db)
        return GetArticlesUseCase(news_repository=news_repository)

    def get_process_user_submission_use_case(self) -> ProcessUserSubmissionUseCase:
        news_repository = FirestoreNewsRepository(self.db)
        return ProcessUserSubmissionUseCase(
            news_repository=news_repository, user_submission_pipeline=self.user_submission_pipeline
        )


container = Container()
