
from collections import Counter
from unittest.mock import patch

import recommendation.recommendation_engine as engine_module

from recommendation.recommendation_engine import (
    RecommendationEngine,
    RecommendationRequest,
)

from web.services.recommendation_service import (
    CachedContentRepository,
    CachedOTTDataFetcher,
)


TARGET = "Disney+"

PROVIDERS = [
    "Disney+",
    "Netflix",
    "TVING",
    "Watcha",
    "Wavve",
]

PROFILES = {
    "Disney_Animation": {
        "keys": [
            (1877, "tv"),
            (40075, "tv"),
            (2345, "tv"),
            (127635, "tv"),
            (1084242, "movie"),
        ],
        "genres": ["가족", "애니메이션", "모험"],
    },
    "Adult_Animation": {
        "keys": [
            (456, "tv"),
            (1434, "tv"),
            (1433, "tv"),
            (615, "tv"),
            (32726, "tv"),
        ],
        "genres": ["애니메이션", "코미디"],
    },
    "Marvel": {
        "keys": [
            (299536, "movie"),
            (299534, "movie"),
            (24428, "movie"),
            (84958, "tv"),
            (1403, "tv"),
        ],
        "genres": ["액션", "SF", "모험"],
    },
}


def diagnose(engine, name, profile, budget):

    trace = {}

    original_scoring = engine_module.build_scored_contents
    original_evaluator = engine_module.evaluate_candidates

    def capture_scoring(*args, **kwargs):

        threshold, scored = original_scoring(
            *args, **kwargs
        )

        trace["threshold"] = threshold
        trace["scored"] = scored

        return threshold, scored

    def capture_evaluation(*args, **kwargs):

        evaluated = original_evaluator(
            *args, **kwargs
        )

        trace["evaluated"] = evaluated

        return evaluated

    request = RecommendationRequest(
        selected_content_keys=profile["keys"],
        preferred_genres=profile["genres"],
        budget=budget,
        allow_ads=True,
    )

    print("\n" + "=" * 75)
    print(f"PROFILE: {name}")
    print(f"BUDGET: {budget:,} KRW")
    print("=" * 75)

    with (
        patch.object(
            engine_module,
            "build_scored_contents",
            side_effect=capture_scoring,
        ),
        patch.object(
            engine_module,
            "evaluate_candidates",
            side_effect=capture_evaluation,
        ),
    ):
        result = engine.recommend(request)

    scored = trace["scored"]
    evaluated = trace["evaluated"]

    disney_candidates = [
        candidate
        for candidate in evaluated
        if TARGET in candidate.providers
    ]

    # 1. Candidate Generation

    print("\n[1. Candidate Generation]")

    print(f"Total candidates: {len(evaluated)}")
    print(f"Disney+ candidates: {len(disney_candidates)}")

    # 2. Preference Scoring

    print("\n[2. Preference Scoring]")

    print(f"Total contents: {result.total_content_count:,}")
    print(f"Analyzed contents: {result.analyzed_content_count:,}")
    print(f"P90 threshold: {trace['threshold']:.6f}")
    print(f"Relevant contents: {len(scored):,}")

    provider_counts = Counter()
    provider_weights = Counter()

    total_weight = sum(
        content.preference_score
        for content in scored
    )

    for content in scored:

        for provider in set(content.providers):

            provider_counts[provider] += 1

            provider_weights[provider] += (
                content.preference_score
            )

    print("\n[3. Provider Coverage]")

    for provider in PROVIDERS:

        weight = provider_weights[provider]

        coverage = (
            weight / total_weight
            if total_weight > 0
            else 0
        )

        print(
            f"{provider:10s} | "
            f"Contents={provider_counts[provider]:5,d} | "
            f"Weight={weight:9.4f} | "
            f"Coverage={coverage:7.2%}"
        )

    # 실제 임베딩 데이터의 플랫폼명 확인

    print("\n[4. Provider Name Mapping]")

    print(
        "Observed providers:",
        sorted(provider_counts.keys()),
    )

    # 5. 전체 후보 비교

    print("\n[5. Evaluated Candidates]")

    ranked = sorted(
        evaluated,
        key=lambda candidate: (
            -candidate.preference_coverage,
            candidate.total_price,
        ),
    )

    for candidate in ranked[:15]:

        print(
            f"{', '.join(sorted(candidate.providers)):35s} | "
            f"{candidate.total_price:6,d} KRW | "
            f"Coverage={candidate.preference_coverage:7.2%}"
        )

    # 6. Disney+ 후보 상세 분석

    print("\n[6. Disney+ Candidates]")

    for candidate in disney_candidates:

        print(
            f"{', '.join(sorted(candidate.providers)):35s} | "
            f"{candidate.total_price:6,d} KRW | "
            f"Coverage={candidate.preference_coverage:7.2%}"
        )

        # 비용과 커버리지 기준의 지배 관계 확인

        dominators = [
            other
            for other in evaluated
            if (
                other.total_price <= candidate.total_price
                and other.preference_coverage
                >= candidate.preference_coverage
                and (
                    other.total_price < candidate.total_price
                    or other.preference_coverage
                    > candidate.preference_coverage
                )
            )
        ]

        if dominators:

            best = min(
                dominators,
                key=lambda other: (
                    other.total_price,
                    -other.preference_coverage,
                ),
            )

            print(
                "  Dominated by: "
                f"{', '.join(sorted(best.providers))} | "
                f"{best.total_price:,} KRW | "
                f"{best.preference_coverage:.2%}"
            )

        else:

            print("  Non-dominated (price/coverage)")

    # 7. 실제 추천 엔진의 최종 출력

    print("\n[7. Final Recommendations]")

    print(result.recommendations)

    print("\n[Diagnosis Summary]")

    if not disney_candidates:

        print("Disney+ candidate generation: FAIL")

    elif provider_counts[TARGET] == 0:

        print("Disney+ relevant contents: ZERO")

    elif provider_weights[TARGET] == 0:

        print("Disney+ preference weight: ZERO")

    else:

        print("Disney+ candidate generation: PASS")
        print("Disney+ preference scoring: PASS")
        print("Check coverage and optimization results.")


def main():

    timings = {}

    engine = RecommendationEngine(
        content_source=CachedContentRepository(
            timings=timings,
        ),
        option_source=CachedOTTDataFetcher(
            timings=timings,
        ),
    )

    for name, profile in PROFILES.items():

        diagnose(
            engine,
            name,
            profile,
            budget=7000,
        )


if __name__ == "__main__":
    main()
