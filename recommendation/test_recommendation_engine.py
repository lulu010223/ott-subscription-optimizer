
from dataclasses import replace

import numpy as np
import pytest

from recommendation.recommendation_engine import (
    RecommendationEngine,
    RecommendationRequest,
)
from recommendation.user_preference import (
    SelectedContent,
)
from recommendation.candidate_generator import Plan


# ==========================================
# 1. 테스트용 데이터 조회 객체
# ==========================================

class MockContentSource:

    def __init__(self):
        self.selected_calls = 0
        self.full_calls = 0

        self.rows = []

        for i in range(1, 14):
            vector = np.zeros(768)
            vector[0] = 1.0
            vector[1] = i * 0.05

            vector /= np.linalg.norm(vector)

            self.rows.append({
                "tmdb_id": i,
                "media_type": "movie",
                "title": f"Movie {i}",
                "genres": ["Action"],
                "keywords": ["hero"],
                "providers": (
                    ["Netflix"]
                    if i % 2 == 0
                    else ["Watcha"]
                ),
                "embedding": vector.tolist(),
            })

    def fetch_selected_contents(self, content_keys):
        self.selected_calls += 1

        keys = set(content_keys)

        rows = [
            row for row in self.rows
            if (row["tmdb_id"], row["media_type"])
            in keys
        ]

        contents = [
            SelectedContent(
                tmdb_id=row["tmdb_id"],
                media_type=row["media_type"],
                title=row["title"],
                genres=row["genres"],
                keywords=row["keywords"],
            )
            for row in rows
        ]

        embeddings = {
            (row["tmdb_id"], row["media_type"]):
                row["embedding"]
            for row in rows
        }

        return contents, embeddings

    def fetch_content_embeddings(self, limit=None):
        self.full_calls += 1

        if limit is None:
            return self.rows

        return self.rows[:limit]


class MockOptionSource:

    def __init__(self):
        self.calls = 0

    def fetch_all_options(self):
        self.calls += 1

        return [
            Plan(
                provider="Netflix",
                plan_name="Standard",
                price=13500,
                ads=False,
            ),
            Plan(
                provider="Netflix",
                plan_name="Ad-supported Standard",
                price=7000,
                ads=True,
            ),
            Plan(
                provider="Watcha",
                plan_name="Basic",
                price=7900,
                ads=False,
            ),
        ]


# ==========================================
# 2. 공통 테스트 환경
# ==========================================

@pytest.fixture
def engine():
    return RecommendationEngine(
        content_source=MockContentSource(),
        option_source=MockOptionSource(),
    )


@pytest.fixture
def request_data():
    return RecommendationRequest(
        selected_content_keys=[
            (1, "movie"),
            (2, "movie"),
            (3, "movie"),
        ],
        budget=30000,
    )


def get_recommendations(result):
    return [
        result.recommendations.balanced,
        result.recommendations.budget_friendly,
        result.recommendations.coverage_maximized,
    ]


# ==========================================
# 3. 정상 추천 및 분석 결과 검증
# ==========================================

def test_recommendation_success(engine, request_data):
    result = engine.recommend(request_data)

    assert result.budget == 30000
    assert result.percentile == 90.0
    assert -1 <= result.threshold <= 1

    assert result.recommendations is not None

    assert (
        result.recommendations.total_candidate_count
        == 5
    )

    assert (
        result.recommendations.pareto_candidate_count
        > 0
    )

    for recommendation in get_recommendations(result):
        assert 0 <= recommendation.preference_coverage <= 1


def test_selected_contents_excluded(engine, request_data):
    result = engine.recommend(request_data)

    assert result.total_content_count == 13
    assert result.analyzed_content_count == 10
    assert result.relevant_content_count == 1


def test_budget_constraint(engine, request_data):
    request_data = replace(
        request_data,
        budget=10000,
    )

    result = engine.recommend(request_data)

    for recommendation in get_recommendations(result):
        assert recommendation.total_price <= 10000


def test_ads_excluded(engine, request_data):
    request_data = replace(
        request_data,
        allow_ads=False,
    )

    result = engine.recommend(request_data)

    for recommendation in get_recommendations(result):
        assert recommendation.has_ads is False


def test_max_combination(engine, request_data):
    request_data = replace(
        request_data,
        max_combination=1,
    )

    result = engine.recommend(request_data)

    assert (
        result.recommendations.total_candidate_count
        == 3
    )

    for recommendation in get_recommendations(result):
        assert len(recommendation.items) <= 1


# ==========================================
# 4. 예외 처리 검증
# ==========================================

def test_no_affordable_candidates(engine, request_data):
    request_data = replace(
        request_data,
        budget=1000,
    )

    with pytest.raises(
        ValueError,
        match="OTT 구독 후보가 없습니다",
    ):
        engine.recommend(request_data)

    assert engine.content_source.selected_calls == 0
    assert engine.content_source.full_calls == 0


def test_selected_content_mismatch(engine, request_data):
    request_data = replace(
        request_data,
        selected_content_keys=[
            (1, "movie"),
            (2, "movie"),
            (999, "movie"),
        ],
    )

    with pytest.raises(
        ValueError,
        match="조회 결과가 일치하지 않습니다",
    ):
        engine.recommend(request_data)

    assert engine.content_source.full_calls == 0


def test_no_analysis_contents(engine, request_data):
    engine.content_source.rows = (
        engine.content_source.rows[:3]
    )

    with pytest.raises(
        ValueError,
        match="유사도 분석 대상 콘텐츠가 없습니다",
    ):
        engine.recommend(request_data)


def test_invalid_request_fails_before_query(
    engine,
    request_data,
):
    request_data = replace(
        request_data,
        budget=-1000,
    )

    with pytest.raises(ValueError):
        engine.recommend(request_data)

    assert engine.option_source.calls == 0
    assert engine.content_source.selected_calls == 0
    assert engine.content_source.full_calls == 0
