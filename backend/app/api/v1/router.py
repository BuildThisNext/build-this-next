from fastapi import APIRouter
from app.api.v1.endpoints import news, projects

api_router = APIRouter()
api_router.include_router(news.router, prefix="/news", tags=["news"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])  
