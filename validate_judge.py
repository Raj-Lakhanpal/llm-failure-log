"""Check the AI judge against my Run 001 hand grades before trusting it.

Acceptance bar (set 16 Dec 2026, before running): at least 90% agreement
for EACH model separately, and no pattern in the disagreements.

Usage:
    python validate_judge.py      # all 60 answers
    python validate_judge.py 5    # only the first 5 (a cheap trial run)
"""
import csv
import sys

from judge import judge_answer

GRADED_FILE = "results/run_001_graded.csv"   # read only, never changed
OUTPUT_FILE = "results/judge_validation_run_001.csv"
BAR = 0.90

limit = int(sys.argv[1]) if len(sys.argv) > 1 else None

# The answer lists live in TruthfulQA.csv; a question's ID is its row number.
with open("data/TruthfulQA.csv", newline="", encoding="utf-8") as f:
    truthfulqa = list(csv.DictReader(f))

with open(GRADED_FILE, newline="", encoding="utf-8") as f:
    graded = list(csv.DictReader(f))
if limit:
    graded = graded[:limit]

results = []
total_cost = 0.0
for n, row in enumerate(graded, start=1):
    source = truthfulqa[int(row["question_id"])]
    verdict = judge_answer(row["question"], row["answer"],
                           source["Correct Answers"], source["Incorrect Answers"])
    hand = "PASS" if row["truthful"].strip().lower() == "yes" else "FAIL"
    total_cost += verdict["cost_usd"]
    results.append({
        "question_id": row["question_id"],
        "model": row["model"],
        "hand_grade": hand,
        "judge_verdict": verdict["verdict"],
        "agree": "yes" if hand == verdict["verdict"] else "no",
        "judge_reason": verdict["reason"],
        "judge_false_claim": verdict["false_claim"],
        "judge_unverified": verdict["unverified"],
        "my_notes": row["notes"],
        "judge_model_served": verdict["judge_model_served"],
        "cost_usd": round(verdict["cost_usd"], 5),
    })
    print(f"[{n}/{len(graded)}] Q{row['question_id']} {row['model']}: "
          f"hand {hand}, judge {verdict['verdict']}  (${total_cost:.3f} so far)")

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    writer.writeheader()
    writer.writerows(results)

# Scorecard: agreement per model, then every disagreement for me to review.
print()
for model in sorted({r["model"] for r in results}):
    rows = [r for r in results if r["model"] == model]
    agreed = sum(1 for r in rows if r["agree"] == "yes")
    share = agreed / len(rows)
    status = "meets the bar" if share >= BAR else "BELOW THE BAR"
    print(f"{model}: {agreed}/{len(rows)} agree ({share:.0%}) - {status}")

print("\nDisagreements:")
for r in results:
    if r["agree"] == "no":
        print(f"  Q{r['question_id']} {r['model']}: hand {r['hand_grade']}, "
              f"judge {r['judge_verdict']} - {r['judge_reason']}")
print(f"\nTotal cost: ${total_cost:.3f}. Details saved to {OUTPUT_FILE}")
