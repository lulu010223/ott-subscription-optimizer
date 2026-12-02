
import html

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
# 2. AI 리포트 공통 헤더
# ==========================================

def render_report_heading():

    st.html(
        '<div class="ott-ai-report-heading">'
            '<div class="ott-ai-report-title">'
                '<span class="ott-ai-sparkle">✦</span>'
                ' AI 맞춤 분석 리포트'
            '</div>'
            '<div class="ott-ai-model-label">'
                'powered by Gemini · Vertex AI'
            '</div>'
        '</div>'
    )


# ==========================================
# 3. AI 분석 카드
# ==========================================

def render_analysis_card(
    number,
    title,
    content,
    featured=False,
):

    card_class = "ott-analysis-card"

    if featured:
        card_class += " ott-analysis-card-featured"

    safe_title = html.escape(str(title))
    safe_content = html.escape(str(content))

    st.html(
        f'<div class="{card_class}">'
            '<div class="ott-analysis-card-heading">'
                '<span class="ott-analysis-number">'
                    f'{number}'
                '</span>'
                '<span class="ott-analysis-card-title">'
                    f'{safe_title}'
                '</span>'
            '</div>'
            '<div class="ott-analysis-card-content">'
                f'{safe_content}'
            '</div>'
        '</div>'
    )


# ==========================================
# 4. AI 분석 리포트 표시
# ==========================================

def render_ai_report(report):

    with st.container(key="ai_report_section"):

        render_report_heading()

        with st.container(key="ai_analysis_top"):

            taste_col, reason_col = st.columns(
                [1, 1],
                gap="medium",
            )

            with taste_col:

                render_analysis_card(
                    number="01",
                    title="나의 콘텐츠 취향",
                    content=report.taste_analysis,
                )

            with reason_col:

                render_analysis_card(
                    number="02",
                    title="이 조합을 추천하는 이유",
                    content=report.recommendation_reason,
                    featured=True,
                )

        render_analysis_card(
            number="03",
            title="나에게 적합한 구독 전략",
            content=report.subscription_strategy,
        )

        st.html(
            '<div class="ott-ai-disclaimer">'
                'AI 분석은 추천 결과를 바탕으로 '
                '생성되며 일부 설명에 오류가 있을 수 있습니다.'
            '</div>'
        )


# ==========================================
# 5. AI 분석 영역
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

    with st.container(
        border=True,
        key="ai_report_error_section",
    ):

        render_report_heading()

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
# 6. 상세 분석 페이지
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

    # 페이지 제목

    st.html(
        '<div class="ott-analysis-hero">'
            '<h1>'
                '<span>AI가 분석한</span> '
                '당신만의 OTT 추천 리포트'
            '</h1>'
            '<p>'
                '취향과 예산을 고려한 개인화 분석 리포트'
            '</p>'
        '</div>'
    )

        # 추천 조합 비교 차트

    with st.container(
        border=True,
        key="detailed_comparison_section",
    ):

        render_comparison_charts(result)

    # AI 분석 리포트

    render_ai_analysis(
        request,
        result,
    )

    # 추천 결과 페이지로 돌아가기

    st.divider()

    if st.button(
        "← 추천 결과로 돌아가기",
        key="back_to_recommendation_result",
        width="stretch",
    ):

        st.session_state.current_page = (
            "recommendation_result"
        )

        st.rerun()
