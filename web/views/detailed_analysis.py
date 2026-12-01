
import streamlit as st

from web.components.header import (
    render_header,
)

from web.components.comparison_chart import (
    render_comparison_charts,
)

from web.services.ai_report_service import (
    AIReportError,
    run_ai_report,
)


# ==========================================
# 1. AI 분석 리포트 생성
# ==========================================

def generate_report(request, result):

    try:

        with st.spinner(
            "Gemini가 추천 결과를 분석하고 있습니다..."
        ):

            report = run_ai_report(
                request,
                result,
            )

        st.session_state["ai_report"] = report

        st.session_state.pop(
            "ai_report_error",
            None,
        )

        return report

    except AIReportError:

        st.session_state["ai_report_error"] = (
            "AI 분석 리포트를 생성하지 못했습니다. "
            "잠시 후 다시 시도해주세요."
        )

        return None


# ==========================================
# 2. AI 분석 리포트 표시
# ==========================================

def render_ai_report(report):

    with st.container(border=True):

        st.subheader("✨ AI 맞춤 분석 리포트")

        st.markdown("**나의 콘텐츠 취향**")

        st.text(report.taste_analysis)

        st.divider()

        st.markdown("**이 조합을 추천하는 이유**")

        st.text(report.recommendation_reason)

        st.divider()

        st.markdown("**나에게 적합한 구독 전략**")

        st.text(report.subscription_strategy)

        st.divider()

        st.caption(
            "Powered by Gemini · Vertex AI"
        )

        st.caption(
            "AI 분석은 추천 결과를 바탕으로 "
            "생성되며 일부 설명에 오류가 있을 수 있습니다."
        )


# ==========================================
# 3. AI 분석 영역
# ==========================================

def render_ai_analysis(request, result):

    report = st.session_state.get(
        "ai_report"
    )

    error = st.session_state.get(
        "ai_report_error"
    )

    # 최초 진입 시 분석 리포트 생성

    if report is None and error is None:

        report = generate_report(
            request,
            result,
        )

    # 분석 성공

    if report is not None:

        render_ai_report(report)

        return

    # 분석 실패 및 재시도

    with st.container(border=True):

        st.subheader("✨ AI 맞춤 분석 리포트")

        st.warning(
            st.session_state.get(
                "ai_report_error",
                "AI 분석을 이용할 수 없습니다.",
            )
        )

        if st.button(
            "AI 분석 다시 시도",
            key="retry_ai_report",
        ):

            st.session_state.pop(
                "ai_report_error",
                None,
            )

            st.rerun()


# ==========================================
# 4. 상세 분석 페이지
# ==========================================

def render_detailed_analysis():

    request = st.session_state.get(
        "recommendation_request"
    )

    result = st.session_state.get(
        "recommendation_result"
    )

    # 추천 결과가 없는 경우 입력 페이지로 이동

    if request is None or result is None:

        st.session_state.current_page = (
            "preference_input"
        )

        st.rerun()

        return

    render_header(current_step=3)

    st.markdown(
        """
        <div style="
            text-align:center;
            padding:20px 0 30px 0;
        ">
            <h1>당신을 위한 OTT 구독 분석</h1>
            <p style="color:#A5A5B5;">
                취향과 예산을 고려한
                개인화 분석 리포트
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # AI 분석 리포트

    render_ai_analysis(
        request,
        result,
    )

    st.divider()

    # 추천 조합 비교 차트

    render_comparison_charts(result)

    st.divider()

    # 추천 결과 페이지로 돌아가기

    if st.button(
        "← 추천 결과로 돌아가기",
        key="back_to_recommendation_result",
        width="stretch",
    ):

        st.session_state.current_page = (
            "recommendation_result"
        )

        st.rerun()
