
import streamlit as st
import plotly.graph_objects as go


# ==========================================
# 1. 차트 스타일
# ==========================================

COMPARISON_COLORS = {
    "비용 절약형": "#36A269",
    "균형형": "#9147FF",
    "취향 충족형": "#B68AFF",
}


def apply_chart_layout(fig, height=260):

    fig.update_layout(
        height=height,
        margin=dict(
            l=10,
            r=30,
            t=15,
            b=15,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#E8E8F0",
            size=12,
        ),
        showlegend=False,
        hoverlabel=dict(
            bgcolor="#252331",
            font_color="#FFFFFF",
        ),
    )

    return fig


# ==========================================
# 2. 추천 조합 비교 데이터
# ==========================================

def build_comparison_data(result):

    recommendations = result.recommendations

    items = [
        (
            "비용 절약형",
            recommendations.budget_friendly,
        ),
        (
            "균형형",
            recommendations.balanced,
        ),
        (
            "취향 충족형",
            recommendations.coverage_maximized,
        ),
    ]

    return [
        {
            "label": label,
            "price": rec.total_price,
            "coverage": (
                rec.preference_coverage * 100
            ),
            "color": COMPARISON_COLORS[label],
        }

        for label, rec in items
    ]


# ==========================================
# 3. 월 구독료 비교 차트
# ==========================================

def create_cost_chart(data, budget):

    labels = [
        item["label"]
        for item in data
    ]

    prices = [
        item["price"]
        for item in data
    ]

    colors = [
        item["color"]
        for item in data
    ]

    fig = go.Figure(
        go.Bar(
            x=prices,
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[
                f"{price:,}원"
                for price in prices
            ],
            textposition="auto",
            hovertemplate=(
                "%{y}<br>"
                "월 구독료: %{x:,}원"
                "<extra></extra>"
            ),
        )
    )

    if budget > 0:

        fig.add_vline(
            x=budget,
            line_dash="dash",
            line_color="#777787",
        )

    fig.update_xaxes(
        range=[
            0,
            max(
                budget,
                max(prices),
                1,
            ) * 1.15,
        ],
        ticksuffix="원",
        tickformat=",",
        gridcolor="#292735",
    )

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False,
    )

    return apply_chart_layout(fig)


# ==========================================
# 4. 취향 충족도 비교 차트
# ==========================================

def create_coverage_chart(data):

    labels = [
        item["label"]
        for item in data
    ]

    coverages = [
        item["coverage"]
        for item in data
    ]

    colors = [
        item["color"]
        for item in data
    ]

    fig = go.Figure(
        go.Bar(
            x=coverages,
            y=labels,
            orientation="h",
            marker_color=colors,
            text=[
                f"{coverage:.2f}%"
                for coverage in coverages
            ],
            textposition="auto",
            hovertemplate=(
                "%{y}<br>"
                "취향 충족도: %{x:.2f}%"
                "<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(
        range=[0, 100],
        ticksuffix="%",
        gridcolor="#292735",
    )

    fig.update_yaxes(
        autorange="reversed",
        showgrid=False,
    )

    return apply_chart_layout(fig)


# ==========================================
# 5. 추천 조합 비교 분석 컴포넌트
# ==========================================

def render_comparison_charts(result):

    data = build_comparison_data(result)

    budget = result.budget

    config = {
        "displayModeBar": False,
        "responsive": True,
    }

    st.subheader("추천 조합 비교 분석")

    cost_col, coverage_col = st.columns(2)

    with cost_col:

        with st.container(border=True):

            st.markdown("**월 구독료 비교**")

            st.caption(
                f"설정 예산: {budget:,}원"
            )

            st.plotly_chart(
                create_cost_chart(data, budget),
                width="stretch",
                config=config,
                key="comparison_cost_chart",
            )

    with coverage_col:

        with st.container(border=True):

            st.markdown("**취향 충족도 비교**")

            st.caption(
                "취향 관련 콘텐츠의 "
                "가중 충족 비율"
            )

            st.plotly_chart(
                create_coverage_chart(data),
                width="stretch",
                config=config,
                key="comparison_coverage_chart",
            )
