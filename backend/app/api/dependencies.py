from app.application.services.feedback_service import FeedbackService
from app.application.services.news_service import NewsService
from app.application.services.project_service import ProjectService
from app.application.use_cases.firestore.fetch_firestore_data_use_case import (
    FetchFirestoreDataUseCase,
)
from app.application.use_cases.news.get_articles_use_case import GetArticlesUseCase
from app.application.use_cases.news.process_news_into_problems_use_case import (
    ProcessNewsIntoProblemsUseCase,
)
from app.application.use_cases.news.pull_news_articles_use_case import (
    PullNewsArticlesUseCase,
)
from app.application.use_cases.projects.match_problem_spaces_use_case import (
    MatchProblemSpacesUseCase,
)
from app.application.use_cases.user_submissions.process_user_submission_use_case import (
    ProcessUserSubmissionUseCase,
)
from app.core.container import container
from app.infrastructure.agents.agent_pipeline import AgentPipeline


def get_news_service() -> NewsService:
    return container.get_news_service()


def get_project_service() -> ProjectService:
    return container.get_project_service()


def get_match_problem_spaces_use_case() -> MatchProblemSpacesUseCase:
    return container.get_match_problem_spaces_use_case()


def get_feedback_service() -> FeedbackService:
    return container.get_feedback_service()


# Use Case Dependencies - Modular Approach
def get_pull_news_articles_use_case() -> PullNewsArticlesUseCase:
    return container.get_pull_news_articles_use_case()


def get_process_news_into_problems_use_case() -> ProcessNewsIntoProblemsUseCase:
    return container.get_process_news_into_problems_use_case()


def get_fetch_firestore_data_use_case() -> FetchFirestoreDataUseCase:
    return container.get_fetch_firestore_data_use_case()


def get_agent_pipeline() -> AgentPipeline:
    return container.agent_pipeline


def get_articles_use_case() -> GetArticlesUseCase:
    return container.get_articles_use_case()


def get_process_user_submission_use_case() -> ProcessUserSubmissionUseCase:
    return container.get_process_user_submission_use_case()
