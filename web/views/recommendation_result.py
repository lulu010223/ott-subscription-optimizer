
import streamlit as st

from web.components.comparison_chart import (
    render_comparison_charts,
)

from web.components.header import (
    render_header,
)

from web.components.recommendation_card import (
    render_main_recommendation,
    render_summary_metrics,
    render_alternative_card,
)

from web.components.recommended_contents import (
    render_recommended_contents,
)

from web.components.genre_chart import (
    render_genre_chart,
)


def render_recommendation_result():

    # ======================================
    # 세션 데이터 확인
    # ======================================

    request = st.session_state.get(
        "recommendation_request"
    )

    result = st.session_state.get(
        "recommendation_result"
    )

    if request is None or result is None:

        st.session_state.current_page = (
            "preference_input"
        )

        st.rerun()

    recommendations = result.recommendations

    balanced = recommendations.balanced

    # ======================================
    # 페이지 헤더
    # ======================================

    render_header(current_step=2)

    st.markdown(
        """
        <div style="
            color:#B68AFF;
            font-size:13px;
            letter-spacing:2px;
            margin-top:12px;
        ">
            YOUR OTT RECOMMENDATION
        </div>

        <h1>
            당신에게 가장
            <span style="color:#9147FF;">
                적합한 OTT 조합
            </span>이에요.
        </h1>

        <p style="color:#A5A5B5;">
            당신의 취향과 예산을 분석한 결과,
            비용과 취향 충족도의 균형을
            고려한 구독 조합을 추천합니다.
        </p>
        """,
        unsafe_allow_html=True,
    )

    # ======================================
    # 1. 균형형 추천 및 장르 분석
    # ======================================

    recommendation_col, genre_col = (
        st.columns([3, 2])
    )

    with recommendation_col:

        render_main_recommendation(
            rec=balanced,
            budget=request.budget,
        )

    with genre_col:

        render_genre_chart(
            genre_distribution=(
                result.genre_distribution
            ),
        )

    # ======================================
    # 2. 핵심 분석 지표
    # ======================================

    render_summary_metrics(
        rec=balanced,
        budget=request.budget,
    )

    # ======================================
    # 3. 추천 콘텐츠
    # ======================================

    render_recommended_contents(
        result=result,
    )

    # ======================================
    # 4. 대안 추천
    # ======================================

    st.subheader("다른 추천 조합")

    st.caption(
        "비용 절약과 취향 충족 중 "
        "어떤 가치를 더 중요하게 생각하는지 "
        "비교해 보세요."
    )

    budget_col, coverage_col = st.columns(2)

    with budget_col:

        render_alternative_card(
            label="비용 절약형",
            rec=recommendations.budget_friendly,
            balanced=balanced,
        )

    with coverage_col:

        render_alternative_card(
            label="취향 충족형",
            rec=recommendations.coverage_maximized,
            balanced=balanced,
        )

    # ======================================
    # 비교 분석 임시 테스트

    st.divider()

    render_comparison_charts(result)

    # ======================================
    # 5. 페이지 이동
    # ======================================

    st.divider()

    back_col, _, next_col = st.columns(
        [1, 1, 2]
    )

    with back_col:

        if st.button(
            "← 취향 다시 입력",
            width="stretch",
        ):

            st.session_state.current_page = (
                "preference_input"
            )

            st.rerun()

    with next_col:

        st.button(
            "AI 추천 요약 및 상세 분석 보기 →",
            type="primary",
            width="stretch",
            disabled=True,
            help=(
                "상세 분석 기능은 "
                "다음 단계에서 구현됩니다."
            ),
        )
