CREATE OR REPLACE TABLE `finops-observatory.livability.kerala_amenities` AS
SELECT
  f.osm_id,

  (
    SELECT value
    FROM UNNEST(f.all_tags)
    WHERE key = 'name'
    LIMIT 1
  ) AS name,

  (
    SELECT value
    FROM UNNEST(f.all_tags)
    WHERE key = 'amenity'
    LIMIT 1
  ) AS amenity_type,

  f.geometry

FROM `bigquery-public-data.geo_openstreetmap.planet_features` AS f

CROSS JOIN `finops-observatory.livability.kerala_boundary` AS k

WHERE EXISTS (
  SELECT 1
  FROM UNNEST(f.all_tags)
  WHERE key = 'amenity'
    AND value IN (
      'hospital',
      'clinic',
      'school',
      'college',
      'bus_station',
      'pharmacy'
    )
)

AND ST_INTERSECTS(
  f.geometry,
  k.geometry
);