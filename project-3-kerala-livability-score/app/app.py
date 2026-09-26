import pandas as pd
import folium
import streamlit as st
from folium.plugins import Fullscreen
from google.cloud import bigquery
from streamlit_folium import st_folium


PROJECT_ID = "finops-observatory"


st.set_page_config(
    page_title="Kerala Livability Score",
    page_icon="🗺️",
    layout="wide",
)


@st.cache_data(ttl=3600)
def load_scores():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    query = """
    SELECT
      town_name,
      place_type,
      healthcare_count,
      education_count,
      transit_count,
      pharmacy_count,
      nearest_healthcare_m,
      data_gap_flag,
      livability_score,
      equal_weight_score,
      commuter_score,
      rank,
      equal_weight_rank,
      commuter_rank,
      latitude,
      longitude
    FROM `finops-observatory.livability.v_town_scores_map`
    """

    return client.query(
        query
    ).to_dataframe()


def apply_profile(df, profile):
    result = df.copy()

    if profile == "Balanced (default)":
        result["selected_score"] = (
            result["livability_score"]
        )

        result["selected_rank"] = (
            result["rank"]
        )

    elif profile == "Equal weight":
        result["selected_score"] = (
            result["equal_weight_score"]
        )

        result["selected_rank"] = (
            result["equal_weight_rank"]
        )

    else:
        result["selected_score"] = (
            result["commuter_score"]
        )

        result["selected_rank"] = (
            result["commuter_rank"]
        )

    return result.sort_values(
        ["selected_rank", "town_name"]
    )


def marker_color(
    score,
    data_gap_flag,
):
    if data_gap_flag:
        return "gray"

    if score > 0.66:
        return "green"

    if score > 0.33:
        return "orange"

    return "red"


def format_distance(value):
    if pd.isna(value):
        return "No mapped healthcare within 3 km"

    return (
        f"{float(value) / 1000:.2f} km"
    )


try:
    scores = load_scores()

except Exception as exc:
    st.error(
        "Unable to load town scores from BigQuery."
    )

    st.exception(exc)
    st.stop()


st.title(
    "Kerala Town Livability Score"
)

st.caption(
    "OpenStreetMap-based accessibility score using mapped "
    "healthcare, education, and transit facilities within "
    "3 km of each town centroid."
)


profile = st.radio(
    "Weighting profile",
    [
        "Balanced (default)",
        "Equal weight",
        "Commuter (transit-heavy)",
    ],
    horizontal=True,
)


profile_explanations = {
    "Balanced (default)":
        "Healthcare 40% · Education 35% · Transit 25%",

    "Equal weight":
        "Healthcare 33.3% · Education 33.3% · Transit 33.3%",

    "Commuter (transit-heavy)":
        "Healthcare 25% · Education 25% · Transit 50%",
}


st.info(
    profile_explanations[profile]
)


view_df = apply_profile(
    scores,
    profile,
)


metric_col1, metric_col2, metric_col3, metric_col4 = (
    st.columns(4)
)


metric_col1.metric(
    "Towns",
    f"{len(view_df):,}",
)


metric_col2.metric(
    "Potential data gaps",
    f"{int(view_df['data_gap_flag'].sum()):,}",
)


metric_col3.metric(
    "Top score",
    f"{view_df['selected_score'].max():.3f}",
)


metric_col4.metric(
    "Median score",
    f"{view_df['selected_score'].median():.3f}",
)


st.markdown(
    "**Marker colors:** green = higher score, "
    "orange = medium score, red = lower score, "
    "gray = potential OSM data gap."
)


map_df = view_df.dropna(
    subset=[
        "latitude",
        "longitude",
    ]
)


kerala_map = folium.Map(
    location=[
        10.3,
        76.3,
    ],
    zoom_start=8,
    tiles="OpenStreetMap",
)


Fullscreen().add_to(
    kerala_map
)


for _, row in map_df.iterrows():

    popup_html = f"""
    <b>{row['town_name']}</b><br>
    Place type: {row['place_type']}<br>
    Score: {float(row['selected_score']):.3f}<br>
    Rank: {int(row['selected_rank'])}<br>
    Healthcare: {int(row['healthcare_count'])}<br>
    Education: {int(row['education_count'])}<br>
    Transit: {int(row['transit_count'])}<br>
    Pharmacies: {int(row['pharmacy_count'])}<br>
    Nearest healthcare: {format_distance(row['nearest_healthcare_m'])}<br>
    Data gap flag: {bool(row['data_gap_flag'])}
    """

    folium.CircleMarker(
        location=[
            float(row["latitude"]),
            float(row["longitude"]),
        ],

        radius=6,

        color=marker_color(
            float(
                row["selected_score"]
            ),
            bool(
                row["data_gap_flag"]
            ),
        ),

        fill=True,
        fill_opacity=0.8,
        weight=1,

        tooltip=(
            f"{row['town_name']} · "
            f"{float(row['selected_score']):.3f}"
        ),

        popup=folium.Popup(
            popup_html,
            max_width=320,
        ),
    ).add_to(
        kerala_map
    )


st_folium(
    kerala_map,
    width=None,
    height=620,
    returned_objects=[],
)


st.subheader(
    "Town Rankings"
)


ranking_table = view_df[
    [
        "selected_rank",
        "town_name",
        "place_type",
        "selected_score",
        "healthcare_count",
        "education_count",
        "transit_count",
        "pharmacy_count",
        "data_gap_flag",
    ]
].rename(
    columns={
        "selected_rank": "Rank",
        "town_name": "Town",
        "place_type": "Place type",
        "selected_score": "Score",
        "healthcare_count": "Healthcare",
        "education_count": "Education",
        "transit_count": "Transit",
        "pharmacy_count": "Pharmacies",
        "data_gap_flag": "Potential data gap",
    }
)


st.dataframe(
    ranking_table,
    use_container_width=True,
    hide_index=True,
)


st.caption(
    "This is an accessibility-based model, not an absolute "
    "measure of quality of life. OpenStreetMap coverage can "
    "vary by location, and zero mapped amenities may indicate "
    "a data gap."
)