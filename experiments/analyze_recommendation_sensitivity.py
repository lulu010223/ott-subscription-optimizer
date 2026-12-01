import csv
import time

from recommendation.preference_coverage import (
    calculate_weighted_preference_coverage,
)

from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from recommendation.candidate_generator import (
    Plan,
    IncludedPlan,
    CandidateGenerator,
)

from recommendation.user_preference import (
    SelectedContent,
    UserPreferenceInput,
    build_user_preference_vector,
)

from recommendation.content_similarity import (
    calculate_cosine_similarities,
)

from recommendation.preference_coverage import (
    ScoredContent,
)

from recommendation.candidate_evaluator import (
    evaluate_candidates,
)

from recommendation.ideal_point_optimizer import (
    rank_by_ideal_point,
)

from recommendation.alternative_recommender import (
    recommend_alternatives,
)


ROOT_DIR = Path(__file__).resolve().parents[1]

BACKUP_DIR = (
    ROOT_DIR / "backups" / "20261127_213200"
)

RESULT_DIR = ROOT_DIR / "experiments" / "results"

BUDGET = 30000

EXPECTED_CONTENT_COUNT = 33859
EXPECTED_DIMENSION = 768

PERCENTILES = [90, 95, 99]

WEIGHT_METHODS = [
    "raw",
    "minmax",
    "threshold_excess",
]

PROFILES = {
    "A_SF": [11, 62, 74, 95, 348],
    "B_Romance": [11036, 122906, 313369, 76, 4348],
    "C_Horror": [554476, 91586, 493922, 444109, 549671],
    "D_Action": [245891, 954, 333545, 562, 2501],
    "E_Mixed": [496243, 244786, 27205, 354912, 120467],
}


def load_content_data():
    """로컬 콘텐츠 및 임베딩 데이터 조회."""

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
            "model_name",
            "embedding_dimension",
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

    # 행 수 및 복합키 무결성 검증
    assert (
        len(metadata)
        == len(metadata_map)
        == EXPECTED_CONTENT_COUNT
    )

    assert (
        len(embeddings)
        == len(embedding_map)
        == EXPECTED_CONTENT_COUNT
    )

    assert metadata_map.keys() == embedding_map.keys()

    # 임베딩 모델 및 차원 검증
    assert all(
        row["model_name"] == "gemini-embedding-001"
        and row["embedding_dimension"] == EXPECTED_DIMENSION
        and len(row["embedding"]) == EXPECTED_DIMENSION
        for row in embeddings
    )

    return metadata_map, embedding_map


def load_ott_options():
    """로컬 Parquet 기반 개별 및 결합 상품 조회."""

    plan_rows = pq.read_table(
        BACKUP_DIR / "ott_plans.parquet"
    ).to_pylist()

    bundle_rows = pq.read_table(
        BACKUP_DIR / "bundle_catalog.parquet"
    ).to_pylist()

    options = []

    for row in plan_rows:

        options.append(
            Plan(
                provider=row["provider"],
                plan_name=row["plan_name"],
                price=row["monthly_price"],
                ads=row["ads"],
                simultaneous_streams=row[
                    "simultaneous_streams"
                ],
                max_quality=row["max_quality"],
            )
        )

    for row in bundle_rows:

        included_plans = tuple(
            IncludedPlan(
                provider=plan["provider"],
                plan_name=plan["plan_name"],
            )
            for plan in row["included_plans"]
        )

        options.append(
            Plan(
                provider="BUNDLE",
                plan_name=row["bundle_name"],
                price=row["monthly_price"],
                ads=row["ads"],
                is_bundle=True,
                bundle_id=row["bundle_id"],
                included_plans=included_plans,
            )
        )

    assert len(plan_rows) == 15
    assert len(bundle_rows) == 7
    assert len(options) == 22

    return options


