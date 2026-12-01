import streamlit as st

from web.content_search import ContentSearchRepository


@st.cache_data(ttl=3600, show_spinner=False)
def load_content_catalog():

    repository = ContentSearchRepository()

    return repository.fetch_content_catalog()