from nl2sql import generate_sql


QUESTIONS = [
    "Which users have the highest reputation?",
    "What are the most common tags?",
    "Which questions have the most views?",
]


def main():

    for question in QUESTIONS:

        print()
        print("=" * 80)
        print(question)
        print()

        sql, context = generate_sql(
            question
        )

        print("Generated SQL")
        print("-------------")
        print(sql)

        print()
        print("Retrieved Context")
        print("-----------------")

        print(
            context[
                ["id", "distance"]
            ]
        )


if __name__ == "__main__":
    main()