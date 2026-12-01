
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow.parquet as pq

from recommendation.content_similarity import (
    calculate_cosine_similarities,
)

from recommendation.user_preference import (
    UserPreferenceInput,
    build_user_preference_vector,
)


ROOT_DIR = Path(__file__).resolve().parents[1]

BACKUP_DIR = (
    ROOT_DIR / "backups" / "20261127_213200"
)


PROFILES = {
    "A_SF": {
        "ids": [11, 62, 74, 95, 348],
        "genres": {
            "SF",
            "Science Fiction",
            "Sci-Fi & Fantasy",
        },
    },
    "B_Romance": {
        "ids": [11036, 122906, 313369, 76, 4348],
        "genres": {"로맨스", "Romance"},
    },
    "C_Horror": {
        "ids": [554476, 91586, 493922, 444109, 549671],
        "genres": {"공포", "Horror"},
    },
    "D_Action": {
        "ids": [245891, 954, 333545, 562, 2501],
        "genres": {
            "액션",
            "Action",
            "Action & Adventure",
        },
    },
    "E_Mixed": {
        "ids": [496243, 244786, 27205, 354912, 120467],
        "genres": None,
    },
}


FIXED_THRESHOLDS = [
    0.80, 0.82, 0.84, 0.85, 0.86
]

PERCENTILES = [
    75, 80, 90, 95, 99
]

MINMAX_THRESHOLDS = [
    0.5, 0.6, 0.7, 0.8
]


