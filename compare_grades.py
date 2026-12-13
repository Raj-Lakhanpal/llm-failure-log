import csv

from grade_instructions import count_sentences, followed_instructions

GRADED_FILE = "results/run_001_graded.csv"

with open(GRADED_FILE, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

agree = 0
disagreements = []

for row in rows:
    hand_grade = row["followed_instructions"].strip().lower() == "yes"
    code_grade = followed_instructions(row["answer"])

    if hand_grade == code_grade:
        agree += 1
    else:
        disagreements.append(row)

print(f"Agreement: {agree}/{len(rows)} ({agree / len(rows):.0%})")

for row in disagreements:
    print()
    print(f"Question {row['question_id']} ({row['model']})")
    print(f"  Hand grade: {row['followed_instructions']}")
    print(f"  Sentences counted: {count_sentences(row['answer'])}")
    print(f"  Answer: {row['answer']}")