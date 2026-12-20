from fastapi import APIRouter
from app.api.v1.endpoints import news, projects, firestore, agents, feedback
from app.api.v1.endpoints.user_submissions import user_submissions

api_router = APIRouter()
api_router.include_router(news.router, prefix="/news", tags=["news"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(firestore.router, prefix="/firestore", tags=["firestore"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(
    user_submissions.router, prefix="/user-submissions", tags=["user-submissions"]
)
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
