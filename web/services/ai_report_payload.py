
from recommendation.visualization_data import (
    filter_recommended_contents,
)

from web.data_cache import (
    load_content_catalog,
)


# ==========================================
# 1. 선택 콘텐츠 정보 추출
# ==========================================

def build_selected_content_data(
    request,
    catalog_lookup,
):

    selected_contents = []

    for tmdb_id, media_type in (
        request.selected_content_keys
    ):

        metadata = catalog_lookup.get(
            (tmdb_id, media_type),
            {},
        )

        selected_contents.append(
            {
                "tmdb_id": int(tmdb_id),
                "media_type": media_type,
                "title": metadata.get(
                    "title"
                ),
                "genres": list(
                    metadata.get("genres") or []
                ),
            }
        )

    return selected_contents


# ==========================================
# 2. 구독 상품 정보 추출
# ==========================================

def build_plan_data(rec):

    plans = []

    for plan in rec.candidate.candidate.details:

        plans.append(
            {
                "provider": plan.provider,
                "plan_name": plan.plan_name,
                "monthly_price": int(
                    plan.price
                ),
                "has_ads": bool(plan.ads),
                "is_bundle": bool(
                    plan.is_bundle
                ),
                "included_providers": sorted(
                    plan.included_providers
                ),
            }
        )

    return plans


# ==========================================
# 3. 추천 조합 데이터 추출
# ==========================================

def build_recommendation_data(
    rec,
    budget,
):

    marginal = rec.marginal_analysis

    return {
        "providers": sorted(
            rec.providers
        ),

        "monthly_price": int(
            rec.total_price
        ),

        "preference_coverage_percent": round(
            rec.preference_coverage * 100,
            2,
        ),

        "remaining_budget": int(
            budget - rec.total_price
        ),

        "budget_usage_percent": round(
            rec.total_price / budget * 100,
            2,
        ) if budget > 0 else 0.0,

        "has_ads": bool(
            rec.has_ads
        ),

        "plans": build_plan_data(rec),

        "comparison_with_balanced": {
            "monthly_price_change": int(
                marginal.marginal_cost
            ),

            "coverage_change_pp": round(
                marginal.marginal_coverage_pp,
                2,
            ),

            "added_providers": sorted(
                marginal.added_providers
            ),

            "removed_providers": sorted(
                marginal.removed_providers
            ),
        },
    }


# ==========================================
# 4. 개인화 추천 콘텐츠 추출
# ==========================================

def build_recommended_content_data(result):

    providers = set(
        result.recommendations.balanced.providers
    )

    contents = filter_recommended_contents(
        contents=result.recommended_contents,
        providers=providers,
        limit=6,
    )

    return [
        {
            "title": content.title,

            "media_type": content.media_type,

            "genres": list(
                content.genres
            ),

            "available_providers": sorted(
                providers.intersection(
                    content.providers
                )
            ),
        }

        for content in contents
    ]


# ==========================================
# 5. Gemini 입력 데이터 생성
# ==========================================

def build_ai_report_payload(
    request,
    result,
):

    catalog = load_content_catalog()

    catalog_lookup = {
        (
            content["tmdb_id"],
            content["media_type"],
        ): content

        for content in catalog
    }

    recommendations = result.recommendations

    return {
        "user_preferences": {

            "budget": int(
                request.budget
            ),

            "allow_ads": bool(
                request.allow_ads
            ),

            "max_combination": (
                request.max_combination
            ),

            "selected_contents": (
                build_selected_content_data(
                    request,
                    catalog_lookup,
                )
            ),

            "preferred_genres": list(
                request.preferred_genres
            ),

            "genre_distribution_percent": {
                genre: round(
                    value * 100,
                    2,
                )

                for genre, value
                in result.genre_distribution.items()
            },
        },

        "recommendations": {

            "balanced": (
                build_recommendation_data(
                    recommendations.balanced,
                    request.budget,
                )
            ),

            "budget_friendly": (
                build_recommendation_data(
                    recommendations.budget_friendly,
                    request.budget,
                )
            ),

            "coverage_maximized": (
                build_recommendation_data(
                    recommendations.coverage_maximized,
                    request.budget,
                )
            ),
        },

        "recommended_contents": (
            build_recommended_content_data(
                result
            )
        ),
    }
