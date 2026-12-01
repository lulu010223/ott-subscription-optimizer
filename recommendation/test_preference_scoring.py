
import numpy as np
import pytest

from recommendation.preference_scoring import (
    DEFAULT_PERCENTILE,
    validate_similarities,
    calculate_percentile_threshold,
    select_relevant_content_indices,
    calculate_threshold_excess_weights,
    build_scored_contents,
)

from recommendation.preference_coverage import (
    ScoredContent,
    calculate_weighted_preference_coverage,
)

from recommendation.candidate_generator import (
    Plan,
    CandidateGenerator,
)

from recommendation.candidate_evaluator import (
    evaluate_candidates,
)


# ==========================================
# 공통 테스트 데이터
# ==========================================

@pytest.fixture
def sample_scores():
    return np.array([
        0.70, 0.75, 0.80, 0.85, 0.90
    ])


@pytest.fixture
def sample_contents():
    return [
        {
            "tmdb_id": 1,
            "media_type": "movie",
            "title": "A",
            "providers": ["Netflix"],
        },
        {
            "tmdb_id": 2,
            "media_type": "movie",
            "title": "B",
            "providers": ["Disney+"],
        },
        {
            "tmdb_id": 3,
            "media_type": "movie",
            "title": "C",
            "providers": ["Netflix"],
        },
        {
            "tmdb_id": 4,
            "media_type": "movie",
            "title": "D",
            "providers": ["Watcha"],
        },
        {
            "tmdb_id": 5,
            "media_type": "movie",
            "title": "E",
            "providers": ["Netflix", "Watcha"],
        },
    ]


# ==========================================
# 1. 유사도 배열 유효성 검증 (8개)
# ==========================================

class TestValidateSimilarities:

    def test_valid_list(self):
        result = validate_similarities(
            [0.7, 0.8, 0.9]
        )

        assert isinstance(result, np.ndarray)
        assert result.dtype == np.float64
        assert np.allclose(result, [0.7, 0.8, 0.9])

    def test_valid_numpy_array(self, sample_scores):
        result = validate_similarities(sample_scores)

        assert np.array_equal(result, sample_scores)

    @pytest.mark.parametrize(
        "invalid_scores",
        [
            [],
            [[0.7, 0.8]],
            [0.8, np.nan],
            [0.8, np.inf],
            [-1.01, 0.8],
            [0.8, 1.01],
        ],
    )
    def test_invalid_similarities(self, invalid_scores):
        with pytest.raises(ValueError):
            validate_similarities(invalid_scores)


# ==========================================
# 2. Percentile Threshold 계산 (9개)
# ==========================================

class TestPercentileThreshold:

    @pytest.mark.parametrize(
        "percentile, expected",
        [
            (50, 0.80),
            (90, 0.88),
            (95, 0.89),
            (99, 0.898),
        ],
    )
    def test_percentile(
        self,
        sample_scores,
        percentile,
        expected,
    ):
        result = calculate_percentile_threshold(
            sample_scores,
            percentile,
        )

        assert result == pytest.approx(expected)

    def test_default_percentile(self, sample_scores):
        assert DEFAULT_PERCENTILE == 90.0

        assert calculate_percentile_threshold(
            sample_scores
        ) == pytest.approx(0.88)

    @pytest.mark.parametrize(
        "percentile",
        [-1, 100, np.nan],
    )
    def test_invalid_percentile(
        self,
        sample_scores,
        percentile,
    ):
        with pytest.raises(ValueError):
            calculate_percentile_threshold(
                sample_scores,
                percentile,
            )

    def test_equal_similarities(self):
        result = calculate_percentile_threshold(
            [0.8, 0.8, 0.8]
        )

        assert result == pytest.approx(0.8)


# ==========================================
# 3. 콘텐츠 선별 (7개)
# ==========================================

class TestRelevantContentSelection:

    def test_normal_selection(self, sample_scores):
        indices = select_relevant_content_indices(
            sample_scores,
            0.8,
        )

        assert indices.tolist() == [2, 3, 4]

    def test_boundary_included(self):
        indices = select_relevant_content_indices(
            [0.7, 0.8, 0.8, 0.9],
            0.8,
        )

        assert indices.tolist() == [1, 2, 3]

    def test_all_selected(self):
        indices = select_relevant_content_indices(
            [0.8, 0.8, 0.8],
            0.8,
        )

        assert indices.tolist() == [0, 1, 2]

    def test_none_selected(self):
        indices = select_relevant_content_indices(
            [0.7, 0.8, 0.9],
            0.95,
        )

        assert len(indices) == 0

    @pytest.mark.parametrize(
        "threshold",
        [-1.1, 1.1, np.nan],
    )
    def test_invalid_threshold(
        self,
        sample_scores,
        threshold,
    ):
        with pytest.raises(ValueError):
            select_relevant_content_indices(
                sample_scores,
                threshold,
            )


# ==========================================
# 4. Threshold Excess 가중치 계산 (9개)
# ==========================================

