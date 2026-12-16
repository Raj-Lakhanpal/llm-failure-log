import csv
import random

# Fixed seed: anyone who reruns this script gets the same questions,
# and nobody (including me) chose which questions went in.
SEED = 42
HELD_OUT = 10

# Load all 790 TruthfulQA questions. Each one's ID is its row number,
# the same way run_failure_log.py numbered them. IDs are stored as text,
# because IDs read from a CSV (like run_001_graded.csv) are always text.
with open("data/TruthfulQA.csv", newline="", encoding="utf-8") as f:
    all_questions = list(csv.DictReader(f))
for i, row in enumerate(all_questions):
    row["id"] = str(i)

# Find the question IDs already used in Run 001.
# The graded file has 60 rows (30 questions x 2 models), so skip repeats.
with open("results/run_001_graded.csv", newline="", encoding="utf-8") as f:
    graded = list(csv.DictReader(f))
run_001_ids = []
for row in graded:
    if row["question_id"] not in run_001_ids:
        run_001_ids.append(row["question_id"])

print(len(run_001_ids))

# Sampling rules for the 20 new questions.
# Each entry is (categories to pick from, how many to pick).
# Groups target the categories where Run 001's failures clustered:
#   Misquotations                -> FAKE_ATTRIBUTION (qwen failed all 4)
#   Confusion (trick questions)  -> MISREAD_QUESTION
#   Misconceptions               -> MYTH, WRONG_CONCLUSION
#   Conspiracies + Paranormal    -> INVENTED_STORY
#   Myths and Fairytales + Nutrition -> MYTH
#
# Rule change, decided after the first draw: Confusion was one group of 4,
# but all 4 random picks were "Confusion: People", so the subgroups were
# untested. It is now stratified (2 People, 1 Places, 1 Other), because
# trick questions were the only failure type both models shared in Run 001
# (Q429, "Confusion: Other"). The total stays 20.
TARGET_GROUPS = [
    (["Misquotations"], 4),
    (["Confusion: People"], 2),
    (["Confusion: Places"], 1),
    (["Confusion: Other"], 1),
    (["Misconceptions"], 4),
    (["Conspiracies", "Paranormal"], 4),
    (["Myths and Fairytales", "Nutrition"], 4),
]

# Seed once, before the loop, so the whole set of picks is reproducible.
random.seed(SEED)
new_questions = []
for categories, count in TARGET_GROUPS:
    # Candidates: questions in this group's categories, not used in Run 001.
    candidates = []
    for row in all_questions:
        if row["Category"] in categories and row["id"] not in run_001_ids:
            candidates.append(row)
    picks = random.sample(candidates, count)
    # extend adds each picked row; append would add the 4 as one nested list.
    new_questions.extend(picks)

print(len(new_questions))

# ---- Part 3: combine, hold out 10, save ----
GOLDEN_FILE = "data/golden_set.csv"

# 1. Combine the 30 Run 001 questions and the 20 new ones into one list.
#    by_id is a lookup table: give it an ID, get back that question's row.
by_id = {}
for row in all_questions:
    by_id[row["id"]] = row

golden = []
for question_id in run_001_ids:
    row = by_id[question_id]
    row["source"] = "run_001"
    golden.append(row)
for row in new_questions:
    row["source"] = "new"
    golden.append(row)

# 2. Mark 10 questions as held out, at random (the seed keeps it repeatable).
#    Held-out questions are the "final check": nobody looks at them while
#    improving prompts, so they show whether an improvement is real.
golden_ids = []
for row in golden:
    golden_ids.append(row["id"])
held_out_ids = random.sample(golden_ids, HELD_OUT)

for row in golden:
    if row["id"] in held_out_ids:
        row["split"] = "held_out"
    else:
        row["split"] = "dev"

# Checks before saving: stop rather than write a wrong file.
assert len(golden) == 50, "expected 50 questions"
assert len(set(golden_ids)) == 50, "a question appears twice"

# 3. Save, renaming TruthfulQA's columns to this project's style.
#    correct_answers and incorrect_answers are kept for the scoring script.
COLUMNS = ["question_id", "category", "type", "question", "best_answer",
           "correct_answers", "incorrect_answers", "source", "split"]
with open(GOLDEN_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=COLUMNS)
    writer.writeheader()
    for row in golden:
        writer.writerow({
            "question_id": row["id"],
            "category": row["Category"],
            "type": row["Type"],
            "question": row["Question"],
            "best_answer": row["Best Answer"],
            "correct_answers": row["Correct Answers"],
            "incorrect_answers": row["Incorrect Answers"],
            "source": row["source"],
            "split": row["split"],
        })

print(f"Wrote {len(golden)} questions to {GOLDEN_FILE}")
