
import time

from recommendation.content_repository import (
    ContentRepository,
)

from recommendation.candidate_generator import (
    OTTDataFetcher,
)

from recommendation.recommendation_engine import (
    RecommendationEngine,
    RecommendationRequest,
    RecommendationEngineResult,
)


PROJECT_ID = "lulu260902"
DATASET_ID = "ott_optimizer"


def run_recommendation(
    request: RecommendationRequest,
) -> tuple[RecommendationEngineResult, float]:

    start_time = time.perf_counter()

    # 1. BigQuery 콘텐츠 데이터 소스

    content_source = ContentRepository()

    # 2. OTT 요금제 데이터 소스

    option_source = OTTDataFetcher(
        project_id=PROJECT_ID,
        dataset_id=DATASET_ID,
        client=content_source.client,
    )

    # 3. 추천 엔진 생성

    engine = RecommendationEngine(
        content_source=content_source,
        option_source=option_source,
    )

    # 4. 추천 알고리즘 실행

    result = engine.recommend(request)

    # 5. 실행 시간 측정

    elapsed_time = (
        time.perf_counter() - start_time
    )

    return result, elapsed_time
