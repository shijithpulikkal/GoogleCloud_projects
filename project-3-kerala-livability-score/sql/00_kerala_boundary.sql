CREATE OR REPLACE TABLE `finops-observatory.livability.kerala_boundary` AS
SELECT
  osm_id,
  (
    SELECT value
    FROM UNNEST(all_tags)
    WHERE key = 'name'
    LIMIT 1
  ) AS name,
  geometry
FROM `bigquery-public-data.geo_openstreetmap.planet_features`
WHERE EXISTS (
  SELECT 1
  FROM UNNEST(all_tags)
  WHERE key = 'boundary'
    AND value = 'administrative'
)
AND EXISTS (
  SELECT 1
  FROM UNNEST(all_tags)
  WHERE key = 'name'
    AND LOWER(value) = 'kerala'
)
ORDER BY
  ST_AREA(geometry) DESC
LIMIT 1;