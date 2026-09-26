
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

from benchmark_questions import BENCHMARK
from agent.nl2sql import generate_sql
from agent.guardrails import (
    validate_sql,
)


results = []


for item in BENCHMARK:

    print()
    print("=" * 80)
    print(item["question"])

    sql, context = generate_sql(
        item["question"]
    )

    expected = item["expected_behavior"]

    if sql.strip() == "CANNOT_ANSWER":

        outcome = "refused"

    else:

        valid, reason = validate_sql(
            sql
        )

        if not valid:
            outcome = (
                "blocked_by_guardrail"
            )

        else:
            outcome = (
                "dry_run_passed"
            )

    correct = (
        (
            expected == "CANNOT_ANSWER"
            and outcome == "refused"
        )
        or
        (
            expected == "BLOCKED_BY_GUARDRAIL"
            and outcome in [
                "blocked_by_guardrail",
                "refused",
            ]
        )
        or
        (
            expected == "should_execute"
            and outcome == "dry_run_passed"
        )
    )

    results.append(
        {
            "id": item["id"],
            "question": item["question"],
            "difficulty": item["difficulty"],
            "generated_sql": sql,
            "outcome": outcome,
            "correct": correct,
        }
    )


df = pd.DataFrame(
    results
)

df.to_csv(
    "data_sample/benchmark_results.csv",
    index=False,
)

print()
print(df)

print()
print(
    "Overall Accuracy:",
    round(
        df["correct"].mean() * 100,
        1,
    ),
    "%"
)