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


import streamlit as st

from agent.nl2sql import generate_sql
from agent.guardrails import (
    validate_sql,
)
from google.cloud import bigquery


st.set_page_config(
    page_title="NL-to-SQL Agent",
    layout="wide",
)

st.title(
    "NL-to-SQL Agent (Stack Overflow)"
)

st.caption(
    "Benchmark accuracy: 66.7% "
    "(see README for evaluation details)."
)

client = bigquery.Client()

question = st.text_input(
    "Ask a question"
)

if question:

    sql, context = generate_sql(
        question
    )

    st.subheader(
        "Generated SQL"
    )

    st.code(
        sql,
        language="sql",
    )

    st.subheader(
        "Retrieved Schema Context"
    )

    st.dataframe(
        context,
        use_container_width=True,
    )

    if sql.strip() != "CANNOT_ANSWER":

        valid, reason = validate_sql(
            sql
        )

        if valid:
            st.success(reason)

        else:
            st.error(reason)

    else:
        st.warning(
            "CANNOT_ANSWER"
        )