def build_profile_data(
    profile_ids,
    metadata_map,
    embedding_map,
):
    """사용자 취향 벡터 생성 및 선택 콘텐츠 분리."""

    selected_keys = [
        (tmdb_id, "movie")
        for tmdb_id in profile_ids
    ]

    selected_contents = []
    selected_embeddings = {}

    for key in selected_keys:

        row = metadata_map[key]

        selected_contents.append(
            SelectedContent(
                tmdb_id=row["tmdb_id"],
                media_type=row["media_type"],
                title=row["title"],
                genres=row["genres"] or [],
                keywords=row["keywords"] or [],
            )
        )

        selected_embeddings[key] = embedding_map[key]

    user_input = UserPreferenceInput(
        selected_contents=selected_contents,
    )

    user_vector = build_user_preference_vector(
        user_input,
        selected_embeddings,
    )

    assert len(user_vector) == EXPECTED_DIMENSION

    assert np.isclose(
        np.linalg.norm(user_vector),
        1.0,
    )

    return (
        user_vector,
        selected_contents,
        set(selected_keys),
    )


def calculate_profile_similarities(
    profile_ids,
    metadata_map,
    embedding_map,
):
    """사용자별 전체 콘텐츠 유사도 계산."""

    user_vector, selected, selected_keys = (
        build_profile_data(
            profile_ids,
            metadata_map,
            embedding_map,
        )
    )

    analysis_keys = [
        key for key in metadata_map
        if key not in selected_keys
    ]

    contents = [
        metadata_map[key]
        for key in analysis_keys
    ]

    scores = calculate_cosine_similarities(
        user_vector,
        [
            embedding_map[key]
            for key in analysis_keys
        ],
    )

    assert len(contents) == len(scores)
    assert len(scores) == 33854
    assert np.all(np.isfinite(scores))
    assert np.all(scores >= -1.0)
    assert np.all(scores <= 1.0)

    return contents, scores


def transform_preference_scores(
    scores,
    percentile,
    method,
):
    """원본 유사도 기반 콘텐츠 선별 및 가중치 변환."""

    scores = np.asarray(
        scores,
        dtype=np.float64,
    )

    if (
        scores.ndim != 1
        or len(scores) == 0
        or not np.all(np.isfinite(scores))
        or np.any(scores < -1.0)
        or np.any(scores > 1.0)
    ):
        raise ValueError("유효하지 않은 유사도 배열")

    if not 0 <= percentile < 100:
        raise ValueError("유효하지 않은 백분위수")

    if method not in WEIGHT_METHODS:
        raise ValueError(
            f"지원하지 않는 가중치 방식: {method}"
        )

    # 1. 원본 유사도 기반 Threshold 계산
    threshold = float(
        np.percentile(scores, percentile)
    )

    # 2. 평가 대상 콘텐츠 선별
    selected_indices = np.flatnonzero(
        scores >= threshold
    )

    selected_scores = scores[selected_indices]

    min_score = float(scores.min())
    max_score = float(scores.max())

    # 3. Preference Score 변환
    if method == "raw":

        weights = selected_scores.copy()

    elif method == "minmax":

        score_range = max_score - min_score

        if score_range == 0:
            weights = np.ones_like(selected_scores)
        else:
            weights = (
                selected_scores - min_score
            ) / score_range

    elif method == "threshold_excess":

        score_range = max_score - threshold

        if score_range == 0:
            weights = np.ones_like(selected_scores)
        else:
            weights = (
                selected_scores - threshold
            ) / score_range

    # 4. 변환 결과 검증
    if not np.all(np.isfinite(weights)):
        raise ValueError("비정상적인 Preference Score")

    if np.any(weights < 0) or np.any(weights > 1):
        raise ValueError("Preference Score 범위 오류")

    if weights.sum() <= 0:
        raise ValueError("가중치 합계가 0 이하입니다.")

    assert len(selected_indices) == len(weights)

    return threshold, selected_indices, weights


def build_scored_contents(
    contents,
    scores,
    percentile,
    method,
):
    """Coverage 계산용 ScoredContent 객체 생성."""

    if len(contents) != len(scores):
        raise ValueError(
            "콘텐츠와 유사도 배열의 길이가 다릅니다."
        )

    threshold, indices, weights = (
        transform_preference_scores(
            scores,
            percentile,
            method,
        )
    )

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


def format_candidate_items(candidate):
    """제공사와 요금제를 함께 표시."""

    return " + ".join(
        plan.plan_name
        if plan.is_bundle
        else f"{plan.provider} {plan.plan_name}"
        for plan in candidate.details
    )


