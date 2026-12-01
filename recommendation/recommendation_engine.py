from recommendation.user_preference import (
    UserPreferenceInput,
    build_user_preference_vector,
)

from recommendation.candidate_generator import (
    CandidateGenerator,
)

from recommendation.content_similarity import (
    calculate_cosine_similarities,
)

from recommendation.preference_scoring import (
    DEFAULT_PERCENTILE,
    build_scored_contents,
)

from recommendation.candidate_evaluator import (
    evaluate_candidates,
)

from recommendation.alternative_recommender import (
    recommend_alternatives,
)

from dataclasses import dataclass, field
from typing import Protocol

from recommendation.visualization_data import (
    RecommendedContent,
    build_recommended_contents,
    build_genre_distribution,
)

from recommendation.user_preference import (
    SelectedContent,
)

from recommendation.candidate_generator import (
    Plan,
)

from recommendation.alternative_recommender import (
    RecommendationResult,
)


ContentKey = tuple[int, str]


# ==========================================
# 1. 데이터 조회 인터페이스
# ==========================================

class ContentDataSource(Protocol):
    """콘텐츠 및 임베딩 조회 인터페이스."""

    def fetch_selected_contents(
        self,
        content_keys: list[ContentKey],
    ) -> tuple[
        list[SelectedContent],
        dict[ContentKey, list[float]],
    ]:
        ...

    def fetch_content_embeddings(
        self,
        limit: int | None = None,
    ) -> list[dict]:
        ...


class OTTOptionDataSource(Protocol):
    """OTT 요금제 및 결합 상품 조회 인터페이스."""

    def fetch_all_options(self) -> list[Plan]:
        ...


# ==========================================
# 2. 추천 엔진 입력 데이터
# ==========================================

@dataclass
class RecommendationRequest:
    """사용자의 OTT 추천 요청."""

    selected_content_keys: list[ContentKey]
    budget: int

    preferred_genres: list[str] = field(
        default_factory=list
    )

    allow_ads: bool = True

    max_combination: int | None = None


# ==========================================
# 3. 추천 엔진 출력 데이터
# ==========================================

@dataclass(frozen=True)
class RecommendationEngineResult:
    """최종 추천 결과 및 분석 정보."""

    budget: int
    percentile: float
    threshold: float

    total_content_count: int
    analyzed_content_count: int
    relevant_content_count: int

    recommendations: RecommendationResult

    recommended_contents: tuple[
        RecommendedContent, ...
    ] = ()

    genre_distribution: dict[str, float] = field(
        default_factory=dict
    )


# ==========================================
# 4. 통합 추천 엔진
# ==========================================

