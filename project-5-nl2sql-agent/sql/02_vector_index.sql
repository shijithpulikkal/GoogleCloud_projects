CREATE VECTOR INDEX schema_idx
ON `finops-observatory.nl2sql_demo.schema_embeddings`
(
  embedding
)
OPTIONS(
  index_type = 'IVF',
  distance_type = 'COSINE'
);