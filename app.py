
import streamlit as st

from web.styles import apply_global_styles

from web.views.preference_input import (
    render_preference_input,
)

from web.views.recommendation_result import (
    render_recommendation_result,
)

from web.views.detailed_analysis import (
    render_detailed_analysis,
)


# ==========================================
# Streamlit 기본 환경 설정
# ==========================================

st.set_page_config(
    page_title="OTT Picker",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_global_styles()


# ==========================================
# 페이지 상태 초기화
# ==========================================

if "current_page" not in st.session_state:

    st.session_state.current_page = (
        "preference_input"
    )


# ==========================================
# 페이지 라우팅
# ==========================================

current_page = st.session_state.current_page

print(
    f"[DEBUG] Current page: {current_page}",
    flush=True,
)

if current_page == "preference_input":

    render_preference_input()

elif current_page == "recommendation_result":

    print(
        "[DEBUG] Rendering recommendation result page",
        flush=True,
    )

    render_recommendation_result()

    print(
        "[DEBUG] Result page rendered successfully",
        flush=True,
    )

elif current_page == "detailed_analysis":

    render_detailed_analysis()

else:

    st.session_state.current_page = (
        "preference_input"
    )

    st.rerun()


# ==========================================
# 공통 출처 표기
# ==========================================

st.divider()

st.caption(
    "Content metadata and images provided by TMDB."
)
