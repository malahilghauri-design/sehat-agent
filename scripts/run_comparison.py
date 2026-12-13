"""Compare triage methods on the same 48 labelled cases.

The cases in data/triage_cases.json are authored test cases, not
patient records. Conditions:
  B0 majority class of the 48 cases, same answer every time
  B1 score thresholds only: symptom weights plus duration and age
     points, urgent at 8, doctor soon at 5, no special rules
  P1 shipped rule set in agents/triage.py
  P2 shipped rule set with duration and age inputs removed
     (adult, 0 days for every case), an ablation

Also reports the seed 42 held-out split of 12 cases used by
evaluate.py. Writes results/comparison.json and
results/comparison.png. Run: python3 scripts/run_comparison.py
"""
import json
import os
import random
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from agents import triage as triage_mod  # noqa: E402


def score_only(case):
    score = 0
    for symptom in case["symptoms"]:
        s = symptom.strip().lower()
        if s in triage_mod.RED_FLAGS:
            score += 10
        elif s in triage_mod.SYMPTOM_WEIGHTS:
            score += triage_mod.SYMPTOM_WEIGHTS[s]
    if case["duration_days"] >= 7:
        score += 2
    if case["age_group"] in ("child", "elderly"):
        score += 1
    if score >= 8:
        return 2
    if score >= 5:
        return 1
    return 0


def accuracy(cases, predict):
    correct = sum(1 for c in cases if predict(c) == c["label"])
    return correct, round(correct / len(cases), 4)


def main():
    cases = triage_mod.load_cases()
    shuffled = cases[:]
    random.Random(42).shuffle(shuffled)
    held_out = shuffled[:12]
    majority = Counter(c["label"] for c in cases).most_common(1)[0][0]
    methods = [
        ("B0 majority class", lambda c: majority),
        ("B1 score thresholds only", score_only),
        ("P1 shipped rule set",
         lambda c: triage_mod.triage(c["symptoms"], c["age_group"],
                                     c["duration_days"])["urgency"]),
        ("P2 shipped rules, no duration or age input",
         lambda c: triage_mod.triage(c["symptoms"], "adult", 0)["urgency"]),
    ]
    rows = []
    for name, predict in methods:
        correct, acc = accuracy(cases, predict)
        h_correct, h_acc = accuracy(held_out, predict)
        rows.append({"condition": name, "correct": correct,
                     "total": len(cases), "accuracy": acc,
                     "held_out_correct": h_correct,
                     "held_out_total": len(held_out),
                     "held_out_accuracy": h_acc})
    result = {"cases": len(cases), "held_out_cases": len(held_out),
              "seed": 42, "case_type": "authored labelled test cases, "
              "not patient records", "conditions": rows}
    with open(os.path.join(ROOT, "results", "comparison.json"), "w",
              encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    labels = [r["condition"].split(" ", 1)[0] for r in rows]
    x = range(len(rows))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([i - 0.2 for i in x], [r["accuracy"] for r in rows],
           width=0.4, label="All 48 cases")
    ax.bar([i + 0.2 for i in x], [r["held_out_accuracy"] for r in rows],
           width=0.4, label="Held-out 12 cases, seed 42")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.05); ax.set_ylabel("Accuracy")
    ax.set_title("SehatAgent triage comparison, authored cases")
    ax.legend(fontsize=8); fig.tight_layout()
    fig.savefig(os.path.join(ROOT, "results", "comparison.png"), dpi=150)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
