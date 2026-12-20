import logging
from dataclasses import dataclass
from typing import Protocol

from app.domain.entities.developer_profile import DeveloperProfile
from app.domain.entities.news import ProblemSpace
from app.domain.services.problem_space_matching import (
    MatchedProblemSpace,
    MatchSettings,
    RelevanceQuery,
    match_problem_spaces,
)

logger = logging.getLogger(__name__)


class MatchableProblemSpaces(Protocol):
    async def get_matchable_problem_spaces(self) -> list[ProblemSpace]: ...


class TextEmbedder(Protocol):
    async def generate_embeddings_for_text(self, text: str) -> list[float]: ...


@dataclass(frozen=True)
class MatchResult:
    matches: list[MatchedProblemSpace]
    total_count: int
    page: int
    limit: int
    relaxed: bool


class MatchProblemSpacesUseCase:
    def __init__(
        self,
        store: MatchableProblemSpaces,
        embedder: TextEmbedder,
        settings: MatchSettings,
    ):
        self._store = store
        self._embedder = embedder
        self._settings = settings

    async def execute(
        self,
        profile: DeveloperProfile,
        industry_tags: list[str] | None = None,
        page: int = 1,
        limit: int = 10,
    ) -> MatchResult:
        candidates = await self._store.get_matchable_problem_spaces()
        query = await self._relevance_query([*profile.interests, *(industry_tags or [])])
        outcome = match_problem_spaces(candidates, profile, self._settings, query)

        start = (page - 1) * limit
        return MatchResult(
            matches=outcome.matches[start : start + limit],
            total_count=len(outcome.matches),
            page=page,
            limit=limit,
            relaxed=outcome.relaxed,
        )

    async def _relevance_query(self, terms: list[str]) -> RelevanceQuery:
        if not terms:
            return RelevanceQuery(terms=[])
        try:
            embedding = await self._embedder.generate_embeddings_for_text(" ".join(terms))
        except Exception:
            logger.warning("Query embedding failed; matching Relevance by keywords", exc_info=True)
            embedding = None
        return RelevanceQuery(terms=terms, embedding=embedding)
