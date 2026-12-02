
import streamlit as st
import plotly.graph_objects as go


# ==========================================
# 1. 차트 스타일
# ==========================================

COMPARISON_COLORS = {
    "비용 절약형": "#77758F",
    "균형형": "#9147FF",
    "취향 충족형": "#B68AFF",
}

CHART_TEXT = "#F5F5FA"
CHART_MUTED = "#A5A5B5"
CHART_GRID = "#2D2D3B"


def apply_chart_layout(fig, height=180):

    fig.update_layout(
        height=height,

        margin=dict(
            l=10,
            r=15,
            t=15,
            b=5,
        ),

        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            color=CHART_TEXT,
            size=12,
        ),

        showlegend=False,

        bargap=0.58,

        hoverlabel=dict(
            bgcolor="#252331",
            bordercolor="#51406C",
            font_color="#FFFFFF",
            font_size=12,
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        showline=False,
        zeroline=False,
        fixedrange=True,

        tickfont=dict(
            color=CHART_MUTED,
            size=12,
        ),

        automargin=True,
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=CHART_GRID,
        gridwidth=1,
        zeroline=False,
        showline=False,
        fixedrange=True,

        tickfont=dict(
            color=CHART_MUTED,
            size=11,
        ),

        automargin=True,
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
# 3. 공통 차트 범례
# ==========================================

def render_comparison_legend():

    legend_items = []

    for label, color in COMPARISON_COLORS.items():

        legend_items.append(
            '<div style="'
                'display:flex;'
                'align-items:center;'
                'gap:7px;'
                'white-space:nowrap;'
            '">'
                '<span style="'
                    'display:inline-block;'
                    'width:10px;'
                    'height:10px;'
                    'border-radius:3px;'
                    f'background:{color};'
                '"></span>'
                '<span style="'
                    'font-size:12px;'
                    'color:#A5A5B5;'
                '">'
                    f'{label}'
                '</span>'
            '</div>'
        )

    st.html(
        '<div style="'
            'display:flex;'
            'justify-content:center;'
            'align-items:center;'
            'flex-wrap:wrap;'
            'gap:20px;'
            'padding:4px 0 8px;'
        '">'
        + "".join(legend_items)
        + '</div>'
    )


# ==========================================
# 4. 월 구독료 비교 차트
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
            x=labels,
            y=prices,

            orientation="v",

            marker=dict(
                color=colors,
                line=dict(width=0),
            ),

            text=[
                f"{price:,}원"
                for price in prices
            ],

            textposition="outside",

            textfont=dict(
                color=CHART_TEXT,
                size=13,
            ),

            cliponaxis=False,

            hovertemplate=(
                "%{x}<br>"
                "월 구독료: %{y:,}원"
                "<extra></extra>"
            ),
        )
    )

    max_value = max(
        budget,
        max(prices),
        1,
    )

    if budget > 0:

        fig.add_hline(
            y=budget,

            line_dash="dash",
            line_color="#B68AFF",
            line_width=1.2,

            annotation_text="설정 예산",
            annotation_position="top right",

            annotation_font=dict(
                color="#B68AFF",
                size=11,
            ),
        )

    fig.update_xaxes(
        categoryorder="array",
        categoryarray=labels,
    )

    fig.update_yaxes(
        range=[
            0,
            max_value * 1.22,
        ],

        ticksuffix="원",
        tickformat=",",
        nticks=5,
    )

    return apply_chart_layout(fig)


# ==========================================
# 5. 취향 충족도 비교 차트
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
            x=labels,
            y=coverages,

            orientation="v",

            marker=dict(
                color=colors,
                line=dict(width=0),
            ),

            text=[
                f"{coverage:.2f}%"
                for coverage in coverages
            ],

            textposition="outside",

            textfont=dict(
                color=CHART_TEXT,
                size=13,
            ),

            cliponaxis=False,

            hovertemplate=(
                "%{x}<br>"
                "취향 충족도: %{y:.2f}%"
                "<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(
        categoryorder="array",
        categoryarray=labels,
    )

    fig.update_yaxes(
        range=[0, 100],

        tickvals=[
            0,
            25,
            50,
            75,
            100,
        ],

        ticksuffix="%",
    )

    return apply_chart_layout(fig)


# ==========================================
# 6. 추천 조합 비교 분석 컴포넌트
# ==========================================

def render_comparison_charts(result):

    data = build_comparison_data(result)

    budget = result.budget

    config = {
        "displayModeBar": False,
        "responsive": True,
        "scrollZoom": False,
    }

    # 비교 분석 영역 제목

    st.html(
        '<div style="'
            'font-size:20px;'
            'font-weight:700;'
            'color:#F5F5FA;'
            'margin-bottom:4px;'
        '">'
            '추천 조합 비교 분석'
        '</div>'

        '<div style="'
            'font-size:13px;'
            'color:#A5A5B5;'
            'line-height:1.6;'
        '">'
            '구독 비용과 취향 충족도를 비교해 '
            '나에게 적합한 조합을 선택해 보세요.'
        '</div>'
    )

    # 공통 범례

    render_comparison_legend()

    # 차트 배치

    cost_col, coverage_col = st.columns(
        [1, 1],
        gap="medium",
    )

    # 월 구독료 비교

    with cost_col:

        with st.container(
            border=True,
            key="comparison_cost_section",
        ):

            st.markdown("**월 구독료 비교**")

            st.caption(
                f"설정 예산: {budget:,}원"
            )

            st.plotly_chart(
                create_cost_chart(data, budget),
                width="stretch",
                config=config,
                key="comparison_cost_chart",
                theme=None,
            )

    # 취향 충족도 비교

    with coverage_col:

        with st.container(
            border=True,
            key="comparison_coverage_section",
        ):

            st.markdown("**취향 충족도 비교**")

            st.caption(
                "취향 관련 콘텐츠의 가중 충족 비율"
            )

            st.plotly_chart(
                create_coverage_chart(data),
                width="stretch",
                config=config,
                key="comparison_coverage_chart",
                theme=None,
            )
