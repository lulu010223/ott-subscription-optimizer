
import numpy as np

from experiments.analyze_recommendation_sensitivity import (
    PROFILES,
    BUDGET,
    load_content_data,
    load_ott_options,
    calculate_profile_similarities,
    build_scored_contents as experimental_scoring,
)

from recommendation.preference_scoring import (
    build_scored_contents as production_scoring,
)

from recommendation.candidate_generator import (
    CandidateGenerator,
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


def assert_close(a, b):
    np.testing.assert_allclose(
        a,
        b,
        rtol=1e-10,
        atol=1e-12,
    )


def validate_profile(
    profile_name,
    profile_ids,
    metadata_map,
    embedding_map,
    candidates,
):
    print(f"\n===== {profile_name} =====")

    # 1. 동일한 유사도 데이터 생성
    contents, scores = calculate_profile_similarities(
        profile_ids,
        metadata_map,
        embedding_map,
    )

    assert len(contents) == 33854

    # 2. 기존 실험용 코드
    old_threshold, old_contents = experimental_scoring(
        contents,
        scores,
        percentile=90,
        method="threshold_excess",
    )

    # 3. 신규 정식 모듈
    new_threshold, new_contents = production_scoring(
        contents,
        scores,
    )

    # 4. Threshold 일치 검증
    assert_close(old_threshold, new_threshold)

    print(
        f"Threshold: {new_threshold:.6f} | PASS"
    )

    # 5. 선별 콘텐츠 일치 검증
    assert len(old_contents) == len(new_contents)
    assert len(new_contents) == 3386

    old_keys = [
        (c.tmdb_id, c.media_type)
        for c in old_contents
    ]

    new_keys = [
        (c.tmdb_id, c.media_type)
        for c in new_contents
    ]

    assert old_keys == new_keys

    print(
        f"선별 콘텐츠: {len(new_contents):,}개 | PASS"
    )

    # 6. 콘텐츠별 가중치 일치 검증
    old_weights = np.array([
        c.preference_score
        for c in old_contents
    ])

    new_weights = np.array([
        c.preference_score
        for c in new_contents
    ])

    assert_close(old_weights, new_weights)

    max_difference = np.max(
        np.abs(old_weights - new_weights)
    )

    print(
        f"가중치 최대 오차: "
        f"{max_difference:.12f} | PASS"
    )

    # 7. 전체 OTT 후보 Coverage 비교
    old_evaluated = evaluate_candidates(
        candidates=candidates,
        contents=old_contents,
        threshold=0.0,
    )

    new_evaluated = evaluate_candidates(
        candidates=candidates,
        contents=new_contents,
        threshold=0.0,
    )

    assert len(old_evaluated) == len(new_evaluated)
    assert len(new_evaluated) == 233

    for old, new in zip(
        old_evaluated,
        new_evaluated,
    ):
        assert old.candidate == new.candidate

        assert_close(
            old.preference_coverage,
            new.preference_coverage,
        )

    print(
        f"OTT 후보 Coverage: "
        f"{len(new_evaluated)}개 | PASS"
    )

    # 8. Pareto Front 및 Ideal Point 비교
    old_ranked = rank_by_ideal_point(
        old_evaluated
    )

    new_ranked = rank_by_ideal_point(
        new_evaluated
    )

    assert len(old_ranked) == len(new_ranked)

    for old, new in zip(old_ranked, new_ranked):

        assert (
            old.evaluated_candidate.candidate
            == new.evaluated_candidate.candidate
        )

        assert_close(
            old.normalized_cost,
            new.normalized_cost,
        )

        assert_close(
            old.normalized_coverage,
            new.normalized_coverage,
        )

        assert_close(old.distance, new.distance)

    print(
        f"Pareto 및 Ideal Point: "
        f"{len(new_ranked)}개 | PASS"
    )

    # 9. 최종 추천 및 대안 추천 비교
    old_result = recommend_alternatives(
        old_evaluated
    )

    new_result = recommend_alternatives(
        new_evaluated
    )

    assert old_result is not None
    assert new_result is not None

    for role in [
        "balanced",
        "budget_friendly",
        "coverage_maximized",
    ]:

        old = getattr(old_result, role)
        new = getattr(new_result, role)

        assert (
            old.candidate.candidate
            == new.candidate.candidate
        )

        assert old.total_price == new.total_price

        assert_close(
            old.preference_coverage,
            new.preference_coverage,
        )

        old_marginal = old.marginal_analysis
        new_marginal = new.marginal_analysis

        assert (
            old_marginal.marginal_cost
            == new_marginal.marginal_cost
        )

        assert_close(
            old_marginal.marginal_coverage,
            new_marginal.marginal_coverage,
        )

        if old_marginal.marginal_efficiency is None:
            assert (
                new_marginal.marginal_efficiency
                is None
            )
        else:
            assert_close(
                old_marginal.marginal_efficiency,
                new_marginal.marginal_efficiency,
            )

        print(
            f"{role}: "
            f"{' + '.join(sorted(new.providers))} | "
            f"{new.total_price:,}원 | "
            f"Coverage={new.preference_coverage:.2%}"
            f" | PASS"
        )

    print(f"{profile_name} 전체 검증: PASS")

    return len(new_contents), len(new_evaluated)


def main():

    print("===== 실제 데이터 일치성 검증 시작 =====")

    metadata_map, embedding_map = load_content_data()

    options = load_ott_options()

    candidates = CandidateGenerator(
        options
    ).generate(budget=BUDGET)

    total_contents = 0
    total_candidates = 0

    for profile_name, profile_ids in PROFILES.items():

        content_count, candidate_count = validate_profile(
            profile_name,
            profile_ids,
            metadata_map,
            embedding_map,
            candidates,
        )

        total_contents += content_count
        total_candidates += candidate_count

    print("\n===== 최종 검증 결과 =====")

    print(f"사용자 프로필: {len(PROFILES)}개")
    print(f"선별 콘텐츠 비교: {total_contents:,}건")
    print(f"OTT 후보 비교: {total_candidates:,}건")
    print(f"최종 추천 비교: {len(PROFILES) * 3}건")

    print("\n모든 실제 데이터 일치성 검증 완료")


if __name__ == "__main__":
    main()
