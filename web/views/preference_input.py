import logging

from web.services.recommendation_service import (
    run_recommendation,
)

logger = logging.getLogger(__name__)

import streamlit as st

from web.data_cache import load_content_catalog

from web.components.header import render_header

from web.components.content_selector import (
    render_content_selector,
)

from web.components.subscription_form import (
    render_subscription_form,
)

from recommendation.recommendation_engine import (
    RecommendationRequest,
)


# ==========================================
# 추천 요청 생성 및 입력 검증
# ==========================================


def render_recommendation_button(
    selected_content_keys,
    subscription_conditions,
):

    is_valid_input = (
        3 <= len(selected_content_keys) <= 10
        and len(
            subscription_conditions["preferred_genres"]
        ) <= 3
    )

    st.write("")

    _, button_col, _ = st.columns([1, 2, 1])

    with button_col:

        recommend_clicked = st.button(
            "최적의 OTT 구독 조합 추천받기 →",
            type="primary",
            width="stretch",
            disabled=not is_valid_input,
            key="recommend_button",
        )

    if not recommend_clicked:
        return

    # 이전 추천 결과 초기화

    for key in [
        "recommendation_request",
        "recommendation_result",
        "recommendation_elapsed_time",
    ]:
        st.session_state.pop(key, None)

    try:

        # 1. 추천 요청 생성

        request = RecommendationRequest(
            selected_content_keys=selected_content_keys,
            **subscription_conditions,
        )

        # 2. 추천 엔진 실행

        with st.spinner(
            "당신의 취향과 구독 조건을 분석하고 있습니다...",
            show_time=True,
        ):

            result, elapsed_time = run_recommendation(
                request
            )

        # 3. 추천 결과 세션 저장

        st.session_state.recommendation_request = request

        st.session_state.recommendation_result = result

        st.session_state.recommendation_elapsed_time = (
            elapsed_time
        )

        st.success(
            "OTT 구독 조합 추천이 완료되었습니다."
        )

        # 4. 개발용 결과 검증

        recommendations = result.recommendations

        with st.expander(
            "개발용 추천 결과 확인",
            expanded=True,
        ):

            st.json({
                "budget": request.budget,
                "percentile": result.percentile,
                "threshold": result.threshold,
                "total_content_count": (
                    result.total_content_count
                ),
                "analyzed_content_count": (
                    result.analyzed_content_count
                ),
                "relevant_content_count": (
                    result.relevant_content_count
                ),
                "total_candidate_count": (
                    recommendations.total_candidate_count
                ),
                "pareto_candidate_count": (
                    recommendations.pareto_candidate_count
                ),
                "elapsed_time": round(
                    elapsed_time, 2
                ),
            })

            for label, rec in [
                (
                    "균형형",
                    recommendations.balanced,
                ),
                (
                    "비용 절약형",
                    recommendations.budget_friendly,
                ),
                (
                    "취향 충족형",
                    recommendations.coverage_maximized,
                ),
            ]:

                st.markdown(f"#### {label}")

                st.json({
                    "items": list(rec.items),
                    "providers": sorted(rec.providers),
                    "total_price": rec.total_price,
                    "preference_coverage": round(
                        rec.preference_coverage * 100,
                        2,
                    ),
                    "has_ads": rec.has_ads,
                })

    except ValueError as error:

        st.error(str(error))

    except Exception:

        logger.exception("Recommendation failed")

        st.error(
            "추천 결과를 생성하는 중 오류가 발생했습니다. "
            "잠시 후 다시 시도해주세요."
        )


# ==========================================
# 취향 입력 페이지
# ==========================================

def render_preference_input():

    render_header(current_step=1)

    st.markdown(
        """
        <h1 style="text-align:center;">
            당신의
            <span style="color:#9147FF;">취향</span>을
            알려주세요
        </h1>

        <p style="text-align:center; color:#A5A5B5;">
            당신이 좋아하는 콘텐츠를 기반으로,
            가장 잘 맞는 OTT 조합을 추천해 드려요.
        </p>
        """,
        unsafe_allow_html=True,
    )

    try:

        with st.spinner(
            "콘텐츠 데이터를 불러오는 중입니다..."
        ):

            catalog = load_content_catalog()

    except Exception as error:

        st.error(
            "콘텐츠 데이터를 불러오지 못했습니다."
        )

        st.exception(error)

        st.stop()

    # 1. 콘텐츠 검색 및 선택

    selected_content_keys = render_content_selector(
        catalog
    )

    # 2. 선호 장르 및 구독 조건 입력

    subscription_conditions = (
        render_subscription_form()
    )

    # 3. 추천 요청 생성

    render_recommendation_button(
        selected_content_keys,
        subscription_conditions,
    )
