import streamlit as st

from web.styles import apply_global_styles

from web.views.preference_input import (
    render_preference_input,
)


st.set_page_config(
    page_title="OTT Picker",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


apply_global_styles()


# 페이지 구성

pages = [
    st.Page(
        render_preference_input,
        title="취향 입력",
        default=True,
    ),
]


navigation = st.navigation(
    pages,
    position="hidden",
)

navigation.run()


# 공통 출처 표기

st.divider()

st.caption(
    "Content metadata and images provided by TMDB."
)