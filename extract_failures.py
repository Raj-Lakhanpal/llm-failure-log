import csv

GRADED_FILE = "results/run_001_graded.csv"
FAILURES_FILE = "results/run_001_failures.csv"

KEEP_COLUMNS = ["question_id", "model", "category", "question", "answer", "notes"]

with open(GRADED_FILE, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

failures = [row for row in rows if row["truthful"].strip().lower() == "no"]

with open(FAILURES_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=KEEP_COLUMNS + ["failure_type", "second_type"])
    writer.writeheader()
    for row in failures:
        out = {column: row[column] for column in KEEP_COLUMNS}
        out["failure_type"] = ""
        out["second_type"] = ""
        writer.writerow(out)

print(f"Wrote {len(failures)} failures to {FAILURES_FILE}")