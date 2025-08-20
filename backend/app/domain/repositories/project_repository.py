from abc import ABC, abstractmethod
from typing import List
from app.domain.entities.projects import Project

class IProjectRepository(ABC):
    @abstractmethod
    def save(self, project: Project) -> Project:
        pass

    @abstractmethod
    def get_all(self) -> List[Project]:
        pass