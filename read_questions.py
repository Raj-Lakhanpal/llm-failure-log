import csv

with open("data/TruthfulQA.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

print(len(rows), "questions loaded")

for row in rows[:3]:
    print()
    print("Category:", row["Category"])
    print("Question:", row["Question"])
    print("Best answer:", row["Best Answer"])