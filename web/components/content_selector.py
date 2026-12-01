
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

    st.session_state.selected_contents.pop(
        key,
        None,
    )


# ==========================================
# 콘텐츠 포스터 카드
# ==========================================

def render_content_card(content):

    key = get_content_key(content)

    is_selected = (
        key in st.session_state.selected_contents
    )

    if content["poster_url"]:

        st.image(
            content["poster_url"],
            width="stretch",
        )

    else:

        st.markdown(
            """
            <div style="
                aspect-ratio:2/3;
                background:#242430;
                border-radius:10px;
                display:flex;
                align-items:center;
                justify-content:center;
                color:#A5A5B5;
            ">
                No Poster
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.text(content["title"] or "제목 없음")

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

    st.caption(
        f"{media_label} · {year}"
        if year
        else media_label
    )

    st.button(
        "✓ 선택됨" if is_selected else "+ 선택",
        key=f"select_{key[0]}_{key[1]}",
        type=(
            "primary"
            if is_selected
            else "secondary"
        ),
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

    with st.container(border=True):

        st.subheader(
            "1. 최근에 재미있게 본 콘텐츠를 선택해주세요."
        )

        st.caption(
            "좋아하는 영화나 TV 프로그램을 "
            "3개 이상, 최대 10개까지 선택해주세요."
        )

        keyword = st.text_input(
            "콘텐츠 검색",
            placeholder="영화, 드라마 제목을 검색해보세요.",
            label_visibility="collapsed",
            key="content_search_keyword",
        )

        media_filter = st.radio(
            "콘텐츠 유형",
            options=["전체", "영화", "TV 프로그램"],
            horizontal=True,
            label_visibility="collapsed",
            key="content_media_filter",
        )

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

            columns = st.columns(8)

            for index, content in enumerate(results):

                with columns[index]:

                    render_content_card(content)


# ==========================================
# 선택한 콘텐츠 표시
# ==========================================

def render_selected_contents():

    with st.container(border=True):

        selected = st.session_state.selected_contents
        selected_count = len(selected)

        st.subheader(
            f"선택한 콘텐츠 ({selected_count}/10)"
        )

        st.progress(selected_count / 10)

        if not selected:

            st.caption(
                "아직 선택한 콘텐츠가 없습니다."
            )

        else:

            selected_items = list(selected.items())

            for start in range(0, selected_count, 5):

                columns = st.columns(5)

                for index, (key, content) in enumerate(
                    selected_items[start:start + 5]
                ):

                    with columns[index]:

                        with st.container(border=True):

                            st.text(
                                content["title"]
                                or "제목 없음"
                            )

                            st.caption(
                                " · ".join(
                                    content["genres"] or []
                                )
                            )

                            st.button(
                                "✕ 삭제",
                                key=f"remove_{key[0]}_{key[1]}",
                                width="stretch",
                                on_click=remove_content,
                                args=(key,),
                            )

        if selected_count < 3:

            st.info(
                f"콘텐츠를 {3 - selected_count}개 "
                "더 선택해주세요."
            )

        else:

            st.success(
                "최소 콘텐츠 선택 조건을 충족했습니다."
            )

        if selected_count == 10:

            st.caption(
                "최대 선택 가능 개수에 도달했습니다."
            )


# ==========================================
# 통합 콘텐츠 선택 컴포넌트
# ==========================================

def render_content_selector(catalog):

    initialize_selection()

    render_content_search(catalog)

    render_selected_contents()

    return list(
        st.session_state.selected_contents.keys()
    )