def build_candidate_row(
    evaluated,
    experiment_info,
):
    """후보 평가 결과를 CSV 행으로 변환."""

    candidate = evaluated.candidate

    return {
        **experiment_info,
        "items": format_candidate_items(candidate),
        "providers": " | ".join(
            sorted(candidate.providers)
        ),
        "provider_count": len(candidate.providers),
        "total_price": candidate.total_price,
        "has_ads": candidate.has_ads,
        "preference_coverage":
            evaluated.preference_coverage,
        "coverage_percent":
            evaluated.preference_coverage * 100,
    }


def run_sensitivity_analysis(
    metadata_map,
    embedding_map,
    candidates,
    options,
):
    """45개 실험 조건의 OTT 추천 결과 분석."""

    summary_rows = []
    provider_rows = []
    candidate_rows = []
    pareto_rows = []

    providers = sorted({
        provider
        for option in options
        for provider in option.included_providers
    })

    total_experiments = (
        len(PROFILES)
        * len(PERCENTILES)
        * len(WEIGHT_METHODS)
    )

    experiment_count = 0

    total_start = time.perf_counter()

    for profile_name, profile_ids in PROFILES.items():

        print("\n" + "=" * 75)
        print(f"PROFILE: {profile_name}")
        print("=" * 75)

        similarity_start = time.perf_counter()

        # 사용자별 유사도는 한 번만 계산
        contents, scores = (
            calculate_profile_similarities(
                profile_ids,
                metadata_map,
                embedding_map,
            )
        )

        similarity_seconds = (
            time.perf_counter() - similarity_start
        )

        print(
            f"Cosine Similarity 계산: "
            f"{similarity_seconds:.3f}초"
        )

        print(
            f"Mean={scores.mean():.6f} | "
            f"Std={scores.std():.6f}"
        )

        for percentile in PERCENTILES:

            for method in WEIGHT_METHODS:

                experiment_count += 1

                experiment_start = time.perf_counter()

                threshold, scored_contents = (
                    build_scored_contents(
                        contents,
                        scores,
                        percentile,
                        method,
                    )
                )

                weights = np.array([
                    content.preference_score
                    for content in scored_contents
                ])

                experiment_info = {
                    "experiment_id": experiment_count,
                    "profile": profile_name,
                    "percentile": percentile,
                    "weight_method": method,
                    "threshold": threshold,
                    "selected_count": len(scored_contents),
                    "selected_ratio":
                        len(scored_contents) / len(contents),
                    "budget": BUDGET,
                }

                print(
                    f"\n[{experiment_count}/{total_experiments}] "
                    f"P{percentile} | {method}"
                )

                print(
                    f"Threshold={threshold:.6f} | "
                    f"선별={len(scored_contents):,}개"
                )

                # 1. 전체 후보 평가
                evaluation_start = time.perf_counter()

                evaluated = evaluate_candidates(
                    candidates=candidates,
                    contents=scored_contents,
                    threshold=0.0,
                )

                evaluation_seconds = (
                    time.perf_counter()
                    - evaluation_start
                )

                assert len(evaluated) == len(candidates)

                assert all(
                    0 <= item.preference_coverage <= 1
                    for item in evaluated
                )

                # 2. Pareto Front 및 Ideal Point
                ranked = rank_by_ideal_point(evaluated)

                assert ranked

                # 3. 세 가지 추천 유형 선정
                recommendations = recommend_alternatives(
                    evaluated
                )

                assert recommendations is not None

                assert (
                    recommendations.pareto_candidate_count
                    == len(ranked)
                )

                # 4. OTT별 Coverage 계산
                for provider in providers:

                    coverage = (
                        calculate_weighted_preference_coverage(
                            contents=scored_contents,
                            selected_providers=[provider],
                            threshold=0.0,
                        )
                    )

                    provider_rows.append({
                        **experiment_info,
                        "provider": provider,
                        "preference_coverage": coverage,
                        "coverage_percent": coverage * 100,
                    })

                # 전체 OTT 제공 콘텐츠의 최대 충족도
                all_provider_coverage = (
                    calculate_weighted_preference_coverage(
                        contents=scored_contents,
                        selected_providers=providers,
                        threshold=0.0,
                    )
                )

                # 5. 전체 후보 평가 결과 저장
                for item in evaluated:

                    candidate_rows.append(
                        build_candidate_row(
                            item,
                            experiment_info,
                        )
                    )

                # 6. Pareto Front 결과 저장
                for rank, result in enumerate(ranked, 1):

                    row = build_candidate_row(
                        result.evaluated_candidate,
                        experiment_info,
                    )

                    pareto_rows.append({
                        **row,
                        "ideal_point_rank": rank,
                        "normalized_cost":
                            result.normalized_cost,
                        "normalized_coverage":
                            result.normalized_coverage,
                        "ideal_point_distance":
                            result.distance,
                    })

                # 7. 실험 요약 결과 생성
                summary = {
                    **experiment_info,
                    "candidate_count": len(evaluated),
                    "pareto_count": len(ranked),
                    "pareto_reduction_ratio":
                        1 - len(ranked) / len(evaluated),
                    "weight_min": float(weights.min()),
                    "weight_max": float(weights.max()),
                    "weight_mean": float(weights.mean()),
                    "weight_std": float(weights.std()),
                    "weight_sum": float(weights.sum()),
                    "all_provider_coverage":
                        all_provider_coverage,
                    "evaluation_seconds":
                        evaluation_seconds,
                }

                recommendation_types = {
                    "balanced": recommendations.balanced,
                    "budget_friendly":
                        recommendations.budget_friendly,
                    "coverage_maximized":
                        recommendations.coverage_maximized,
                }

                for label, recommendation in (
                    recommendation_types.items()
                ):

                    candidate = (
                        recommendation.candidate.candidate
                    )

                    marginal = (
                        recommendation.marginal_analysis
                    )

                    items = format_candidate_items(candidate)

                    summary.update({
                        f"{label}_items": items,
                        f"{label}_providers": " | ".join(
                            sorted(recommendation.providers)
                        ),
                        f"{label}_price":
                            recommendation.total_price,
                        f"{label}_coverage":
                            recommendation.preference_coverage,
                        f"{label}_has_ads":
                            recommendation.has_ads,
                        f"{label}_distance":
                            recommendation.result.distance,
                        f"{label}_marginal_cost":
                            marginal.marginal_cost,
                        f"{label}_marginal_coverage_pp":
                            marginal.marginal_coverage_pp,
                        f"{label}_marginal_efficiency":
                            marginal.marginal_efficiency,
                    })

                    print(
                        f"  {label}: {items} | "
                        f"{recommendation.total_price:,}원 | "
                        f"{recommendation.preference_coverage:.2%}"
                    )

                experiment_seconds = (
                    time.perf_counter() - experiment_start
                )

                summary["experiment_seconds"] = (
                    experiment_seconds
                )

                summary_rows.append(summary)

                print(
                    f"  Pareto: {len(ranked)}/{len(evaluated)} | "
                    f"실험 시간: {experiment_seconds:.3f}초"
                )

    # 전체 실험 결과 검증
    assert experiment_count == total_experiments
    assert len(summary_rows) == total_experiments

    assert len(candidate_rows) == (
        total_experiments * len(candidates)
    )

    assert len(provider_rows) == (
        total_experiments * len(providers)
    )

    assert len(pareto_rows) == sum(
        row["pareto_count"]
        for row in summary_rows
    )

    total_seconds = time.perf_counter() - total_start

    print("\n" + "=" * 75)
    print("===== 전체 민감도 분석 완료 =====")
    print("=" * 75)

    print(f"전체 실험: {experiment_count}개")
    print(f"후보 평가 결과: {len(candidate_rows):,}개")
    print(f"OTT별 평가 결과: {len(provider_rows):,}개")
    print(f"Pareto 결과: {len(pareto_rows):,}개")
    print(f"전체 분석 시간: {total_seconds:.3f}초")

    return {
        "sensitivity_summary.csv": summary_rows,
        "provider_coverage.csv": provider_rows,
        "candidate_evaluations.csv": candidate_rows,
        "pareto_front.csv": pareto_rows,
    }


