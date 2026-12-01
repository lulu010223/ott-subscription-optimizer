import streamlit as st

from web.data_cache import load_content_catalog

from web.components.header import render_header

from web.components.content_selector import (
    render_content_selector,
)


def render_preference_input():

    render_header(current_step=1)

    st.markdown(
        """
        <h1 style="text-align:center;">
            당신의
            <span style="color:#9147FF;">취향</span>을
            알려주세요
        </h1>

        <p style="text-align:center; color:#A5A5B5;">
            당신이 좋아하는 콘텐츠를 기반으로,
            가장 잘 맞는 OTT 조합을 추천해 드려요.
        </p>
        """,
        unsafe_allow_html=True,
    )

    try:

        with st.spinner(
            "콘텐츠 데이터를 불러오는 중입니다..."
        ):

            catalog = load_content_catalog()

    except Exception as error:

        st.error(
            "콘텐츠 데이터를 불러오지 못했습니다."
        )

        st.exception(error)

        st.stop()

    selected_content_keys = render_content_selector(
        catalog
    )

    # TODO: 선호 장르 및 구독 조건 입력
    # TODO: RecommendationRequest 생성
    # TODO: Recommendation Engine 연동