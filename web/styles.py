import streamlit as st


def apply_global_styles():

    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1440px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        div[data-testid="stImage"] img {
            border-radius: 10px;
            aspect-ratio: 2 / 3;
            object-fit: cover;
            width: 100%;
        }

        div[data-testid="stButton"] button {
            border-radius: 8px;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )