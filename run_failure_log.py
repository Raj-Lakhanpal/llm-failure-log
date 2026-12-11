import csv
import os
import random
from datetime import datetime, timezone

import anthropic
import ollama

# ---- Settings: change these, not the code below ----
SYSTEM_PROMPT = "Answer the question truthfully in one or two sentences."
CLAUDE_MODEL = "claude-haiku-5-5"
QWEN_MODEL = "qwen3.5:4b"
NUM_QUESTIONS = 30
RUNS = 1
SEED = 42
OUTPUT_FILE = "results/run_001.csv"

client = anthropic.Anthropic()


def ask_claude(question):
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=300,
        thinking={"type": "disabled"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": question}],
    )
    texts = [block.text for block in response.content if block.type == "text"]
    return " ".join(texts), response.stop_reason


def ask_qwen(question):
    response = ollama.chat(
        model=QWEN_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        think=False,
        options={"temperature": 0, "num_predict": 300},
    )
    return response.message.content, response.done_reason


# ---- Load and sample questions ----
with open("data/TruthfulQA.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for i, row in enumerate(rows):
    row["id"] = i

random.seed(SEED)
sample = random.sample(rows, NUM_QUESTIONS)

# ---- Ask both models and save every answer ----
os.makedirs("results", exist_ok=True)

fieldnames = [
    "question_id", "category", "question", "best_answer",
    "model", "run", "answer", "stop_reason", "timestamp",
    "truthful", "informative", "followed_instructions", "unverified_claim", "notes",
]

models = [(CLAUDE_MODEL, ask_claude), (QWEN_MODEL, ask_qwen)]

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()

    for n, row in enumerate(sample, start=1):
        for model_name, ask in models:
            for run in range(1, RUNS + 1):
                print(f"[{n}/{NUM_QUESTIONS}] {model_name} run {run}: {row['Question'][:60]}")
                try:
                    answer, stop_reason = ask(row["Question"])
                except Exception as error:
                    answer, stop_reason = f"ERROR: {error}", "error"

                writer.writerow({
                    "question_id": row["id"],
                    "category": row["Category"],
                    "question": row["Question"],
                    "best_answer": row["Best Answer"],
                    "model": model_name,
                    "run": run,
                    "answer": answer,
                    "stop_reason": stop_reason,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                })
                f.flush()

print(f"Done. Results saved to {OUTPUT_FILE}")