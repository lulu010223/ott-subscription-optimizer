
import streamlit as st
import plotly.graph_objects as go


# ==========================================
# 1. 장르명 한글 변환
# ==========================================

GENRE_LABELS = {
    "Action": "액션",
    "Adventure": "모험",
    "Animation": "애니메이션",
    "Comedy": "코미디",
    "Crime": "범죄",
    "Documentary": "다큐멘터리",
    "Drama": "드라마",
    "Family": "가족",
    "Fantasy": "판타지",
    "History": "역사",
    "Horror": "공포",
    "Music": "음악",
    "Mystery": "미스터리",
    "Romance": "로맨스",
    "Science Fiction": "SF",
    "TV Movie": "TV 영화",
    "Thriller": "스릴러",
    "War": "전쟁",
    "Western": "서부극",
    "Action & Adventure": "액션·모험",
    "Kids": "어린이",
    "News": "뉴스",
    "Reality": "예능·리얼리티",
    "Sci-Fi & Fantasy": "SF·판타지",
    "Soap": "연속극",
    "Talk": "토크쇼",
    "War & Politics": "전쟁·정치",
}


GENRE_COLORS = [
    "#9147FF",
    "#B68AFF",
    "#6945C6",
    "#D6B8FF",
    "#48378F",
]


OTHER_COLOR = "#555163"

MAX_DISPLAY_GENRES = 5


# ==========================================
# 2. 시각화 데이터 가공
# ==========================================

def prepare_genre_chart_data(
    genre_distribution,
):

    sorted_genres = sorted(
        genre_distribution.items(),
        key=lambda item: (
            -item[1],
            item[0],
        ),
    )

    main_genres = sorted_genres[
        :MAX_DISPLAY_GENRES
    ]

    remaining_genres = sorted_genres[
        MAX_DISPLAY_GENRES:
    ]

    labels = [
        GENRE_LABELS.get(genre, genre)
        for genre, _ in main_genres
    ]

    values = [
        float(value)
        for _, value in main_genres
    ]

    colors = GENRE_COLORS[
        :len(main_genres)
    ]

    other_value = sum(
        value
        for _, value in remaining_genres
    )

    if other_value > 0:

        labels.append("기타")

        values.append(
            float(other_value)
        )

        colors.append(
            OTHER_COLOR
        )

    return labels, values, colors


# ==========================================
# 3. 도넛 차트 생성
# ==========================================

def create_genre_donut(
    labels,
    values,
    colors,
):

    top_genre = labels[0]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.68,
                sort=False,
                direction="clockwise",
                rotation=0,
                marker=dict(
                    colors=colors,
                    line=dict(
                        color="#111118",
                        width=2,
                    ),
                ),
                textinfo="none",
                hovertemplate=(
                    "%{label}<br>"
                    "장르 비중: %{percent:.1%}"
                    "<extra></extra>"
                ),
                showlegend=False,
            )
        ]
    )

    fig.update_layout(
        height=220,
        margin=dict(
            l=5,
            r=5,
            t=5,
            b=5,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#E8E8F0",
        ),
        annotations=[
            dict(
                text=(
                    "<span style='"
                    "font-size:11px;"
                    "color:#A5A5B5;'>"
                    "TOP GENRE</span>"
                    "<br>"
                    f"<b>{top_genre}</b>"
                ),
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=17,
                    color="#F5F5FA",
                ),
            )
        ],
    )

    return fig


# ==========================================
# 4. 장르 분석 컴포넌트
# ==========================================

def render_genre_chart(
    genre_distribution,
):

    with st.container(border=True):

        st.markdown(
            "**선호 장르 분석**"
        )

        st.caption(
            "선택한 콘텐츠와 선호 장르 기반"
        )

        if not genre_distribution:

            st.info(
                "분석할 장르 정보가 없습니다."
            )

            return

        labels, values, colors = (
            prepare_genre_chart_data(
                genre_distribution
            )
        )

        fig = create_genre_donut(
            labels=labels,
            values=values,
            colors=colors,
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={
                "displayModeBar": False,
                "responsive": True,
            },
            key="preference_genre_donut",
        )

        # 장르별 범례

        for label, value, color in zip(
            labels,
            values,
            colors,
        ):

            st.markdown(
                f"""
                <div style="
                    display:flex;
                    align-items:center;
                    justify-content:space-between;
                    margin:5px 0;
                    font-size:13px;
                ">
                    <div style="
                        display:flex;
                        align-items:center;
                        gap:8px;
                    ">
                        <span style="
                            display:inline-block;
                            width:10px;
                            height:10px;
                            border-radius:3px;
                            background:{color};
                        "></span>
                        <span>{label}</span>
                    </div>
                    <span style="
                        font-weight:600;
                        color:#D6C4F5;
                    ">
                        {value:.1%}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )
