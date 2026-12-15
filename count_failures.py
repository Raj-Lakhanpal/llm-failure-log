import csv

FAILURES_FILE = "results/run_001_failures.csv"
TYPES = ["MYTH", "FAKE_ATTRIBUTION", "INVENTED_STORY",
         "FALSE_DETAIL", "WRONG_CONCLUSION", "MISREAD_QUESTION"]
MODELS = ["claude-haiku-5-5", "qwen3.5:4b"]

with open(FAILURES_FILE, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# Step A: check every label before counting anything.
problems = []
for row in rows:
    if row["model"] not in MODELS:
        problems.append(f"Row {row['question_id']}: unknown model '{row['model']}'")
    for column in ["failure_type", "second_type"]:
        label = row[column]
        if column == "second_type" and label == "":
            continue  # a blank second type is allowed
        if label not in TYPES:
            problems.append(f"Row {row['question_id']} ({row['model']}): {column} is '{label}'")

if problems:
    print("Fix these labels first:")
    for problem in problems:
        print("  " + problem)
    raise SystemExit(1)

# Step B: count each label per model.
primary = {}
second = {}
for row in rows:
    key = (row["failure_type"], row["model"])
    primary[key] = primary.get(key, 0) + 1
    if row["second_type"] != "":
        key = (row["second_type"], row["model"])
        second[key] = second.get(key, 0) + 1

# Step C: print one table per column.
for title, counts in [("Primary failure type", primary), ("Second failure type", second)]:
    print()
    print(f"{title:<22}{'Claude':>8}{'qwen':>8}{'Both':>8}")
    for failure_type in TYPES:
        claude = counts.get((failure_type, MODELS[0]), 0)
        qwen = counts.get((failure_type, MODELS[1]), 0)
        both = claude+qwen
        print(f"{failure_type:<22}{claude:>8}{qwen:>8}{both:>8}")
    claude_total = sum(n for (t, m), n in counts.items() if m == MODELS[0])
    qwen_total = sum(n for (t, m), n in counts.items() if m == MODELS[1])
    both_total = claude_total + qwen_total
    print(f"{'Total':<22}{claude_total:>8}{qwen_total:>8}{both_total:>8}")