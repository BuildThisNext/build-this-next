from abc import ABC, abstractmethod
from typing import List


class IVertexAIGateway(ABC):
    @abstractmethod
    def get_project_ideas(self, problem_statement: str) -> List[str]:
        pass

    @abstractmethod
    async def extract_problem_spaces(self, articles: list) -> list:
        pass