
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from recommendation.content_similarity import (
    calculate_cosine_similarities,
)

from recommendation.user_preference import (
    UserPreferenceInput,
    build_user_preference_vector,
)

from recommendation.content_repository import (
    ContentRepository,
)


ROOT_DIR = Path(__file__).resolve().parents[1]

BACKUP_DIR = (
    ROOT_DIR / "backups" / "20261127_213200"
)

SF_SELECTED_KEYS = [
    (11, "movie"),
    (62, "movie"),
    (74, "movie"),
    (95, "movie"),
    (348, "movie"),
]


def load_local_contents():

    metadata = pq.read_table(
        BACKUP_DIR / "content_analysis.parquet",
        columns=[
            "tmdb_id",
            "media_type",
            "title",
            "genres",
            "providers",
        ],
    ).to_pylist()

    embeddings = pq.read_table(
        BACKUP_DIR / "content_embeddings.parquet",
        columns=[
            "tmdb_id",
            "media_type",
            "embedding",
        ],
    ).to_pylist()

    embedding_map = {
        (row["tmdb_id"], row["media_type"]):
        row["embedding"]
        for row in embeddings
    }

    assert len(embedding_map) == 33859
    assert len(metadata) == 33859

    contents = []

    for row in metadata:

        key = (
            row["tmdb_id"],
            row["media_type"],
        )

        if key not in embedding_map:
            raise ValueError(f"임베딩 누락: {key}")

        contents.append({
            **row,
            "embedding": embedding_map[key],
        })

    return contents


def print_statistics(scores):

    print("\n===== Similarity Statistics =====")

    print(f"분석 대상: {len(scores):,}개")
    print(f"평균: {np.mean(scores):.6f}")
    print(f"표준편차: {np.std(scores):.6f}")
    print(f"최솟값: {np.min(scores):.6f}")
    print(f"최댓값: {np.max(scores):.6f}")

    for percentile in [
        1, 5, 10, 25, 50, 75, 80, 90, 95, 99
    ]:
        value = np.percentile(
            scores,
            percentile,
        )

        print(f"P{percentile}: {value:.6f}")


def print_ranked_contents(contents, scores):

    ranked_indices = np.argsort(scores)

    print("\n===== TOP 20 =====")

    for rank, index in enumerate(
        ranked_indices[::-1][:20],
        start=1,
    ):
        content = contents[index]

        print(
            f"{rank:2d}. "
            f"{content['title']} | "
            f"{scores[index]:.6f} | "
            f"{content['genres']}"
        )

    print("\n===== BOTTOM 20 =====")

    for rank, index in enumerate(
        ranked_indices[:20],
        start=1,
    ):
        content = contents[index]

        print(
            f"{rank:2d}. "
            f"{content['title']} | "
            f"{scores[index]:.6f} | "
            f"{content['genres']}"
        )


def print_threshold_comparison(contents, scores):

    sf_mask = np.array([
        "SF" in (content["genres"] or [])
        for content in contents
    ])

    baseline_sf_ratio = np.mean(sf_mask)

    print("\n===== 전체 SF 콘텐츠 비율 =====")
    print(f"SF 비율: {baseline_sf_ratio:.2%}")

    def evaluate_threshold(label, threshold):

        mask = scores >= threshold
        count = np.count_nonzero(mask)

        sf_ratio = (
            np.mean(sf_mask[mask])
            if count > 0
            else 0.0
        )

        lift = (
            sf_ratio / baseline_sf_ratio
            if baseline_sf_ratio > 0
            else 0.0
        )

        print(
            f"{label:12s} | "
            f"기준={threshold:.6f} | "
            f"선별={count:6,}개 | "
            f"비율={count / len(scores):6.2%} | "
            f"SF={sf_ratio:6.2%} | "
            f"Lift={lift:.3f}"
        )

    print("\n===== Fixed Threshold =====")

    for threshold in [
        0.75, 0.78, 0.80, 0.82,
        0.84, 0.85, 0.86, 0.88, 0.90,
    ]:
        evaluate_threshold(
            f"Fixed {threshold:.2f}",
            threshold,
        )

    print("\n===== Percentile Threshold =====")

    for percentile in [50, 75, 80, 90, 95, 99]:

        threshold = np.percentile(
            scores,
            percentile,
        )

        evaluate_threshold(
            f"P{percentile}",
            threshold,
        )

    print("\n===== Min-Max Normalization =====")

    min_score = np.min(scores)
    max_score = np.max(scores)

    if max_score == min_score:
        print("모든 유사도가 동일하여 정규화 불가")
        return

    normalized = (
        (scores - min_score)
        / (max_score - min_score)
    )

    print(f"정규화 최솟값: {normalized.min():.6f}")
    print(f"정규화 최댓값: {normalized.max():.6f}")
    print(f"정규화 평균: {normalized.mean():.6f}")

    for threshold in [0.3, 0.5, 0.6, 0.7, 0.8]:

        original_threshold = (
            min_score
            + threshold * (max_score - min_score)
        )

        evaluate_threshold(
            f"MinMax {threshold:.1f}",
            original_threshold,
        )


def main():

    print("===== 전체 콘텐츠 로딩 =====")

    contents = load_local_contents()

    print(f"전체 콘텐츠: {len(contents):,}개")

    # 기존 Repository 인터페이스 재사용
    repository = ContentRepository()

    selected_contents, selected_embeddings = (
        repository.fetch_selected_contents(
            SF_SELECTED_KEYS
        )
    )

    print("\n===== 사용자 선택 콘텐츠 =====")

    for content in selected_contents:
        print(content.title)

    user_input = UserPreferenceInput(
        selected_contents=selected_contents,
    )

    user_vector = build_user_preference_vector(
        user_input,
        selected_embeddings,
    )

    print(f"\n사용자 벡터 차원: {len(user_vector)}")

    print(
        f"L2 Norm: "
        f"{np.linalg.norm(user_vector):.6f}"
    )

    # 이미 선택한 콘텐츠는 분석 대상에서 제외
    selected_keys = set(SF_SELECTED_KEYS)

    analysis_contents = [
        content
        for content in contents
        if (
            content["tmdb_id"],
            content["media_type"],
        ) not in selected_keys
    ]

    print(
        f"유사도 분석 대상: "
        f"{len(analysis_contents):,}개"
    )

    scores = calculate_cosine_similarities(
        user_vector,
        [
            content["embedding"]
            for content in analysis_contents
        ],
    )

    assert len(scores) == 33854
    assert np.all(np.isfinite(scores))
    assert np.all(scores >= -1.0)
    assert np.all(scores <= 1.0)

    print_statistics(scores)

    print_ranked_contents(
        analysis_contents,
        scores,
    )

    print_threshold_comparison(
        analysis_contents,
        scores,
    )

    print("\n전체 콘텐츠 유사도 분석 완료")


if __name__ == "__main__":
    main()
