
from html import escape

import streamlit as st

from web.content_search import search_contents


# ==========================================
# 콘텐츠 선택 상태 관리
# ==========================================

def initialize_selection():
    if "selected_contents" not in st.session_state:
        st.session_state.selected_contents = {}


def get_content_key(content):
    return (
        content["tmdb_id"],
        content["media_type"],
    )


def toggle_content(content):
    key = get_content_key(content)
    selected = st.session_state.selected_contents

    if key in selected:
        del selected[key]

    elif len(selected) < 10:
        selected[key] = content


def remove_content(key):
    st.session_state.selected_contents.pop(key, None)


# ==========================================
# 콘텐츠 포스터 카드
# ==========================================

def render_content_card(content):
    key = get_content_key(content)

    is_selected = (
        key in st.session_state.selected_contents
    )

    title = escape(
        content["title"] or "제목 없음",
        quote=True,
    )

    media_label = (
        "영화"
        if content["media_type"] == "movie"
        else "TV"
    )

    release_date = content["release_date"]

    year = (
        str(release_date.year)
        if release_date
        else ""
    )

    metadata = (
        f"{media_label} · {year}"
        if year
        else media_label
    )

    with st.container(
        key=f"content_card_{key[0]}_{key[1]}",
        gap="small",
    ):

        st.markdown(
                            f"""
                            <div class="content-metadata">
                                {metadata}
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
        
        if content["poster_url"]:
            st.image(
                content["poster_url"],
                width="stretch",
            )

        else:
            st.markdown(
                """
                <div class="poster-placeholder">
                    No Poster
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="content-title" title="{title}">
                {title}
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.button(
            "✓ 선택됨" if is_selected else "+ 선택",
            key=f"select_{key[0]}_{key[1]}",
            type="primary" if is_selected else "secondary",
            width="stretch",
            disabled=(
                not is_selected
                and len(
                    st.session_state.selected_contents
                ) >= 10
            ),
            on_click=toggle_content,
            args=(content,),
        )


# ==========================================
# 콘텐츠 검색 영역
# ==========================================

def render_content_search(catalog):

    with st.container(
        border=True,
        key="content_search_section",
    ):

        title_col, search_col = st.columns(
            [3, 2],
            gap="small",
            vertical_alignment="center",
        )

        with title_col:
            st.subheader(
                "1. 최근에 재미있게 본 콘텐츠를 선택해주세요."
            )

            st.caption(
                "좋아하는 영화나 TV 프로그램을 "
                "3개 이상, 최대 10개까지 선택해주세요."
            )

        with search_col:
            keyword = st.text_input(
                "콘텐츠 검색",
                placeholder="영화, 드라마 제목을 검색해보세요.",
                label_visibility="collapsed",
                key="content_search_keyword",
            )

        media_filter = st.segmented_control(
            "콘텐츠 유형",
            options=["전체", "영화", "TV 프로그램"],
            default="전체",
            selection_mode="single",
            label_visibility="collapsed",
            key="content_media_filter",
        ) or "전체"

        media_type_map = {
            "전체": None,
            "영화": "movie",
            "TV 프로그램": "tv",
        }

        media_type = media_type_map[media_filter]

        if not keyword.strip() and media_type is None:

            movies = search_contents(
                catalog,
                media_type="movie",
                limit=4,
            )

            tv_programs = search_contents(
                catalog,
                media_type="tv",
                limit=4,
            )

            results = movies + tv_programs

        else:
            results = search_contents(
                catalog,
                keyword=keyword,
                media_type=media_type,
                limit=8,
            )

        if not results:
            st.info("검색 결과가 없습니다.")

        else:

            with st.container(key="content_poster_grid"):

                columns = st.columns(
                    8,
                    gap="small",
                )

                for index, content in enumerate(results):
                    with columns[index]:
                        render_content_card(content)

        st.divider()

        render_selected_contents()


# ==========================================
# 선택한 콘텐츠 표시
# ==========================================

def render_selected_contents():

    selected = st.session_state.selected_contents
    selected_count = len(selected)

    if selected_count < 3:
        status = (
            f"콘텐츠를 {3 - selected_count}개 더 선택해주세요."
        )
        status_class = "selection-pending"

    elif selected_count == 10:
        status = "최대 선택 개수 도달"
        status_class = "selection-complete"

    else:
        status = "최소 선택 조건 충족"
        status_class = "selection-complete"

    with st.container(
        key="selected_contents_section",
        gap="small",
    ):

        st.markdown(
            f"""
            <div class="selection-heading">
                <strong>
                    선택한 콘텐츠 ({selected_count}/10)
                </strong>
                <span class="{status_class}">
                    {status}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not selected:
            st.caption("아직 선택한 콘텐츠가 없습니다.")

        else:

            with st.container(
                horizontal=True,
                horizontal_alignment="left",
                gap="small",
                key="selected_content_tags",
            ):

                for key, content in selected.items():

                    title = content["title"] or "제목 없음"

                    st.button(
                        f"{title} ×",
                        key=f"remove_{key[0]}_{key[1]}",
                        width="content",
                        help=f"{title} 선택 해제",
                        on_click=remove_content,
                        args=(key,),
                    )


# ==========================================
# 통합 콘텐츠 선택 컴포넌트
# ==========================================

def render_content_selector(catalog):

    initialize_selection()

    render_content_search(catalog)

    return list(
        st.session_state.selected_contents.keys()
    )