class RecommendationEngine:
    """OTT 구독 조합 추천 통합 엔진."""

    def __init__(
        self,
        content_source: ContentDataSource,
        option_source: OTTOptionDataSource,
    ):
        self.content_source = content_source
        self.option_source = option_source

    @staticmethod
    def validate_request(
        request: RecommendationRequest,
    ) -> None:
        """사용자 추천 요청 검증."""

        if not isinstance(
            request, RecommendationRequest
        ):
            raise ValueError(
                "유효하지 않은 추천 요청입니다."
            )

        keys = request.selected_content_keys

        if not isinstance(keys, list):
            raise ValueError(
                "선택 콘텐츠는 리스트여야 합니다."
            )

        if not 3 <= len(keys) <= 10:
            raise ValueError(
                "콘텐츠는 3~10개 선택해야 합니다."
            )

        for key in keys:
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or type(key[0]) is not int
                or key[0] <= 0
                or key[1] not in ("movie", "tv")
            ):
                raise ValueError(
                    f"유효하지 않은 콘텐츠 키: {key}"
                )

        if len(set(keys)) != len(keys):
            raise ValueError(
                "중복 선택된 콘텐츠가 있습니다."
            )

        if (
            type(request.budget) is not int
            or request.budget < 0
        ):
            raise ValueError(
                "예산은 0 이상의 정수여야 합니다."
            )

        genres = request.preferred_genres

        if not isinstance(genres, list):
            raise ValueError(
                "선호 장르는 리스트여야 합니다."
            )

        if len(genres) > 3:
            raise ValueError(
                "선호 장르는 최대 3개입니다."
            )

        if any(
            not isinstance(genre, str)
            or not genre.strip()
            for genre in genres
        ):
            raise ValueError(
                "유효하지 않은 선호 장르입니다."
            )

        if len(set(genres)) != len(genres):
            raise ValueError(
                "중복된 선호 장르가 있습니다."
            )

        if type(request.allow_ads) is not bool:
            raise ValueError(
                "allow_ads는 bool이어야 합니다."
            )

        max_combination = request.max_combination

        if max_combination is not None:
            if (
                type(max_combination) is not int
                or max_combination < 1
            ):
                raise ValueError(
                    "max_combination은 "
                    "1 이상의 정수 또는 None이어야 합니다."
                )

    def recommend(
        self,
        request: RecommendationRequest,
    ) -> RecommendationEngineResult:
        """사용자 취향 기반 OTT 구독 조합 추천."""

        # 1. 사용자 입력 검증
        self.validate_request(request)

        # 2. OTT 요금제 및 결합 상품 조회
        options = self.option_source.fetch_all_options()

        # 광고 조건 적용
        if not request.allow_ads:
            options = [
                option
                for option in options
                if not option.ads
            ]

        # 3. 예산 내 후보 조합 생성
        candidates = CandidateGenerator(
            options
        ).generate(
            budget=request.budget,
            max_combination=request.max_combination,
        )

        if not candidates:
            raise ValueError(
                "입력 조건을 충족하는 "
                "OTT 구독 후보가 없습니다."
            )

        # 4. 사용자 선택 콘텐츠 조회
        selected_contents, selected_embeddings = (
            self.content_source.fetch_selected_contents(
                request.selected_content_keys
            )
        )

        # 조회된 콘텐츠와 요청 키 일치 여부 검증
        requested_keys = set(
            request.selected_content_keys
        )

        returned_keys = {
            (content.tmdb_id, content.media_type)
            for content in selected_contents
        }

        if (
            returned_keys != requested_keys
            or len(selected_contents)
            != len(request.selected_content_keys)
            or set(selected_embeddings)
            != requested_keys
        ):
            raise ValueError(
                "요청 콘텐츠와 조회 결과가 일치하지 않습니다."
            )

        # 5. 사용자 취향 벡터 생성
        user_input = UserPreferenceInput(
            selected_contents=selected_contents,
            preferred_genres=request.preferred_genres,
        )

        user_vector = build_user_preference_vector(
            user_input,
            selected_embeddings,
        )

        # 6. 전체 콘텐츠 및 임베딩 조회
        all_contents = (
            self.content_source.fetch_content_embeddings()
        )

        total_content_count = len(all_contents)

        # 7. 사용자가 선택한 콘텐츠 제외
        analysis_contents = [
            content
            for content in all_contents
            if (
                content["tmdb_id"],
                content["media_type"],
            ) not in requested_keys
        ]

        if not analysis_contents:
            raise ValueError(
                "유사도 분석 대상 콘텐츠가 없습니다."
            )

        # 8. Cosine Similarity 계산
        similarities = calculate_cosine_similarities(
            user_vector,
            [
                content["embedding"]
                for content in analysis_contents
            ],
        )

        # 9. P90 + Threshold Excess 적용
        threshold, scored_contents = (
            build_scored_contents(
                analysis_contents,
                similarities,
            )
        )

        # 10. 후보별 Weighted Preference Coverage
        evaluated_candidates = evaluate_candidates(
            candidates=candidates,
            contents=scored_contents,
            threshold=0.0,
        )

        # 11. 최종 추천 및 대안 추천
        recommendations = recommend_alternatives(
            evaluated_candidates
        )

        if recommendations is None:
            raise ValueError(
                "최종 추천 결과를 생성할 수 없습니다."
            )

        # 12. 최종 결과 반환
        return RecommendationEngineResult(
            budget=request.budget,
            percentile=DEFAULT_PERCENTILE,
            threshold=threshold,
            total_content_count=total_content_count,
            analyzed_content_count=len(
                analysis_contents
            ),
            relevant_content_count=len(
                scored_contents
            ),
            recommendations=recommendations,

            recommended_contents=(
                build_recommended_contents(
                    analysis_contents,
                    similarities,
                    scored_contents,
                )
            ),

            genre_distribution=(
                build_genre_distribution(
                    user_input
                )
            ),
        )
