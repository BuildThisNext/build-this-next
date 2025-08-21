from typing import List


from app.application.dtos import ProjectDTO
from app.domain.entities.projects import Project
from app.domain.repositories.project_repository import IProjectRepository


class ProjectService:
    def __init__(
        self,
        project_repository: IProjectRepository,
    ):
        self.project_repository = project_repository

    def get_project_ideas(self, problem_statement: str) -> List[str]:
        # TODO: Implement project idea generation using LangChain
        return ["Project idea functionality removed - implement with LangChain"]

    def save_project(self, project_data: ProjectDTO) -> Project:
        project = Project(
            id=project_data.id,
            user_id=project_data.user_id,
            problem_statement=project_data.problem_statement,
            project_ideas=project_data.project_ideas,
            created_at=project_data.created_at,
        )
        return self.project_repository.save(project)
