CREATE OR REPLACE TABLE `finops-observatory.livability.town_accessibility` AS

WITH towns AS (
  SELECT
    osm_id,
    name,
    place_type,
    ST_CENTROID(geometry) AS town_centroid
  FROM `finops-observatory.livability.kerala_towns`
)

SELECT
  t.osm_id,
  t.name AS town_name,
  t.place_type,

  ANY_VALUE(t.town_centroid) AS town_centroid,

  COUNTIF(
    a.amenity_type IN ('hospital', 'clinic')
  ) AS healthcare_count,

  COUNTIF(
    a.amenity_type IN ('school', 'college')
  ) AS education_count,

  COUNTIF(
    a.amenity_type = 'bus_station'
  ) AS transit_count,

  COUNTIF(
    a.amenity_type = 'pharmacy'
  ) AS pharmacy_count,

  MIN(
    IF(
      a.amenity_type IN ('hospital', 'clinic'),
      ST_DISTANCE(
        t.town_centroid,
        a.geometry
      ),
      NULL
    )
  ) AS nearest_healthcare_m

FROM towns AS t

LEFT JOIN `finops-observatory.livability.kerala_amenities` AS a
  ON ST_DWITHIN(
    t.town_centroid,
    a.geometry,
    3000
  )

GROUP BY
  t.osm_id,
  t.name,
  t.place_type;