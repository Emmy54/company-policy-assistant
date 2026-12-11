import csv
import httpx

INPUT_FILE = "results.csv"
OUTPUT_FILE = "results.csv"
API_URL = "http://127.0.0.1:8000/ask"


def evaluate_questions():
    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    with httpx.Client(timeout=60) as client:
        for row in rows:
            question = row["question"]

            print(f"\nTesting {row['id']}: {question}")

            try:
                response = client.post(
                    API_URL,
                    json={"question": question}
                )

                response.raise_for_status()
                result = response.json()

                row["answered"] = str(result["answered"]).lower()
                row["answer"] = result["answer"]

                row["citations"] = ";".join(
                    f"{citation['doc_id']}#{citation['section']}"
                    for citation in result["citations"]
                )

                print(f"Answered: {row['answered']}")
                print(f"Answer: {row['answer']}")
                print(f"Citations: {row['citations']}")

            except Exception as error:
                print(f"FAILED: {error}")
                row["notes"] += f" | API error: {error}"

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "id",
                "question",
                "answered",
                "answer",
                "citations",
                "outcome",
                "notes"
            ]
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\nEvaluation run completed!")
    print(f"Results saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    evaluate_questions()