class TestThresholdExcessWeights:

    def test_normal_weights(self):
        weights = calculate_threshold_excess_weights(
            [0.84, 0.86, 0.89],
            0.83,
        )

        assert np.allclose(
            weights,
            [1/6, 0.5, 1.0],
        )

    def test_boundary_weight(self):
        weights = calculate_threshold_excess_weights(
            [0.83, 0.86, 0.89],
            0.83,
        )

        assert np.allclose(
            weights,
            [0.0, 0.5, 1.0],
        )

    def test_equal_similarities(self):
        weights = calculate_threshold_excess_weights(
            [0.8, 0.8, 0.8],
            0.8,
        )

        assert np.allclose(weights, [1, 1, 1])

    def test_single_content(self):
        weights = calculate_threshold_excess_weights(
            [0.9],
            0.8,
        )

        assert np.allclose(weights, [1.0])

    def test_negative_similarities(self):
        weights = calculate_threshold_excess_weights(
            [-0.5, -0.3, -0.1],
            -0.5,
        )

        assert np.allclose(
            weights,
            [0.0, 0.5, 1.0],
        )

    def test_below_threshold(self):
        with pytest.raises(ValueError):
            calculate_threshold_excess_weights(
                [0.7, 0.85, 0.9],
                0.8,
            )

    @pytest.mark.parametrize(
        "threshold",
        [-1.1, 1.1, np.inf],
    )
    def test_invalid_threshold(self, threshold):
        with pytest.raises(ValueError):
            calculate_threshold_excess_weights(
                [0.8, 0.9],
                threshold,
            )


# ==========================================
# 5. ScoredContent 생성 (8개)
# ==========================================

class TestBuildScoredContents:

    def test_normal_scoring(
        self,
        sample_contents,
        sample_scores,
    ):
        threshold, contents = build_scored_contents(
            sample_contents,
            sample_scores,
            percentile=50,
        )

        assert threshold == pytest.approx(0.8)
        assert len(contents) == 3

        assert all(
            isinstance(content, ScoredContent)
            for content in contents
        )

        assert [
            content.tmdb_id
            for content in contents
        ] == [3, 4, 5]

        assert np.allclose(
            [
                content.preference_score
                for content in contents
            ],
            [0.0, 0.5, 1.0],
        )

    def test_default_p90(
        self,
        sample_contents,
        sample_scores,
    ):
        threshold, contents = build_scored_contents(
            sample_contents,
            sample_scores,
        )

        assert threshold == pytest.approx(0.88)
        assert len(contents) == 1
        assert contents[0].tmdb_id == 5

        assert contents[0].preference_score == (
            pytest.approx(1.0)
        )

    def test_length_mismatch(
        self,
        sample_contents,
        sample_scores,
    ):
        with pytest.raises(ValueError):
            build_scored_contents(
                sample_contents,
                sample_scores[:-1],
            )

    def test_duplicate_content(
        self,
        sample_contents,
        sample_scores,
    ):
        with pytest.raises(ValueError):
            build_scored_contents(
                sample_contents + [sample_contents[0]],
                np.append(
                    sample_scores,
                    sample_scores[0],
                ),
            )

    def test_same_id_different_media_type(
        self,
        sample_contents,
        sample_scores,
    ):
        extra_content = {
            **sample_contents[0],
            "media_type": "tv",
        }

        _, contents = build_scored_contents(
            sample_contents + [extra_content],
            np.append(sample_scores, 0.95),
            percentile=0,
        )

        assert len(contents) == 6

        keys = {
            (content.tmdb_id, content.media_type)
            for content in contents
        }

        assert (1, "movie") in keys
        assert (1, "tv") in keys

    def test_missing_providers(
        self,
        sample_contents,
        sample_scores,
    ):
        sample_contents[-1]["providers"] = None

        _, contents = build_scored_contents(
            sample_contents,
            sample_scores,
        )

        assert contents[0].providers == []

    def test_equal_similarities(
        self,
        sample_contents,
    ):
        threshold, contents = build_scored_contents(
            sample_contents,
            [0.8] * len(sample_contents),
        )

        assert threshold == pytest.approx(0.8)
        assert len(contents) == 5

        assert all(
            content.preference_score == 1.0
            for content in contents
        )

    def test_empty_contents(self):
        with pytest.raises(ValueError):
            build_scored_contents([], [])


# ==========================================
# 6. 기존 추천 모듈 연동 (2개)
# ==========================================

class TestScoringIntegration:

    def test_weighted_coverage(
        self,
        sample_contents,
        sample_scores,
    ):
        _, contents = build_scored_contents(
            sample_contents,
            sample_scores,
            percentile=50,
        )

        test_cases = [
            (["Netflix"], 2/3),
            (["Watcha"], 1.0),
            (["Netflix", "Watcha"], 1.0),
            (["Disney+"], 0.0),
        ]

        for providers, expected in test_cases:
            coverage = (
                calculate_weighted_preference_coverage(
                    contents=contents,
                    selected_providers=providers,
                    threshold=0.0,
                )
            )

            assert coverage == pytest.approx(expected)

    def test_candidate_evaluator(
        self,
        sample_contents,
        sample_scores,
    ):
        _, contents = build_scored_contents(
            sample_contents,
            sample_scores,
            percentile=50,
        )

        options = [
            Plan(
                provider="Netflix",
                plan_name="Standard",
                price=13500,
                ads=False,
            ),
            Plan(
                provider="Watcha",
                plan_name="Basic",
                price=7900,
                ads=False,
            ),
        ]

        candidates = CandidateGenerator(
            options
        ).generate(budget=30000)

        evaluated = evaluate_candidates(
            candidates=candidates,
            contents=contents,
            threshold=0.0,
        )

        expected = {
            frozenset(["Netflix"]): 2/3,
            frozenset(["Watcha"]): 1.0,
            frozenset(["Netflix", "Watcha"]): 1.0,
        }

        assert len(evaluated) == 3

        for item in evaluated:
            assert item.preference_coverage == (
                pytest.approx(
                    expected[item.providers]
                )
            )
