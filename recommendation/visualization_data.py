
from dataclasses import dataclass

from recommendation.user_preference import (
    UserPreferenceInput,
    build_preference_profile,
)


@dataclass(frozen=True)
class RecommendedContent:
    """사용자 취향 기반 추천 콘텐츠."""

    tmdb_id: int
    media_type: str
    title: str
    genres: tuple[str, ...]
    providers: tuple[str, ...]
    similarity: float
    preference_score: float


# ==========================================
# 1. 추천 콘텐츠 데이터 생성
# ==========================================

def build_recommended_contents(
    analysis_contents,
    similarities,
    scored_contents,
) -> tuple[RecommendedContent, ...]:

    if len(analysis_contents) != len(similarities):
        raise ValueError(
            "콘텐츠와 유사도 배열의 길이가 다릅니다."
        )

    content_lookup = {
        (
            content["tmdb_id"],
            content["media_type"],
        ): (content, float(similarity))

        for content, similarity in zip(
            analysis_contents,
            similarities,
        )
    }

    results = []

    for scored in scored_contents:

        key = (
            scored.tmdb_id,
            scored.media_type,
        )

        content, similarity = content_lookup[key]

        results.append(
            RecommendedContent(
                tmdb_id=scored.tmdb_id,
                media_type=scored.media_type,
                title=scored.title,
                genres=tuple(
                    sorted(
                        set(content.get("genres") or [])
                    )
                ),
                providers=tuple(
                    sorted(set(scored.providers))
                ),
                similarity=similarity,
                preference_score=float(
                    scored.preference_score
                ),
            )
        )

    # 유사도 내림차순 정렬
    # 동점일 경우 복합키 기준 정렬

    results.sort(
        key=lambda content: (
            -content.similarity,
            content.media_type,
            content.tmdb_id,
        )
    )

    return tuple(results)


# ==========================================
# 2. 장르 취향 분포 생성
# ==========================================

def build_genre_distribution(
    user_input: UserPreferenceInput,
) -> dict[str, float]:

    profile = build_preference_profile(
        user_input
    )

    frequencies = profile.genre_frequencies

    total = sum(frequencies.values())

    if total <= 0:
        return {}

    distribution = {
        genre: frequency / total

        for genre, frequency
        in frequencies.items()
    }

    return dict(
        sorted(
            distribution.items(),
            key=lambda item: (
                -item[1],
                item[0],
            ),
        )
    )


# ==========================================
# 3. 추천 OTT 기반 콘텐츠 필터링
# ==========================================

def filter_recommended_contents(
    contents: tuple[RecommendedContent, ...],
    providers,
    selected_provider: str | None = None,
    limit: int = 6,
) -> list[RecommendedContent]:

    if limit < 1:
        raise ValueError(
            "limit은 1 이상이어야 합니다."
        )

    available_providers = set(providers)

    if selected_provider is not None:

        if selected_provider not in available_providers:
            raise ValueError(
                "추천 조합에 포함되지 않은 OTT입니다."
            )

        available_providers = {
            selected_provider
        }

    filtered = [
        content
        for content in contents

        if available_providers.intersection(
            content.providers
        )
    ]

    return filtered[:limit]
