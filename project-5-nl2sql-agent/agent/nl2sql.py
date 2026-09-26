import vertexai

from google import genai
from google.cloud import bigquery
from vertexai.language_models import TextEmbeddingModel


PROJECT_ID = "finops-observatory"

vertexai.init(
    project=PROJECT_ID,
    location="us-central1",
)

embed_model = TextEmbeddingModel.from_pretrained(
    "text-embedding-004"
)

genai_client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location="us-central1",
)

client = bigquery.Client(
    project=PROJECT_ID
)


def retrieve_schema_context(
    question,
    top_k=5,
):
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
      top_k => {top_k},
      distance_type => 'COSINE'
    )
    """

    return client.query(
        query
    ).to_dataframe()


def generate_sql(
    question,
):
    context_df = retrieve_schema_context(
        question
    )

    context_text = "\n".join(
        context_df["text"].tolist()
    )

    prompt = f"""
You are a BigQuery SQL generator.

Use ONLY the schema information below.

If the question cannot be answered using the schema,
respond with exactly:

CANNOT_ANSWER

Schema Context
--------------
{context_text}

Rules
-----
- Output ONLY SQL.
- No markdown.
- No explanations.
- Never use SELECT *.
- Fully qualify Stack Overflow table names.
- Always include LIMIT unless the query is an aggregate.
- If required schema information is missing, respond exactly with CANNOT_ANSWER.

Question:
{question}

SQL:
"""

    response = genai_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    return (
        response.text.strip(),
        context_df,
    )