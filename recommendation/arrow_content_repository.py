
import time

import numpy as np
import pyarrow.compute as pc

from google.cloud import bigquery
from google.cloud import bigquery_storage

from recommendation.content_repository import (
    ContentRepository,
    PROJECT_ID,
    DATASET_ID,
    LOCATION,
    MODEL_NAME,
    DIMENSION,
)


class ArrowContentRepository(ContentRepository):
    """Storage API 및 Arrow 기반 콘텐츠 조회."""

    def fetch_content_embeddings(
        self,
        limit: int | None = None,
    ) -> list[dict]:

        if limit is not None and limit < 1:
            raise ValueError(
                "limit은 1 이상이어야 합니다."
            )

        total_start = time.perf_counter()

        # 1. 기존 Repository와 동일한 SQL

        query = f"""
        SELECT
            c.tmdb_id,
            c.media_type,
            c.title,
            c.genres,
            c.providers,
            e.embedding
        FROM `{PROJECT_ID}.{DATASET_ID}.content_analysis` c
        INNER JOIN
            `{PROJECT_ID}.{DATASET_ID}.content_embeddings` e
            ON c.tmdb_id = e.tmdb_id
            AND c.media_type = e.media_type
        WHERE e.model_name = @model_name
            AND e.embedding_dimension = @dimension
            AND ARRAY_LENGTH(e.embedding) = @dimension
        ORDER BY c.media_type, c.tmdb_id
        """

        parameters = [
            bigquery.ScalarQueryParameter(
                "model_name", "STRING", MODEL_NAME
            ),
            bigquery.ScalarQueryParameter(
                "dimension", "INT64", DIMENSION
            ),
        ]

        if limit is not None:

            query += "\nLIMIT @limit"

            parameters.append(
                bigquery.ScalarQueryParameter(
                    "limit", "INT64", limit
                )
            )

        job_config = bigquery.QueryJobConfig(
            query_parameters=parameters
        )

        # 2. BigQuery 쿼리 실행

        start = time.perf_counter()

        rows = self.client.query(
            query,
            job_config=job_config,
            location=LOCATION,
        ).result()

        query_time = time.perf_counter() - start

        # 3. Storage API 기반 Arrow 조회

        start = time.perf_counter()

        storage_client = (
            bigquery_storage.BigQueryReadClient()
        )

        try:

            table = rows.to_arrow(
                bqstorage_client=storage_client,
            )

        finally:

            storage_client.transport.close()

        arrow_time = time.perf_counter() - start

        if table.num_rows == 0:
            return []

        # 4. Arrow → NumPy 변환

        start = time.perf_counter()

        embedding_column = (
            table["embedding"].combine_chunks()
        )

        if embedding_column.null_count:
            raise ValueError(
                "NULL 임베딩이 존재합니다."
            )

        lengths = pc.list_value_length(
            embedding_column
        )

        if (
            pc.min(lengths).as_py() != DIMENSION
            or pc.max(lengths).as_py() != DIMENSION
        ):
            raise ValueError(
                "임베딩 차원이 일치하지 않습니다."
            )

        embedding_matrix = (
            embedding_column.flatten()
            .to_numpy(zero_copy_only=False)
            .reshape(table.num_rows, DIMENSION)
        )

        if embedding_matrix.dtype != np.float64:
            raise ValueError(
                "임베딩 자료형이 일치하지 않습니다."
            )

        if not np.isfinite(embedding_matrix).all():
            raise ValueError(
                "유효하지 않은 임베딩 값이 존재합니다."
            )

        if not np.any(
            embedding_matrix != 0, axis=1
        ).all():
            raise ValueError(
                "영벡터 임베딩이 존재합니다."
            )

        embedding_matrix.setflags(write=False)

        numpy_time = time.perf_counter() - start

        # 5. 메타데이터 변환 및 중복 검증

        start = time.perf_counter()

        contents = table.drop(
            ["embedding"]
        ).to_pylist()

        seen = set()

        for index, content in enumerate(contents):

            key = (
                content["tmdb_id"],
                content["media_type"],
            )

            if key in seen:
                raise ValueError(
                    f"중복 콘텐츠 발견: {key}"
                )

            seen.add(key)

            content["genres"] = list(
                content["genres"] or []
            )

            content["providers"] = list(
                content["providers"] or []
            )

            content["embedding"] = (
                embedding_matrix[index]
            )

        metadata_time = (
            time.perf_counter() - start
        )

        total_time = (
            time.perf_counter() - total_start
        )

        # 6. 성능 측정 로그

        print("\n" + "=" * 55)

        print("[ARROW] EMBEDDING LOAD PERFORMANCE")

        print("=" * 55)

        print(f"Rows                : {len(contents):,}")

        print(f"Query time          : {query_time:.2f}s")

        print(f"Arrow load time     : {arrow_time:.2f}s")

        print(f"NumPy conversion    : {numpy_time:.2f}s")

        print(f"Metadata conversion : {metadata_time:.2f}s")

        print(f"Total elapsed time  : {total_time:.2f}s")

        print(
            f"Embedding memory    : "
            f"{embedding_matrix.nbytes / 1024**2:.2f} MiB"
        )

        print("=" * 55 + "\n", flush=True)

        return contents
