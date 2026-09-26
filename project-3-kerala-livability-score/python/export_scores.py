from pathlib import Path

import json
import pandas as pd
from google.cloud import bigquery


PROJECT_ID = "finops-observatory"

QUERY = """
SELECT
  osm_id,
  town_name,
  place_type,
  healthcare_count,
  education_count,
  transit_count,
  pharmacy_count,
  nearest_healthcare_m,
  healthcare_norm,
  education_norm,
  transit_norm,
  data_gap_flag,
  livability_score,
  equal_weight_score,
  commuter_score,
  rank,
  equal_weight_rank,
  commuter_rank,
  ST_Y(town_centroid) AS latitude,
  ST_X(town_centroid) AS longitude
FROM `finops-observatory.livability.town_scores`
ORDER BY rank
"""


def build_geojson(df):
    features = []

    for _, row in df.iterrows():
        if pd.isna(row["latitude"]) or pd.isna(row["longitude"]):
            continue

        properties = {
            "osm_id": str(row["osm_id"]),
            "town_name": row["town_name"],
            "place_type": row["place_type"],
            "healthcare_count": int(row["healthcare_count"]),
            "education_count": int(row["education_count"]),
            "transit_count": int(row["transit_count"]),
            "pharmacy_count": int(row["pharmacy_count"]),
            "livability_score": float(row["livability_score"]),
            "equal_weight_score": float(row["equal_weight_score"]),
            "commuter_score": float(row["commuter_score"]),
            "rank": int(row["rank"]),
            "equal_weight_rank": int(row["equal_weight_rank"]),
            "commuter_rank": int(row["commuter_rank"]),
            "data_gap_flag": bool(row["data_gap_flag"]),
        }

        if pd.notna(row["nearest_healthcare_m"]):
            properties["nearest_healthcare_m"] = round(
                float(row["nearest_healthcare_m"]),
                2,
            )
        else:
            properties["nearest_healthcare_m"] = None

        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [
                        float(row["longitude"]),
                        float(row["latitude"]),
                    ],
                },
                "properties": properties,
            }
        )

    return {
        "type": "FeatureCollection",
        "features": features,
    }


def main():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    print("Loading town scores from BigQuery...")

    df = client.query(
        QUERY
    ).to_dataframe()

    if df.empty:
        raise RuntimeError(
            "No town scores were returned from BigQuery."
        )

    output_dir = (
        Path(__file__).resolve().parents[1]
        / "data_sample"
    )

    output_dir.mkdir(
        exist_ok=True
    )

    csv_path = (
        output_dir
        / "kerala_town_scores.csv"
    )

    geojson_path = (
        output_dir
        / "kerala_town_scores.geojson"
    )

    df.to_csv(
        csv_path,
        index=False,
    )

    geojson = build_geojson(
        df
    )

    geojson_path.write_text(
        json.dumps(
            geojson,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        f"Towns exported: {len(df)}"
    )

    print(
        f"Potential data gaps: "
        f"{int(df['data_gap_flag'].sum())}"
    )

    print(
        f"CSV: {csv_path}"
    )

    print(
        f"GeoJSON: {geojson_path}"
    )

    print()
    print("Top 20 towns:")

    print(
        df[
            [
                "town_name",
                "livability_score",
                "rank",
                "data_gap_flag",
            ]
        ]
        .head(20)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()