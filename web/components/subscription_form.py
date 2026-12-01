
import streamlit as st


# ==========================================
# 장르 매핑
# ==========================================

GENRE_MAP = {
    "드라마": "드라마",
    "코미디": "코미디",
    "액션": "액션",
    "로맨스": "로맨스",
    "스릴러": "스릴러",
    "범죄": "범죄",
    "SF": "SF",
    "판타지": "판타지",
    "공포": "공포",
    "미스터리": "미스터리",
    "애니메이션": "애니메이션",
    "다큐멘터리": "다큐멘터리",
    "예능·리얼리티": "Reality",
    "가족": "가족",
    "액션·모험(TV)": "Action & Adventure",
    "SF·판타지(TV)": "Sci-Fi & Fantasy",
}


COMBINATION_MAP = {
    "제한 없음": None,
    "1개": 1,
    "2개": 2,
    "3개": 3,
}


# ==========================================
# 선호 장르 선택
# ==========================================

def render_genre_selector():

    with st.container(border=True):

        st.subheader(
            "2. 선호하는 장르를 선택해주세요."
        )

        st.caption(
            "선택 사항 · 최대 3개까지 선택할 수 있습니다."
        )

        selected_labels = st.pills(
            "선호 장르",
            options=list(GENRE_MAP.keys()),
            selection_mode="multi",
            label_visibility="collapsed",
            key="preferred_genre_labels",
        ) or []

        genre_count = len(selected_labels)

        st.caption(
            f"선택한 장르: {genre_count}/3"
        )

        if genre_count > 3:

            st.warning(
                "선호 장르는 최대 3개까지 "
                "선택할 수 있습니다."
            )

        preferred_genres = [
            GENRE_MAP[label]
            for label in selected_labels
        ]

        return preferred_genres


# ==========================================
# 구독 조건 입력
# ==========================================

def render_subscription_conditions():

    with st.container(border=True):

        st.subheader(
            "3. 구독 조건을 입력해주세요."
        )

        st.caption(
            "월 구독 예산과 원하는 구독 조건을 "
            "설정해주세요."
        )

        budget = st.slider(
            "월 구독 예산",
            min_value=5000,
            max_value=50000,
            value=20000,
            step=500,
            format="%d원",
            key="subscription_budget",
        )

        st.markdown(
            f"""
            <div style="
                color:#B68AFF;
                font-size:26px;
                font-weight:700;
                text-align:right;
            ">
                {budget:,}원 / 월
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        allow_ads = st.toggle(
            "광고 포함 요금제 허용",
            value=True,
            key="allow_ads",
        )

        st.caption(
            "광고 포함 요금제를 허용하면 "
            "더 저렴한 조합을 추천받을 수 있습니다."
        )

        combination_label = st.radio(
            "최대 구독 상품 수",
            options=list(COMBINATION_MAP.keys()),
            horizontal=True,
            key="max_combination_label",
        )

        max_combination = COMBINATION_MAP[
            combination_label
        ]

        st.caption(
            "결합 상품은 하나의 구독 상품으로 "
            "계산됩니다."
        )

        return {
            "budget": budget,
            "allow_ads": allow_ads,
            "max_combination": max_combination,
        }


# ==========================================
# 통합 구독 조건 입력 컴포넌트
# ==========================================

def render_subscription_form():

    genre_col, condition_col = st.columns(2)

    with genre_col:

        preferred_genres = render_genre_selector()

    with condition_col:

        conditions = render_subscription_conditions()

    return {
        "preferred_genres": preferred_genres,
        **conditions,
    }
