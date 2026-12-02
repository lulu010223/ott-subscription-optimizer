import html

import streamlit as st

from recommendation.visualization_data import (
    filter_recommended_contents,
)

from web.data_cache import (
    load_content_catalog,
)


DEFAULT_CONTENT_LIMIT = 6


# ==========================================
# 1. 콘텐츠 메타데이터 연결
# ==========================================

def build_catalog_lookup(catalog):

    return {
        (
            content["tmdb_id"],
            content["media_type"],
        ): content

        for content in catalog
    }


# ==========================================
# 2. 개별 추천 콘텐츠 카드
# ==========================================

def render_recommended_content_card(
    content,
    metadata,
    providers,
):

    poster_url = metadata.get("poster_url")

    if poster_url:
        st.image(poster_url, width="stretch")
    else:
        st.html(
            '<div class="poster-placeholder">'
            '포스터 없음</div>'
        )

    title = html.escape(content.title or "제목 없음")

    media_label = (
        "영화" if content.media_type == "movie" else "TV 시리즈"
    )

    release_date = metadata.get("release_date")
    release_year = str(release_date)[:4] if release_date else ""

    info = " · ".join(
        value for value in [media_label, release_year] if value
    )

    genres = " · ".join(content.genres[:2])

    available_providers = sorted(
        set(content.providers).intersection(providers)
    )

    provider_names = " · ".join(available_providers)

    st.html(
        f'<div class="result-content-info">'
        f'<div class="result-content-title" title="{title}">'
        f'{title}</div>'
        f'<div class="result-content-meta">'
        f'{html.escape(info)}</div>'
        f'<div class="result-content-provider">'
        f'{html.escape(provider_names)}</div>'
        f'<div class="result-content-genre">'
        f'{html.escape(genres)}</div>'
        f'</div>'
    )


def render_recommended_contents(result):

    balanced = (
        result.recommendations.balanced
    )

    providers = set(
        balanced.providers
    )

    with st.container(border=True, key="recommended_contents_section"):

        st.subheader(
            "당신을 위한 추천 콘텐츠"
        )

        st.caption(
            "당신의 취향과 추천 OTT 조합을 "
            "기반으로 선별한 콘텐츠입니다."
        )

        if not result.recommended_contents:

            st.info(
                "표시할 추천 콘텐츠가 없습니다."
            )

            return

        # OTT별 필터

        provider_options = [
            "전체",
            *sorted(providers),
        ]

        selected = st.pills(
            "시청 가능 OTT",
            options=provider_options,
            default="전체",
            selection_mode="single",
            label_visibility="collapsed",
            key="recommended_content_provider",
        )

        selected_provider = (
            None
            if selected not in providers
            else selected
        )

        # 추천 콘텐츠 필터링

        contents = filter_recommended_contents(
            contents=result.recommended_contents,
            providers=providers,
            selected_provider=selected_provider,
            limit=DEFAULT_CONTENT_LIMIT,
        )

        if not contents:

            st.info(
                "해당 OTT에서 시청 가능한 "
                "추천 콘텐츠가 없습니다."
            )

            return

        # 기존 캐싱된 콘텐츠 카탈로그 활용

        catalog = load_content_catalog()

        catalog_lookup = build_catalog_lookup(
            catalog
        )

        # 추천 콘텐츠 카드 표시

        columns = st.columns(
            DEFAULT_CONTENT_LIMIT
        )

        for index, content in enumerate(contents):

            key = (
                content.tmdb_id,
                content.media_type,
            )

            metadata = catalog_lookup.get(
                key, {}
            )

            with columns[index]:

                render_recommended_content_card(
                    content=content,
                    metadata=metadata,
                    providers=providers,
                )

        st.caption(
            "콘텐츠 제공 여부는 수집된 "
            "OTT 카탈로그 데이터를 기준으로 하며, "
            "실제 서비스와 차이가 있을 수 있습니다."
        )
