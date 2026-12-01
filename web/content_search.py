from google.cloud import bigquery


PROJECT_ID = "lulu260902"
DATASET_ID = "ott_optimizer"
LOCATION = "asia-northeast3"

POSTER_BASE_URL = "https://image.tmdb.org/t/p/w342"


def get_poster_url(poster_path):
    if not poster_path:
        return None

    poster_path = poster_path.strip()

    if not poster_path.startswith("/"):
        return None

    return f"{POSTER_BASE_URL}{poster_path}"


class ContentSearchRepository:

    def __init__(self, client=None):
        self.client = client or bigquery.Client(
            project=PROJECT_ID,
            location=LOCATION,
        )

    def fetch_content_catalog(self):
        query = f"""
            SELECT
                tmdb_id,
                media_type,
                title,
                original_title,
                release_date,
                poster_path,
                popularity,
                genres,
                providers
            FROM
                `{PROJECT_ID}.{DATASET_ID}.content_analysis`
            ORDER BY
                popularity DESC,
                media_type,
                tmdb_id
        """

        rows = self.client.query(query).result()

        return [
            {
                **dict(row),
                "poster_url": get_poster_url(
                    row["poster_path"]
                ),
            }
            for row in rows
        ]


def search_contents(
    catalog,
    keyword="",
    media_type=None,
    limit=8,
):
    keyword = keyword.strip().casefold()
    results = []

    for content in catalog:

        if (
            media_type
            and content["media_type"] != media_type
        ):
            continue

        title = (content["title"] or "").casefold()
        original_title = (
            content["original_title"] or ""
        ).casefold()

        if (
            keyword
            and keyword not in title
            and keyword not in original_title
        ):
            continue

        results.append(content)

        if len(results) >= limit:
            break

    return results