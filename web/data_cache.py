
import time

import streamlit as st

from web.content_search import (
    ContentSearchRepository,
)

from recommendation.content_repository import (
    PROJECT_ID,
    DATASET_ID,
)

from recommendation.arrow_content_repository import (
    ArrowContentRepository,
)

from recommendation.candidate_generator import (
    OTTDataFetcher,
)


CACHE_TTL = 3600


# ==========================================
# 1. 콘텐츠 검색 카탈로그 캐싱
# ==========================================

@st.cache_data(
    ttl=CACHE_TTL,
    show_spinner=False,
)
def load_content_catalog():

    repository = ContentSearchRepository()

    return repository.fetch_content_catalog()


# ==========================================
# 2. 전체 콘텐츠 임베딩 캐싱
# ==========================================

@st.cache_resource(
    ttl=CACHE_TTL,
    show_spinner=False,
    max_entries=1,
)
def load_content_embeddings():

    start_time = time.perf_counter()

    print(
        "[CACHE MISS] Loading content embeddings "
        "via Storage API and Arrow...",
        flush=True,
    )

    repository = ArrowContentRepository()

    try:

        contents = (
            repository.fetch_content_embeddings()
        )

    finally:

        repository.client.close()

    elapsed_time = (
        time.perf_counter() - start_time
    )

    memory_mib = sum(
        content["embedding"].nbytes
        for content in contents
    ) / (1024 ** 2)

    print(
        f"[CACHE CREATED] Content embeddings: "
        f"{len(contents):,} rows",
        flush=True,
    )

    print(
        f"[CACHE CREATED] Embedding memory: "
        f"{memory_mib:.2f} MiB",
        flush=True,
    )

    print(
        f"[CACHE CREATED] Loading time: "
        f"{elapsed_time:.2f}s",
        flush=True,
    )

    return contents


# ==========================================
# 3. OTT 구독 상품 캐싱
# ==========================================

@st.cache_data(
    ttl=CACHE_TTL,
    show_spinner=False,
    max_entries=1,
)
def load_ott_options():

    start_time = time.perf_counter()

    print(
        "[CACHE MISS] Loading OTT options "
        "from BigQuery...",
        flush=True,
    )

    fetcher = OTTDataFetcher(
        project_id=PROJECT_ID,
        dataset_id=DATASET_ID,
    )

    options = fetcher.fetch_all_options()

    elapsed_time = (
        time.perf_counter() - start_time
    )

    print(
        f"[CACHE CREATED] OTT options: "
        f"{len(options)} options",
        flush=True,
    )

    print(
        f"[CACHE CREATED] Loading time: "
        f"{elapsed_time:.2f}s",
        flush=True,
    )

    return options


# ==========================================
# 4. 추천 데이터 캐시 초기화
# ==========================================

def clear_recommendation_cache():

    load_content_embeddings.clear()

    load_ott_options.clear()

    print(
        "[CACHE] Recommendation cache cleared",
        flush=True,
    )
