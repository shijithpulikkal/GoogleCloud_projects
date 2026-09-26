CREATE OR REPLACE TABLE `finops-observatory.livability.town_scores` AS

WITH normalized AS (
  SELECT
    ta.osm_id,
    ta.town_name,
    ta.place_type,
    ta.town_centroid,
    ta.healthcare_count,
    ta.education_count,
    ta.transit_count,
    ta.pharmacy_count,
    ta.nearest_healthcare_m,

    SAFE_DIVIDE(
      ta.healthcare_count - MIN(ta.healthcare_count) OVER(),
      MAX(ta.healthcare_count) OVER() - MIN(ta.healthcare_count) OVER()
    ) AS healthcare_norm,

    SAFE_DIVIDE(
      ta.education_count - MIN(ta.education_count) OVER(),
      MAX(ta.education_count) OVER() - MIN(ta.education_count) OVER()
    ) AS education_norm,

    SAFE_DIVIDE(
      ta.transit_count - MIN(ta.transit_count) OVER(),
      MAX(ta.transit_count) OVER() - MIN(ta.transit_count) OVER()
    ) AS transit_norm

  FROM `finops-observatory.livability.town_accessibility` AS ta
),

scored AS (
  SELECT
    normalized.osm_id,
    normalized.town_name,
    normalized.place_type,
    normalized.town_centroid,
    normalized.healthcare_count,
    normalized.education_count,
    normalized.transit_count,
    normalized.pharmacy_count,
    normalized.nearest_healthcare_m,
    normalized.healthcare_norm,
    normalized.education_norm,
    normalized.transit_norm,

    (
      normalized.healthcare_count = 0
      AND normalized.education_count = 0
      AND normalized.transit_count = 0
      AND normalized.pharmacy_count = 0
    ) AS data_gap_flag,

    ROUND(
      COALESCE(normalized.healthcare_norm, 0) * 0.40
      + COALESCE(normalized.education_norm, 0) * 0.35
      + COALESCE(normalized.transit_norm, 0) * 0.25,
      3
    ) AS livability_score,

    ROUND(
      COALESCE(normalized.healthcare_norm, 0) / 3
      + COALESCE(normalized.education_norm, 0) / 3
      + COALESCE(normalized.transit_norm, 0) / 3,
      3
    ) AS equal_weight_score,

    ROUND(
      COALESCE(normalized.healthcare_norm, 0) * 0.25
      + COALESCE(normalized.education_norm, 0) * 0.25
      + COALESCE(normalized.transit_norm, 0) * 0.50,
      3
    ) AS commuter_score

  FROM normalized
)

SELECT
  scored.osm_id,
  scored.town_name,
  scored.place_type,
  scored.town_centroid,
  scored.healthcare_count,
  scored.education_count,
  scored.transit_count,
  scored.pharmacy_count,
  scored.nearest_healthcare_m,
  scored.healthcare_norm,
  scored.education_norm,
  scored.transit_norm,
  scored.data_gap_flag,
  scored.livability_score,
  scored.equal_weight_score,
  scored.commuter_score,

  RANK() OVER (
    ORDER BY scored.livability_score DESC
  ) AS rank,

  RANK() OVER (
    ORDER BY scored.equal_weight_score DESC
  ) AS equal_weight_rank,

  RANK() OVER (
    ORDER BY scored.commuter_score DESC
  ) AS commuter_rank

FROM scored;