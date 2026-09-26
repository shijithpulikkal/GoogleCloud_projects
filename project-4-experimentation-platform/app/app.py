import os
import sys

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT
    )
import pandas as pd
import streamlit as st
from google.cloud import bigquery

from analysis.srm_check import check_srm
from analysis.cuped import (
    apply_cuped,
    variance_reduction_pct,
)
from analysis.stats_test import (
    run_ttest,
    required_sample_size,
)


PROJECT_ID = "finops-observatory"

st.set_page_config(
    page_title="Experimentation Platform",
    layout="wide",
)


@st.cache_data(ttl=3600)
def load_data():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    query = """
    SELECT *
    FROM `finops-observatory.experiments.raw_experiment_data`
    """

    return client.query(
        query
    ).to_dataframe()


df = load_data()

scenario = st.selectbox(
    "Scenario",
    [
        "clean_5pct_lift",
        "no_effect_null",
        "small_2pct_lift_underpowered",
        "srm_bug",
    ],
)

scenario_df = df[
    df["scenario"] == scenario
].copy()

st.header(
    f"Scenario: {scenario}"
)

true_lift = (
    scenario_df["true_lift_pct"]
    .iloc[0]
)

st.metric(
    "Ground Truth Lift",
    f"{true_lift * 100:.1f}%"
)

# SRM

st.subheader("1. SRM Check")

srm_result = check_srm(
    scenario_df
)

st.json(
    srm_result
)

if srm_result["srm_detected"]:
    st.error(
        "SRM detected. "
        "Experiment results should not be trusted."
    )

# CUPED

st.subheader(
    "2. CUPED Variance Reduction"
)

cuped_df, theta = apply_cuped(
    scenario_df
)

variance_reduction = (
    variance_reduction_pct(
        cuped_df
    )
)

col1, col2 = st.columns(2)

col1.metric(
    "Theta",
    round(theta, 4)
)

col2.metric(
    "Variance Reduction %",
    variance_reduction
)

# Statistical Test

st.subheader(
    "3. Statistical Test"
)

test_result = run_ttest(
    cuped_df
)

st.json(
    test_result
)

# Power

st.subheader(
    "4. Power Analysis"
)

needed_n = required_sample_size(
    effect_size=0.10
)

st.metric(
    "Required Sample Size",
    needed_n
)

st.metric(
    "Actual Users",
    len(scenario_df)
)

if len(scenario_df) < needed_n:
    st.warning(
        "This experiment may be underpowered."
    )

st.subheader(
    "Preview"
)

st.dataframe(
    scenario_df.head(50),
    use_container_width=True,
)