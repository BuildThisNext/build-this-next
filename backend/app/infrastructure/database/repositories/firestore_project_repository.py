from typing import List
from google.cloud.firestore_v1.async_client import AsyncClient
from app.domain.entities.projects import Project
from app.domain.repositories.project_repository import IProjectRepository


class FirestoreProjectRepository(IProjectRepository):
    def __init__(self, db: AsyncClient):
        self._db = db

    def save(self, project: Project) -> Project:
        # Implement the logic to save a project to Firestore
        # For now, just returning the project
        project_ref = self._db.collection("projects").document(project.id)
        project_ref.set(project.model_dump())
        return project

    def get_all(self) -> List[Project]:
        # Implement the logic to get all projects from Firestore
        # For now, returning an empty list
        return []
