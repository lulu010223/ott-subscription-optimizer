
import time

from recommendation.content_repository import (
    ContentRepository,
)

from recommendation.recommendation_engine import (
    RecommendationEngine,
    RecommendationRequest,
    RecommendationEngineResult,
)

from web.data_cache import (
    load_content_embeddings,
    load_ott_options,
)


# ==========================================
# 1. 캐싱 기반 콘텐츠 데이터 소스
# ==========================================

class CachedContentRepository(ContentRepository):

    def __init__(self, timings, client=None):

        super().__init__(client=client)

        self.timings = timings

    # 사용자 선택 콘텐츠는 BigQuery 직접 조회

    def fetch_selected_contents(self, content_keys):

        start = time.perf_counter()

        print(
            "[PERF] Loading selected contents...",
            flush=True,
        )

        result = super().fetch_selected_contents(
            content_keys
        )

        elapsed = time.perf_counter() - start

        self.timings["selected_contents"] = elapsed

        print(
            f"[PERF] Selected contents: "
            f"{elapsed:.2f}s",
            flush=True,
        )

        return result

    # 전체 콘텐츠 임베딩은 캐시 사용

    def fetch_content_embeddings(self, limit=None):

        if limit is not None and limit < 1:

            raise ValueError(
                "limit은 1 이상이어야 합니다."
            )

        start = time.perf_counter()

        print(
            "[PERF] Accessing content embeddings...",
            flush=True,
        )

        contents = load_content_embeddings()

        if limit is not None:

            contents = contents[:limit]

        elapsed = time.perf_counter() - start

        self.timings["content_embeddings"] = elapsed

        print(
            f"[PERF] Content embeddings: "
            f"{elapsed:.2f}s "
            f"({len(contents):,} rows)",
            flush=True,
        )

        return contents


# ==========================================
# 2. 캐싱 기반 OTT 구독 상품 데이터 소스
# ==========================================

class CachedOTTDataFetcher:

    def __init__(self, timings):

        self.timings = timings

    def fetch_all_options(self):

        start = time.perf_counter()

        print(
            "[PERF] Accessing OTT options...",
            flush=True,
        )

        options = load_ott_options()

        elapsed = time.perf_counter() - start

        self.timings["ott_options"] = elapsed

        print(
            f"[PERF] OTT options: "
            f"{elapsed:.2f}s "
            f"({len(options)} options)",
            flush=True,
        )

        return options


# ==========================================
# 3. 추천 엔진 실행 및 성능 측정
# ==========================================

def run_recommendation(
    request: RecommendationRequest,
) -> tuple[RecommendationEngineResult, float]:

    start_time = time.perf_counter()

    timings = {}

    # ------------------------------------------
    # 데이터 소스 초기화
    # ------------------------------------------

    init_start = time.perf_counter()

    content_source = CachedContentRepository(
        timings=timings,
    )

    option_source = CachedOTTDataFetcher(
        timings=timings,
    )

    timings["initialization"] = (
        time.perf_counter() - init_start
    )

    # ------------------------------------------
    # 추천 엔진 생성
    # ------------------------------------------

    engine = RecommendationEngine(
        content_source=content_source,
        option_source=option_source,
    )

    # ------------------------------------------
    # 추천 알고리즘 실행
    # ------------------------------------------

    engine_start = time.perf_counter()

    result = engine.recommend(request)

    engine_elapsed = (
        time.perf_counter() - engine_start
    )

    # ------------------------------------------
    # 데이터 조회 및 캐시 접근 시간 합산
    # ------------------------------------------

    data_loading_time = sum(
        timings.get(key, 0.0)
        for key in [
            "ott_options",
            "selected_contents",
            "content_embeddings",
        ]
    )

    algorithm_time = (
        engine_elapsed - data_loading_time
    )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    # ------------------------------------------
    # 성능 측정 결과 출력
    # ------------------------------------------

    print("\n" + "=" * 55, flush=True)

    print(
        "[PERF] RECOMMENDATION PERFORMANCE",
        flush=True,
    )

    print("=" * 55, flush=True)

    print(
        f"Initialization       : "
        f"{timings['initialization']:.2f}s"
    )

    print(
        f"OTT options          : "
        f"{timings.get('ott_options', 0):.2f}s"
    )

    print(
        f"Selected contents    : "
        f"{timings.get('selected_contents', 0):.2f}s"
    )

    print(
        f"Content embeddings   : "
        f"{timings.get('content_embeddings', 0):.2f}s"
    )

    print(
        f"Algorithm processing : "
        f"{algorithm_time:.2f}s"
    )

    print("-" * 55)

    print(
        f"Total data loading   : "
        f"{data_loading_time:.2f}s"
    )

    print(
        f"Total elapsed time   : "
        f"{elapsed_time:.2f}s"
    )

    if elapsed_time > 0:

        print(
            f"Data loading ratio   : "
            f"{data_loading_time / elapsed_time:.2%}"
        )

    print("=" * 55 + "\n", flush=True)

    return result, elapsed_time
