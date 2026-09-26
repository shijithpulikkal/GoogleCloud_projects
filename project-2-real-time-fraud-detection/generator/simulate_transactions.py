import json
import random
import time
import uuid
from datetime import datetime, timedelta, timezone

from faker import Faker
from google.cloud import pubsub_v1


PROJECT_ID = "finops-observatory"
TOPIC_ID = "transactions-raw"

fake = Faker("en_IN")

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)


MERCHANTS = [
    "Zomato",
    "Swiggy",
    "Amazon",
    "Flipkart",
    "IRCTC",
    "BigBasket",
    "PVR",
]

USERS = [
    str(uuid.uuid4())[:8]
    for _ in range(500)
]


def make_txn(late=False, fraud=False):
    event_time = datetime.now(timezone.utc)

    if late:
        event_time -= timedelta(
            minutes=random.randint(2, 10)
        )

    if fraud:
        amount = round(
            random.uniform(50000, 100000),
            2
        )
    else:
        amount = round(
            random.uniform(50, 5000),
            2
        )

    return {
        "txn_id": str(uuid.uuid4()),
        "user_id": random.choice(USERS),
        "merchant": random.choice(MERCHANTS),
        "amount": amount,
        "event_time": event_time.isoformat(),
        "location": fake.city(),
        "is_simulated_fraud": fraud,
    }


def main():
    print("Starting transaction simulator...")
    print(f"Publishing to: {topic_path}")
    print("Press Ctrl+C to stop.")
    print()

    published_count = 0
    fraud_count = 0
    late_count = 0
    duplicate_count = 0

    try:
        while True:
            is_late = random.random() < 0.05
            is_fraud = random.random() < 0.02

            txn = make_txn(
                late=is_late,
                fraud=is_fraud
            )

            data = json.dumps(txn).encode("utf-8")

            publisher.publish(
                topic_path,
                data
            )

            published_count += 1

            if is_fraud:
                fraud_count += 1

            if is_late:
                late_count += 1

            # Deliberately generate occasional duplicate messages.
            if random.random() < 0.001:
                publisher.publish(
                    topic_path,
                    data
                )

                duplicate_count += 1

            print(
                f"Published {published_count} | "
                f"txn_id={txn['txn_id'][:8]} | "
                f"amount={txn['amount']:.2f} | "
                f"fraud={is_fraud} | "
                f"late={is_late}"
            )

            time.sleep(
                random.uniform(0.05, 0.3)
            )

    except KeyboardInterrupt:
        print()
        print("Transaction simulator stopped.")
        print()
        print("Session summary:")
        print(f"Transactions: {published_count}")
        print(f"Simulated fraud: {fraud_count}")
        print(f"Late events: {late_count}")
        print(f"Duplicate injections: {duplicate_count}")


if __name__ == "__main__":
    main()