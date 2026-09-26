import vertexai
from vertexai.language_models import TextEmbeddingModel

from google.cloud import bigquery


PROJECT_ID = "finops-observatory"

vertexai.init(
    project=PROJECT_ID,
    location="us-central1",
)

embed_model = TextEmbeddingModel.from_pretrained(
    "text-embedding-004"
)

client = bigquery.Client(
    project=PROJECT_ID
)


def main():
    question = (
        "Which users have the highest reputation?"
    )

    embedding = (
        embed_model
        .get_embeddings([question])[0]
        .values
    )

    query = f"""
    SELECT
      base.id,
      base.text,
      distance
    FROM VECTOR_SEARCH(
      TABLE `finops-observatory.nl2sql_demo.schema_embeddings`,
      'embedding',
      (
        SELECT {embedding} AS embedding
      ),
      top_k => 5,
      distance_type => 'COSINE'
    )
    """

    result = client.query(
        query
    ).to_dataframe()

    print(result)


if __name__ == "__main__":
    main()