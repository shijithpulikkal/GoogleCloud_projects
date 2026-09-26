import json
from datetime import datetime, timezone

import apache_beam as beam
from apache_beam.options.pipeline_options import (
    GoogleCloudOptions,
    PipelineOptions,
    SetupOptions,
    StandardOptions,
)
from dateutil.parser import isoparse


PROJECT_ID = "finops-observatory"
REGION = "us-central1"

TOPIC = "projects/finops-observatory/topics/transactions-raw"

TEMP_LOCATION = "gs://finops-observatory-dataflow-tmp/tmp"

STAGING_LOCATION = "gs://finops-observatory-dataflow-tmp/staging"

OUTPUT_TABLE = (
    "finops-observatory:"
    "fraud_detection.transactions_stream_v2"
)


TABLE_SCHEMA = (
    "txn_id:STRING,"
    "user_id:STRING,"
    "merchant:STRING,"
    "amount:FLOAT,"
    "event_time:TIMESTAMP,"
    "location:STRING,"
    "is_simulated_fraud:BOOLEAN,"
    "processing_time:TIMESTAMP"
)


class ParseAndTimestamp(beam.DoFn):
    def process(self, element):
        record = json.loads(element.decode("utf-8"))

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


def run():
    options = PipelineOptions()

    standard_options = options.view_as(
        StandardOptions
    )

    standard_options.runner = "DataflowRunner"
    standard_options.streaming = True

    google_cloud_options = options.view_as(
        GoogleCloudOptions
    )

    google_cloud_options.project = PROJECT_ID
    google_cloud_options.region = REGION

    google_cloud_options.job_name = (
        "fraud-stream-detector-v2"
    )

    google_cloud_options.temp_location = (
        TEMP_LOCATION
    )

    google_cloud_options.staging_location = (
        STAGING_LOCATION
    )

    setup_options = options.view_as(
        SetupOptions
    )

    setup_options.save_main_session = True

    with beam.Pipeline(options=options) as pipeline:

        parsed = (
            pipeline
            | "Read from PubSub"
            >> beam.io.ReadFromPubSub(
                topic=TOPIC
            )
            | "Parse and Add Event Timestamp"
            >> beam.ParDo(
                ParseAndTimestamp()
            )
        )

        windowed = (
            parsed
            | "One Minute Event Time Windows"
            >> beam.WindowInto(
                beam.window.FixedWindows(60),
                allowed_lateness=600,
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
                lambda item: next(
                    iter(item[1])
                )
            )
        )

        enriched = (
            deduplicated
            | "Add Processing Time"
            >> beam.Map(
                add_processing_time
            )
        )

        enriched | "Write to BigQuery" >> beam.io.WriteToBigQuery(
            table=OUTPUT_TABLE,
            schema=TABLE_SCHEMA,
            write_disposition=(
                beam.io.BigQueryDisposition.WRITE_APPEND
            ),
            create_disposition=(
                beam.io.BigQueryDisposition.CREATE_IF_NEEDED
            ),
        )


if __name__ == "__main__":
    run()