def load_data():

    metadata = pq.read_table(
        BACKUP_DIR / "content_analysis.parquet",
        columns=[
            "tmdb_id",
            "media_type",
            "title",
            "genres",
            "keywords",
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

    metadata_map = {
        (row["tmdb_id"], row["media_type"]): row
        for row in metadata
    }

    embedding_map = {
        (row["tmdb_id"], row["media_type"]):
        row["embedding"]
        for row in embeddings
    }

    assert len(metadata) == len(metadata_map) == 33859
    assert len(embeddings) == len(embedding_map) == 33859
    assert metadata_map.keys() == embedding_map.keys()

    return metadata_map, embedding_map


def build_profile_vector(
    profile,
    metadata_map,
    embedding_map,
):

    selected_keys = [
        (tmdb_id, "movie")
        for tmdb_id in profile["ids"]
    ]

    selected_contents = []
    selected_embeddings = {}

    for key in selected_keys:

        row = metadata_map[key]

        content = SimpleNamespace(
            tmdb_id=row["tmdb_id"],
            media_type=row["media_type"],
            title=row["title"],
            genres=row["genres"] or [],
            keywords=row["keywords"] or [],
        )

        selected_contents.append(content)

        selected_embeddings[key] = embedding_map[key]

    user_input = UserPreferenceInput(
        selected_contents=selected_contents,
    )

    user_vector = build_user_preference_vector(
        user_input,
        selected_embeddings,
    )

    assert len(user_vector) == 768
    assert np.isclose(
        np.linalg.norm(user_vector), 1.0
    )

    return (
        user_vector,
        selected_contents,
        set(selected_keys),
    )


def genre_distribution(contents):

    counter = Counter()

    for content in contents:
        counter.update(set(content["genres"] or []))

    return [
        (
            genre,
            count,
            count / len(contents),
        )
        for genre, count in counter.most_common(10)
    ] if contents else []


def analyze_profile(
    name,
    profile,
    metadata_map,
    embedding_map,
):

    print("\n" + "=" * 70)
    print(f"PROFILE: {name}")
    print("=" * 70)

    user_vector, selected, selected_keys = (
        build_profile_vector(
            profile,
            metadata_map,
            embedding_map,
        )
    )

    print("\n[선택 콘텐츠]")

    for content in selected:
        print(
            f"{content.title} | "
            f"{content.genres}"
        )

    keys = [
        key for key in metadata_map
        if key not in selected_keys
    ]

    contents = [
        metadata_map[key] for key in keys
    ]

    scores = calculate_cosine_similarities(
        user_vector,
        [embedding_map[key] for key in keys],
    )

    assert len(scores) == 33854
    assert np.all(np.isfinite(scores))

    print("\n[Similarity Statistics]")

    print(f"Count: {len(scores):,}")
    print(f"Mean: {scores.mean():.6f}")
    print(f"Std: {scores.std():.6f}")
    print(f"Min: {scores.min():.6f}")
    print(f"Max: {scores.max():.6f}")

    for p in [25, 50, 75, 80, 90, 95, 99]:
        print(
            f"P{p}: "
            f"{np.percentile(scores, p):.6f}"
        )

    ranked = np.argsort(scores)[::-1]

    print("\n[TOP 10]")

    for i, index in enumerate(ranked[:10], 1):
        content = contents[index]

        print(
            f"{i:2d}. {content['title']} | "
            f"{scores[index]:.6f} | "
            f"{content['genres']}"
        )

    print("\n[BOTTOM 5]")

    for i, index in enumerate(ranked[-5:][::-1], 1):
        content = contents[index]

        print(
            f"{i:2d}. {content['title']} | "
            f"{scores[index]:.6f} | "
            f"{content['genres']}"
        )

    target_genres = profile["genres"]

    genre_mask = None
    baseline_ratio = None

    if target_genres is not None:

        genre_mask = np.array([
            bool(
                target_genres.intersection(
                    content["genres"] or []
                )
            )
            for content in contents
        ])

        baseline_ratio = genre_mask.mean()

        print(
            f"\n전체 대상 장르 비율: "
            f"{baseline_ratio:.2%}"
        )

    results = {}

    def evaluate(label, threshold):

        mask = scores >= threshold
        count = int(mask.sum())
        ratio = count / len(scores)

        result = {
            "threshold": float(threshold),
            "count": count,
            "ratio": ratio,
        }

        line = (
            f"{label:12s} | "
            f"기준={threshold:.6f} | "
            f"선별={count:6,}개 | "
            f"비율={ratio:6.2%}"
        )

        if genre_mask is not None:

            genre_ratio = (
                float(genre_mask[mask].mean())
                if count else None
            )

            lift = (
                genre_ratio / baseline_ratio
                if genre_ratio is not None
                and baseline_ratio > 0
                else None
            )

            recall = (
                float((genre_mask & mask).sum())
                / genre_mask.sum()
                if genre_mask.sum() > 0
                else None
            )

            result.update({
                "genre_ratio": genre_ratio,
                "lift": lift,
                "genre_recall": recall,
            })

            if lift is not None:
                line += (
                    f" | 장르={genre_ratio:6.2%}"
                    f" | Lift={lift:.3f}"
                    f" | Recall={recall:.2%}"
                )

        results[label] = result

        print(line)

    print("\n[Fixed Threshold]")

    for threshold in FIXED_THRESHOLDS:
        evaluate(
            f"Fixed {threshold:.2f}",
            threshold,
        )

    print("\n[Percentile Threshold]")

    for p in PERCENTILES:
        evaluate(
            f"P{p}",
            np.percentile(scores, p),
        )

    print("\n[Min-Max Threshold]")

    score_range = scores.max() - scores.min()

    if score_range > 0:

        for threshold in MINMAX_THRESHOLDS:

            original_threshold = (
                scores.min()
                + threshold * score_range
            )

            evaluate(
                f"MinMax {threshold:.1f}",
                original_threshold,
            )

    if target_genres is None:

        print("\n[복합 장르 분포]")

        for p in [90, 95, 99]:

            threshold = np.percentile(scores, p)

            filtered = [
                contents[i]
                for i in np.flatnonzero(
                    scores >= threshold
                )
            ]

            print(f"\nP{p} 장르 구성")

            for genre, count, ratio in (
                genre_distribution(filtered)
            ):
                print(
                    f"{genre}: "
                    f"{count:,}개 ({ratio:.2%})"
                )

    return {
        "mean": float(scores.mean()),
        "std": float(scores.std()),
        "results": results,
    }


def main():

    print("===== 로컬 데이터 로딩 =====")

    metadata_map, embedding_map = load_data()

    print(f"콘텐츠: {len(metadata_map):,}개")
    print(f"임베딩: {len(embedding_map):,}개")

    all_results = {}

    for name, profile in PROFILES.items():

        all_results[name] = analyze_profile(
            name,
            profile,
            metadata_map,
            embedding_map,
        )

    print("\n" + "=" * 70)
    print("===== 사용자 유형별 최종 비교 =====")
    print("=" * 70)

    print("\n[유사도 분포 비교]")

    for name, data in all_results.items():

        print(
            f"{name:12s} | "
            f"Mean={data['mean']:.6f} | "
            f"Std={data['std']:.6f}"
        )

    print("\n[Threshold별 선별 비율 비교]")

    labels = [
        "Fixed 0.80",
        "Fixed 0.82",
        "Fixed 0.84",
        "Fixed 0.85",
        "Fixed 0.86",
        "P90",
        "P95",
        "P99",
        "MinMax 0.6",
        "MinMax 0.7",
    ]

    for label in labels:

        print(f"\n{label}")

        ratios = []

        for name, data in all_results.items():

            result = data["results"].get(label)

            if result is None:
                continue

            ratios.append(result["ratio"])

            print(
                f"  {name:12s} | "
                f"기준={result['threshold']:.6f} | "
                f"{result['count']:6,}개 | "
                f"{result['ratio']:6.2%}"
            )

        if ratios:
            print(
                f"  선별 비율 표준편차: "
                f"{np.std(ratios) * 100:.4f}%p"
            )

    print("\n[장르 집중도 및 Recall 비교]")

    for label in [
        "Fixed 0.80",
        "Fixed 0.84",
        "P90",
        "P95",
        "P99",
    ]:

        print(f"\n{label}")

        for name, data in all_results.items():

            result = data["results"][label]

            if result.get("lift") is None:
                continue

            print(
                f"  {name:12s} | "
                f"장르={result['genre_ratio']:.2%} | "
                f"Lift={result['lift']:.3f} | "
                f"Recall={result['genre_recall']:.2%}"
            )

    print("\n전체 사용자 프로필 분석 완료")


if __name__ == "__main__":
    main()