def save_experiment_results(results):
    """민감도 분석 결과를 CSV로 저장하고 검증."""

    RESULT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\n===== CSV 저장 및 검증 =====")

    for filename, rows in results.items():

        if not rows:
            raise ValueError(
                f"저장할 결과가 없습니다: {filename}"
            )

        path = RESULT_DIR / filename

        with path.open(
            "w",
            encoding="utf-8-sig",
            newline="",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(rows[0].keys()),
            )

            writer.writeheader()
            writer.writerows(rows)

        # 저장된 파일 다시 읽어서 행 수 검증
        with path.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:

            saved_count = sum(
                1 for _ in csv.DictReader(file)
            )

        assert saved_count == len(rows)

        size_kib = path.stat().st_size / 1024

        print(
            f"{filename} | "
            f"{saved_count:,}행 | "
            f"{size_kib:.2f} KiB | PASS"
        )

    print(f"\n저장 경로: {RESULT_DIR}")


def main():

    print("===== 콘텐츠 데이터 로딩 =====")

    metadata_map, embedding_map = load_content_data()

    print(f"콘텐츠: {len(metadata_map):,}개")
    print(f"임베딩: {len(embedding_map):,}개")
    print("콘텐츠 및 임베딩 복합키 일치: PASS")

    print("\n===== OTT 상품 로딩 =====")

    options = load_ott_options()

    standalone = [
        option for option in options
        if not option.is_bundle
    ]

    bundles = [
        option for option in options
        if option.is_bundle
    ]

    print(f"개별 상품: {len(standalone)}개")
    print(f"결합 상품: {len(bundles)}개")
    print(f"전체 상품: {len(options)}개")

    print("\n[개별 상품]")

    for plan in standalone:
        print(
            f"{plan.provider} | "
            f"{plan.plan_name} | "
            f"{plan.price:,}원 | "
            f"광고={plan.ads}"
        )

    print("\n[결합 상품]")

    for plan in bundles:
        print(
            f"{plan.plan_name} | "
            f"{plan.price:,}원 | "
            f"{sorted(plan.included_providers)}"
        )

    # 콘텐츠 제공사와 요금제 제공사 일치 여부 확인
    content_providers = {
        provider
        for row in metadata_map.values()
        for provider in row["providers"]
    }

    plan_providers = {
        provider
        for option in options
        for provider in option.included_providers
    }

    print("\n===== OTT 제공사 검증 =====")

    print("콘텐츠 제공사:", sorted(content_providers))
    print("상품 제공사:", sorted(plan_providers))

    print(
        "상품에 없는 콘텐츠 제공사:",
        sorted(content_providers - plan_providers),
    )

    print(
        "콘텐츠에 없는 상품 제공사:",
        sorted(plan_providers - content_providers),
    )

    print("\n===== OTT 후보 생성 =====")

    generator = CandidateGenerator(options)

    candidates = generator.generate(
        budget=BUDGET,
    )

    assert candidates

    assert all(
        candidate.total_price <= BUDGET
        for candidate in candidates
    )

    print(f"월 예산: {BUDGET:,}원")
    print(f"전체 후보: {len(candidates):,}개")

    unique_provider_sets = {
        candidate.providers
        for candidate in candidates
    }

    print(
        "고유 OTT 제공사 조합: "
        f"{len(unique_provider_sets)}개"
    )

    print("\n[최저 비용 후보 5개]")

    for candidate in candidates[:5]:
        print(
            f"{candidate.items} | "
            f"{candidate.total_price:,}원 | "
            f"{sorted(candidate.providers)}"
        )

    print("\n===== 사용자 프로필 검증 =====")

    for name, ids in PROFILES.items():

        vector, selected, keys = build_profile_data(
            ids,
            metadata_map,
            embedding_map,
        )

        print(f"\n[{name}]")

        for content in selected:
            print(f"  - {content.title}")

        print(f"벡터 차원: {len(vector)}")
        print(f"L2 Norm: {np.linalg.norm(vector):.6f}")
        print(f"분석 대상: {len(metadata_map) - len(keys):,}개")

    print("\n민감도 분석 데이터 준비 완료")

    results = run_sensitivity_analysis(
        metadata_map=metadata_map,
        embedding_map=embedding_map,
        candidates=candidates,
        options=options,
    )

    save_experiment_results(results)


if __name__ == "__main__":
    main()
