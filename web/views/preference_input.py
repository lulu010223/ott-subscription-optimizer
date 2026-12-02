import logging

import streamlit as st

from web.data_cache import load_content_catalog

from web.components.header import render_header

from web.components.content_selector import (
    render_content_selector,
)

from web.components.subscription_form import (
    render_subscription_form,
)

from web.services.recommendation_service import (
    run_recommendation,
)

from recommendation.recommendation_engine import (
    RecommendationRequest,
)


logger = logging.getLogger(__name__)


# ==========================================
# 추천 요청 생성 및 추천 엔진 실행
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

    # ------------------------------------------
    # 이전 추천 결과 및 AI 리포트 초기화
    # ------------------------------------------

    for key in [
        "recommendation_request",
        "recommendation_result",
        "recommendation_elapsed_time",
        "ai_report",
        "ai_report_error",
    ]:
        st.session_state.pop(key, None)

    try:

        # ------------------------------------------
        # 1. 추천 요청 객체 생성
        # ------------------------------------------

        request = RecommendationRequest(
            selected_content_keys=selected_content_keys,
            **subscription_conditions,
        )

        print(
            "[DEBUG] Recommendation request created",
            flush=True,
        )

        # print(
        #     f"[DEBUG] Request: {request}",
        #     flush=True,
        # )

        # ------------------------------------------
        # 2. 추천 엔진 실행
        # ------------------------------------------

        with st.spinner(
            "당신의 취향과 구독 조건을 분석하고 있습니다...",
            show_time=True,
        ):

            print(
                "[DEBUG] Recommendation started",
                flush=True,
            )

            result, elapsed_time = run_recommendation(
                request
            )

            print(
                f"[DEBUG] Recommendation completed: "
                f"{elapsed_time:.2f}s",
                flush=True,
            )

        # ------------------------------------------
        # 3. 추천 결과 세션 저장
        # ------------------------------------------

        st.session_state.recommendation_request = (
            request
        )

        st.session_state.recommendation_result = (
            result
        )

        st.session_state.recommendation_elapsed_time = (
            elapsed_time
        )

        print(
            "[DEBUG] Recommendation result saved",
            flush=True,
        )

    except ValueError:

        logger.exception(
            "Invalid recommendation request"
        )

        st.error(
            "추천 요청을 처리하지 못했습니다. "
            "입력 조건을 확인한 후 다시 시도해주세요."
        )
        return

    except Exception:

        logger.exception("Recommendation failed")

        st.error(
            "추천 결과를 생성하는 중 오류가 발생했습니다. "
            "잠시 후 다시 시도해주세요."
        )
        return

    # ------------------------------------------
    # 4. 추천 결과 페이지로 이동
    # ------------------------------------------

    st.session_state.current_page = (
        "recommendation_result"
    )

    print(
        "[DEBUG] Switching to recommendation_result",
        flush=True,
    )

    st.rerun()


# ==========================================
# 취향 입력 페이지
# ==========================================

def render_preference_input():

    render_header(current_step=1)

    st.html(
        """
        <div class="ott-preference-hero">
            <h1>
                당신의 <span>취향</span>을 알려주세요
            </h1>
            <p>
                당신이 좋아하는 콘텐츠를 기반으로,
                가장 잘 맞는 OTT 조합을 추천해 드려요.
            </p>
        </div>
        """
    )

    # ------------------------------------------
    # 콘텐츠 데이터 불러오기
    # ------------------------------------------

    try:

        with st.spinner(
            "콘텐츠 데이터를 불러오는 중입니다..."
        ):

            catalog = load_content_catalog()

    except Exception:

        logger.exception(
            "Failed to load content catalog"
        )

        st.error(
            "콘텐츠 데이터를 불러오지 못했습니다. "
            "잠시 후 다시 시도해주세요."
        )

        st.stop()

    # ------------------------------------------
    # 1. 콘텐츠 검색 및 선택
    # ------------------------------------------

    selected_content_keys = render_content_selector(
        catalog
    )

    # ------------------------------------------
    # 2. 선호 장르 및 구독 조건 입력
    # ------------------------------------------

    subscription_conditions = (
        render_subscription_form()
    )

    # ------------------------------------------
    # 3. 추천 요청 생성 및 추천 엔진 실행
    # ------------------------------------------

    render_recommendation_button(
        selected_content_keys,
        subscription_conditions,
    )
