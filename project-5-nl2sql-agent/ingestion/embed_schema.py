import vertexai
from vertexai.language_models import TextEmbeddingModel

from google.cloud import bigquery

from schema_docs import SCHEMA_DOCS


PROJECT_ID = "finops-observatory"

vertexai.init(
    project=PROJECT_ID,
    location="us-central1",
)

model = TextEmbeddingModel.from_pretrained(
    "text-embedding-004"
)

client = bigquery.Client(
    project=PROJECT_ID
)


def main():
    rows = []

    for doc in SCHEMA_DOCS:

        embedding = (
            model.get_embeddings(
                [doc["text"]]
            )[0]
            .values
        )

        rows.append(
            {
                "id": doc["id"],
                "text": doc["text"],
                "embedding": embedding,
            }
        )

    table_id = (
        "finops-observatory."
        "nl2sql_demo."
        "schema_embeddings"
    )

    load_job = client.load_table_from_json(
        rows,
        table_id,
        job_config=bigquery.LoadJobConfig(
            write_disposition="WRITE_TRUNCATE"
        ),
    )

    load_job.result()

    print(
        f"Loaded {len(rows)} schema docs"
    )


if __name__ == "__main__":
    main()