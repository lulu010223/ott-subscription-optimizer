
import numpy as np

from recommendation.preference_coverage import ScoredContent


DEFAULT_PERCENTILE = 90.0


def validate_similarities(
    similarities: list[float] | np.ndarray,
) -> np.ndarray:
    """Cosine Similarity 배열의 유효성 검증."""

    scores = np.asarray(
        similarities,
        dtype=np.float64,
    )

    if scores.ndim != 1 or scores.size == 0:
        raise ValueError("유사도 배열은 비어 있지 않은 1차원 배열이어야 합니다.")

    if not np.all(np.isfinite(scores)):
        raise ValueError("유효하지 않은 유사도 값입니다.")

    if np.any(scores < -1.0) or np.any(scores > 1.0):
        raise ValueError("유사도는 -1~1 사이여야 합니다.")

    return scores


def calculate_percentile_threshold(
    similarities: list[float] | np.ndarray,
    percentile: float = DEFAULT_PERCENTILE,
) -> float:
    """사용자별 유사도 분포를 기반으로 동적 임계값 계산."""

    scores = validate_similarities(similarities)

    if not np.isfinite(percentile) or not 0 <= percentile < 100:
        raise ValueError("percentile은 0 이상 100 미만이어야 합니다.")

    return float(
        np.percentile(scores, percentile)
    )


def select_relevant_content_indices(
    similarities: list[float] | np.ndarray,
    threshold: float,
) -> np.ndarray:
    """동적 임계값 이상의 콘텐츠 인덱스 반환."""

    scores = validate_similarities(similarities)

    if not np.isfinite(threshold) or not -1 <= threshold <= 1:
        raise ValueError("유효하지 않은 임계값입니다.")

    return np.flatnonzero(scores >= threshold)


def calculate_threshold_excess_weights(
    similarities: list[float] | np.ndarray,
    threshold: float,
) -> np.ndarray:
    """선별된 콘텐츠의 Threshold Excess 가중치 계산."""

    scores = validate_similarities(similarities)

    if not np.isfinite(threshold) or not -1 <= threshold <= 1:
        raise ValueError("유효하지 않은 임계값입니다.")

    if np.any(scores < threshold):
        raise ValueError("임계값 미만의 콘텐츠가 포함되어 있습니다.")

    max_score = float(scores.max())
    score_range = max_score - threshold

    # 모든 점수가 임계값과 동일한 경우
    if score_range == 0:
        weights = np.ones_like(scores)

    else:
        weights = (
            (scores - threshold) / score_range
        )

    # 가중치 유효성 검증
    if not np.all(np.isfinite(weights)):
        raise ValueError("유효하지 않은 가중치입니다.")

    if np.any(weights < 0) or np.any(weights > 1):
        raise ValueError("가중치는 0~1 사이여야 합니다.")

    if weights.sum() <= 0:
        raise ValueError("가중치 합계는 0보다 커야 합니다.")

    return weights



def build_scored_contents(
    contents: list[dict],
    similarities: list[float] | np.ndarray,
    percentile: float = DEFAULT_PERCENTILE,
) -> tuple[float, list[ScoredContent]]:
    """동적 Threshold 기반 콘텐츠 선별 및 가중치 산정."""

    scores = validate_similarities(similarities)

    if len(contents) != len(scores):
        raise ValueError(
            "콘텐츠와 유사도 배열의 길이가 다릅니다."
        )

    # 콘텐츠 복합키 중복 검증
    seen = set()

    for content in contents:
        key = (
            content["tmdb_id"],
            content["media_type"],
        )

        if key in seen:
            raise ValueError(f"중복 콘텐츠: {key}")

        seen.add(key)

    # 1. 사용자별 동적 Threshold 계산
    threshold = calculate_percentile_threshold(
        scores,
        percentile,
    )

    # 2. 취향 관련 콘텐츠 선별
    indices = select_relevant_content_indices(
        scores,
        threshold,
    )

    selected_scores = scores[indices]

    # 3. Threshold Excess 가중치 계산
    weights = calculate_threshold_excess_weights(
        selected_scores,
        threshold,
    )

    # 4. ScoredContent 객체 생성
    scored_contents = []

    for index, weight in zip(indices, weights):

        content = contents[index]

        scored_contents.append(
            ScoredContent(
                tmdb_id=content["tmdb_id"],
                media_type=content["media_type"],
                title=content["title"],
                providers=content["providers"] or [],
                preference_score=float(weight),
            )
        )

    return threshold, scored_contents
