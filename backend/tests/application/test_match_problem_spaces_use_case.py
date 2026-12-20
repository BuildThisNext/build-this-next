import pytest

from app.application.use_cases.projects.match_problem_spaces_use_case import (
    MatchProblemSpacesUseCase,
)
from app.domain.entities.news import ProblemSpace
from app.domain.services.problem_space_matching import MatchSettings
from tests.builders import make_problem_space, make_profile

pytestmark = pytest.mark.anyio

SETTINGS = MatchSettings(relevance_threshold=0.3, max_work_hours=1000)


class InMemoryProblemSpaceStore:
    def __init__(self, problem_spaces: list[ProblemSpace]):
        self.problem_spaces = problem_spaces

    async def get_matchable_problem_spaces(self) -> list[ProblemSpace]:
        return list(self.problem_spaces)


class FakeEmbedder:
    def __init__(self, embedding: list[float] | None = None, error: Exception | None = None):
        self.embedding = embedding or []
        self.error = error
        self.texts: list[str] = []

    async def generate_embeddings_for_text(self, text: str) -> list[float]:
        self.texts.append(text)
        if self.error:
            raise self.error
        return self.embedding


def use_case(
    problem_spaces: list[ProblemSpace], embedder: FakeEmbedder | None = None
) -> MatchProblemSpacesUseCase:
    return MatchProblemSpacesUseCase(
        InMemoryProblemSpaceStore(problem_spaces), embedder or FakeEmbedder(), SETTINGS
    )


def titles(result) -> list[str]:
    return [match.problem_space.title for match in result.matches]


async def test_pages_through_the_full_ranked_list():
    problem_spaces = [
        make_problem_space(title=f"Value {value} problem", value=value, solution_types=["other"])
        for value in (3, 9, 5, 7, 1)
    ]

    result = await use_case(problem_spaces).execute(make_profile(), page=2, limit=2)

    assert titles(result) == ["Value 5 problem", "Value 3 problem"]
    assert (result.total_count, result.page, result.limit) == (5, 2, 2)


async def test_a_page_past_the_end_is_empty_but_keeps_the_total():
    result = await use_case([make_problem_space()]).execute(make_profile(), page=3, limit=10)

    assert result.matches == []
    assert result.total_count == 1


async def test_embeds_interests_and_industry_tags_once():
    embedder = FakeEmbedder(embedding=[1.0, 0.0])
    problem_spaces = [make_problem_space(embeddings=[1.0, 0.0]) for _ in range(3)]
    profile = make_profile(interests=["climate"])

    await use_case(problem_spaces, embedder).execute(profile, industry_tags=["energy"])

    assert embedder.texts == ["climate energy"]


async def test_does_not_embed_without_interests_or_tags():
    embedder = FakeEmbedder(embedding=[1.0, 0.0])

    await use_case([make_problem_space()], embedder).execute(make_profile())

    assert embedder.texts == []


async def test_falls_back_to_keywords_when_embedding_the_query_fails():
    embedder = FakeEmbedder(error=RuntimeError("embedding provider down"))
    mentions = make_problem_space(title="About renewable energy", industry_tags=["energy"])
    other = make_problem_space(title="About hospital queues", primary_field="health")

    result = await use_case([mentions, other], embedder).execute(
        make_profile(), industry_tags=["energy"]
    )

    assert titles(result) == ["About renewable energy"]
    assert not result.relaxed


async def test_reports_a_relaxed_match():
    unrelated = make_problem_space(primary_field="health")

    result = await use_case([unrelated]).execute(make_profile(interests=["robotics"]))

    assert result.relaxed
    assert result.total_count == 1
