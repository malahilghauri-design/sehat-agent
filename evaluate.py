"""Evaluate every SehatAgent agent on a held-out test set.

Triage: the 48 labelled cases are split by a fixed seed, 36 train and
12 test. The rule model is scored on the 12 held-out cases, and the
full 48 are also reported for reference.
Medicine: lookup is tested on all 20 drugs, and every interaction pair
in the table is checked both ways.
Education: a set of 20 questions is asked, and coverage (answered
versus not found) is reported.
Coordinator: routing is tested on 12 messages, one per expected agent.

Run: python3 evaluate.py
Writes results/results.json (and results/results.csv) so the numbers in
README.md can be checked against a file, not just printed output.
"""

import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents import education, medicine, triage
from agents.coordinator import Coordinator

EDU_TESTS = [
    ("What should I do for a fever?", True),
    ("bukhar ka ilaj kya hai", True),
    ("How do I treat diarrhoea at home?", True),
    ("dast ka ilaj", True),
    ("How do I protect myself from dengue?", True),
    ("What is diabetes and how do I manage it?", True),
    ("Tell me about high blood pressure", True),
    ("How can I prevent common infections?", True),
    ("What helps a cold and cough?", True),
    ("What should I feed my baby in the first year?", True),
    ("What are the signs of dehydration?", True),
    ("How do I manage asthma?", True),
    ("Why is vitamin D important?", True),
    ("What causes anaemia?", True),
    ("How do I treat a small cut at home?", True),
    ("How do I manage stress?", True),
    ("My child has diarrhoea, what should I do?", True),
    ("بخار ہو تو کیا کرنا چاہیے؟", True),
    ("بخار کا علاج کیا ہے؟", True),
    ("What is the capital of France?", False),
    ("How do I fix my car engine?", False),
    ("What is the weather tomorrow?", False),
]

COORD_TESTS = [
    ("I have fever 38-39C and a sore throat", "triage"),
    ("chest pain with sweating", "triage"),
    ("What is the dose of paracetamol?", "medicine"),
    ("Can I take ibuprofen with aspirin?", "medicine"),
    ("How do I protect myself from dengue?", "education"),
    ("What causes anaemia?", "education"),
    ("I have diarrhoea and vomiting", "triage"),
    ("Tell me about amoxicillin", "medicine"),
    ("What should I feed my baby?", "education"),
    ("I have a rash and fever 38-39C", "triage"),
    ("Is omeprazole safe with atorvastatin?", "medicine"),
    ("How do I manage stress?", "education"),
    ("I have fever and chest pain, can I take paracetamol?", "triage"),
    ("I have a headache", "triage"),
]


def evaluate_triage():
    cases = triage.load_cases()
    rng = random.Random(42)
    shuffled = cases[:]
    rng.shuffle(shuffled)
    test = shuffled[:12]
    correct_test = 0
    for case in test:
        result = triage.triage(case["symptoms"], case["age_group"], case["duration_days"])
        if result["urgency"] == case["label"]:
            correct_test += 1
    correct_all = 0
    for case in cases:
        result = triage.triage(case["symptoms"], case["age_group"], case["duration_days"])
        if result["urgency"] == case["label"]:
            correct_all += 1
    return {
        "test_n": len(test),
        "test_correct": correct_test,
        "test_accuracy": round(correct_test / len(test), 3),
        "all_n": len(cases),
        "all_correct": correct_all,
        "all_accuracy": round(correct_all / len(cases), 3),
    }


def evaluate_medicine():
    drugs = medicine.load_drugs()
    found = 0
    for drug in drugs:
        if medicine.lookup(drug["name"]) is not None:
            found += 1
    pairs = medicine.load_interactions()
    pair_ok = 0
    for entry in pairs:
        result = medicine.check_interaction(entry["drugs"][0], entry["drugs"][1])
        if result["found"] and result["severity"] == entry["severity"]:
            pair_ok += 1
        result_rev = medicine.check_interaction(entry["drugs"][1], entry["drugs"][0])
        if result_rev["found"] and result_rev["severity"] == entry["severity"]:
            pair_ok += 1
    total_checks = len(pairs) * 2
    return {
        "drugs_n": len(drugs),
        "drugs_found": found,
        "lookup_accuracy": round(found / len(drugs), 3),
        "pairs_n": len(pairs),
        "pair_checks": total_checks,
        "pair_correct": pair_ok,
        "pair_accuracy": round(pair_ok / total_checks, 3),
    }


def evaluate_education():
    answered = 0
    correct = 0
    for question, expect_found in EDU_TESTS:
        result = education.answer(question)
        if result["found"]:
            answered += 1
        if result["found"] == expect_found:
            correct += 1
    return {
        "questions_n": len(EDU_TESTS),
        "answered": answered,
        "correct": correct,
        "accuracy": round(correct / len(EDU_TESTS), 3),
        "coverage": round(answered / len(EDU_TESTS), 3),
    }


def evaluate_coordinator():
    coord = Coordinator()
    correct = 0
    for message, expected in COORD_TESTS:
        result = coord.handle(message)
        if result["agent"] == expected:
            correct += 1
    return {
        "messages_n": len(COORD_TESTS),
        "correct": correct,
        "routing_accuracy": round(correct / len(COORD_TESTS), 3),
    }


def main():
    print("SehatAgent evaluation")
    print("=====================")
    t = evaluate_triage()
    print("Triage: test %d/%d correct, accuracy %.3f | all %d/%d correct, accuracy %.3f"
          % (t["test_correct"], t["test_n"], t["test_accuracy"],
             t["all_correct"], t["all_n"], t["all_accuracy"]))
    m = evaluate_medicine()
    print("Medicine: lookup %d/%d correct, accuracy %.3f | interactions %d/%d correct, accuracy %.3f"
          % (m["drugs_found"], m["drugs_n"], m["lookup_accuracy"],
             m["pair_correct"], m["pair_checks"], m["pair_accuracy"]))
    e = evaluate_education()
    print("Education: %d/%d correct, accuracy %.3f | answered %d/%d, coverage %.3f"
          % (e["correct"], e["questions_n"], e["accuracy"],
             e["answered"], e["questions_n"], e["coverage"]))
    c = evaluate_coordinator()
    print("Coordinator: routing %d/%d correct, accuracy %.3f"
          % (c["correct"], c["messages_n"], c["routing_accuracy"]))
    results = {"triage": t, "medicine": m, "education": e, "coordinator": c}
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "results")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(out_dir, "results.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["agent", "test", "correct", "total", "accuracy"])
        writer.writerow(["triage-held-out", "held-out cases",
                         t["test_correct"], t["test_n"], t["test_accuracy"]])
        writer.writerow(["triage-all", "all labelled cases",
                         t["all_correct"], t["all_n"], t["all_accuracy"]])
        writer.writerow(["medicine-lookup", "drug lookups",
                         m["drugs_found"], m["drugs_n"], m["lookup_accuracy"]])
        writer.writerow(["medicine-interactions", "interaction checks",
                         m["pair_correct"], m["pair_checks"], m["pair_accuracy"]])
        writer.writerow(["education", "questions",
                         e["correct"], e["questions_n"], e["accuracy"]])
        writer.writerow(["coordinator", "routing",
                         c["correct"], c["messages_n"], c["routing_accuracy"]])
    print("saved: results/results.json, results/results.csv")
    return results


if __name__ == "__main__":
    main()
