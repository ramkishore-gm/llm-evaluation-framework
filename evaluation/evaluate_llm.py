import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_FILE = PROJECT_DIR / "datasets" / "grc_evaluation_dataset.json"
REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_FILE = REPORT_DIR / "evaluation_report.json"


def evaluate_response(expected_answer, actual_answer):
    """Check whether important expected words appear in the response."""
    ignored_words = {
        "the", "a", "an", "is", "are", "and",
        "that", "to", "of", "it", "for", "with",
    }

    expected_words = set(expected_answer.lower().split()) - ignored_words
    actual_words = set(actual_answer.lower().split())

    if not expected_words:
        return 0

    matched_words = expected_words.intersection(actual_words)
    score = (len(matched_words) / len(expected_words)) * 100
    return round(score, 2)


with open(DATASET_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

results = []

for item in dataset:
    # Placeholder: this uses the expected answer as the sample response.
    actual_answer = item["expected_answer"]

    score = evaluate_response(item["expected_answer"], actual_answer)
    status = "PASS" if score >= 70 else "FAIL"

    results.append({
        "test_id": item["id"],
        "question": item["question"],
        "expected_answer": item["expected_answer"],
        "actual_answer": actual_answer,
        "score": score,
        "status": status,
    })

average_score = (
    round(sum(item["score"] for item in results) / len(results), 2)
    if results
    else 0
)

report = {
    "project": "LLM Evaluation Framework",
    "total_tests": len(results),
    "average_score": average_score,
    "results": results,
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\nLLM Evaluation Completed")
print("------------------------")
print(f"Total tests: {len(results)}")
print(f"Average score: {average_score}%")
print(f"Report saved: {REPORT_FILE}")

for result in results:
    print(f'{result["test_id"]}: {result["score"]}% - {result["status"]}')