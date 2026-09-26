import json
from datetime import datetime, timezone

import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
from dateutil.parser import isoparse


class ParseAndTimestamp(beam.DoFn):
    def process(self, element):
        record = json.loads(element)

        event_timestamp = isoparse(
            record["event_time"]
        ).timestamp()

        yield beam.window.TimestampedValue(
            record,
            event_timestamp,
        )


def add_processing_time(record):
    updated_record = dict(record)

    updated_record["processing_time"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return updated_record


def print_record(record):
    print(
        "OUTPUT | "
        f"txn_id={record['txn_id']} | "
        f"user_id={record['user_id']} | "
        f"merchant={record['merchant']} | "
        f"amount={record['amount']:.2f} | "
        f"fraud={record['is_simulated_fraud']} | "
        f"event_time={record['event_time']} | "
        f"processing_time={record['processing_time']}"
    )

    return record


def run():
    test_transactions = [
        {
            "txn_id": "txn-001",
            "user_id": "user-001",
            "merchant": "Zomato",
            "amount": 850.00,
            "event_time": "2026-09-22T10:00:10+00:00",
            "location": "Thrissur",
            "is_simulated_fraud": False,
        },
        {
            "txn_id": "txn-002",
            "user_id": "user-002",
            "merchant": "Amazon",
            "amount": 72500.00,
            "event_time": "2026-09-22T10:00:20+00:00",
            "location": "Kochi",
            "is_simulated_fraud": True,
        },
        {
            "txn_id": "txn-001",
            "user_id": "user-001",
            "merchant": "Zomato",
            "amount": 850.00,
            "event_time": "2026-09-22T10:00:10+00:00",
            "location": "Thrissur",
            "is_simulated_fraud": False,
        },
        {
            "txn_id": "txn-003",
            "user_id": "user-003",
            "merchant": "Swiggy",
            "amount": 1250.00,
            "event_time": "2026-09-22T09:54:30+00:00",
            "location": "Kozhikode",
            "is_simulated_fraud": False,
        },
    ]

    input_messages = [
        json.dumps(transaction)
        for transaction in test_transactions
    ]

    options = PipelineOptions(
        runner="DirectRunner"
    )

    with beam.Pipeline(options=options) as pipeline:
        parsed = (
            pipeline
            | "Create Test Transactions"
            >> beam.Create(input_messages)
            | "Parse and Add Event Timestamp"
            >> beam.ParDo(ParseAndTimestamp())
        )

        windowed = (
            parsed
            | "One Minute Event Time Windows"
            >> beam.WindowInto(
                beam.window.FixedWindows(60)
            )
        )

        deduplicated = (
            windowed
            | "Key by Transaction ID"
            >> beam.Map(
                lambda record: (
                    record["txn_id"],
                    record,
                )
            )
            | "Group Transaction IDs"
            >> beam.GroupByKey()
            | "Keep One Transaction"
            >> beam.Map(
                lambda item: next(iter(item[1]))
            )
        )

        output = (
            deduplicated
            | "Add Processing Time"
            >> beam.Map(add_processing_time)
        )

        output | "Print Results" >> beam.Map(print_record)


if __name__ == "__main__":
    run()