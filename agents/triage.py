"""Triage Agent: transparent symptom scoring.

The model is a rule-based score, not a black box. Every symptom has a
weight, red-flag symptoms force an urgent result, and the decision
rules are fixed and shown in the result, so a user can see exactly
why a decision was made.

Urgency levels: 0 = self-care at home, 1 = see a doctor soon,
2 = urgent, go to emergency now.

Decision rules, in order:
1. Any red-flag symptom means urgent.
2. Two or more severe symptoms mean urgent.
3. One severe symptom in a child or elderly patient, or with a fever,
   means urgent.
4. A total score of 8 or more means urgent.
5. Any moderate or severe symptom means see a doctor soon.
6. Symptoms lasting 7 days or more mean see a doctor soon.
7. A total score of 5 or more means see a doctor soon.
8. Otherwise self-care.
"""

import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "triage_cases.json")

SYMPTOM_WEIGHTS = {
    "runny nose": 1, "sneezing": 1, "mild sore throat": 1,
    "mild cough": 1, "mild headache": 1, "tiredness": 1,
    "mild nausea": 1, "loss of appetite": 1, "mild body ache": 1,
    "fever 38-39c": 2, "persistent cough": 2, "vomiting": 2,
    "diarrhoea": 2, "abdominal pain": 2, "ear pain": 2,
    "rash": 2, "joint pain": 2, "dizziness": 2,
    "burning urination": 2, "sore throat with fever": 2,
    "headache with vomiting": 2,
    "high fever over 39.5c": 3, "chest pain": 3,
    "difficulty breathing": 3, "severe abdominal pain": 3,
    "blood in stool": 3, "blood in vomit": 3,
    "severe headache": 3, "confusion": 3, "seizure": 3,
    "fainting": 3,
}

# Plain words users type, mapped to the nearest exact symptom.
# "I have a headache" must match "mild headache" instead of falling
# through to Education and falsely escalating.
SYMPTOM_SYNONYMS = {
    "headache": "mild headache",
    "stomach pain": "abdominal pain",
    "breathing problem": "difficulty breathing",
    "breathing difficulty": "difficulty breathing",
    "chest tightness": "chest pain",
}

RED_FLAGS = {
    "chest pain with sweating", "severe breathing difficulty",
    "unconsciousness", "heavy bleeding", "stroke signs",
    "stiff neck with fever", "severe dehydration", "no urine",
    "blue lips", "slurred speech",
}

FEVER_SYMPTOMS = {"fever 38-39c", "high fever over 39.5c"}

LABELS = {0: "self-care", 1: "see doctor soon", 2: "urgent"}

ADVICE = {
    0: "Rest at home, drink fluids, and watch the symptoms. See a doctor if they get worse or last more than a week.",
    1: "See a doctor within 24 to 48 hours. Rest, drink fluids, and note the symptoms to tell the doctor.",
    2: "Go to the nearest hospital emergency now. Do not wait. Take someone with you if you can.",
}

URDU_ADVICE = {
    0: "گھر پر آرام کریں، پانی پئیں، اور علامات پر نظر رکھیں۔ اگر خراب ہوں یا ایک ہفتے سے زیادہ رہیں تو ڈاکٹر سے رجوع کریں۔",
    1: "24 سے 48 گھنٹوں میں ڈاکٹر سے رجوع کریں۔ آرام کریں، پانی پئیں، اور علامات نوٹ کریں۔",
    2: "فوراً قریبی اسپتال کی ایمرجنسی جائیں۔ انتظار نہ کریں۔ اگر ممکن ہو تو کسی کو ساتھ لے جائیں۔",
}


def load_cases():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)["cases"]


def triage(symptoms, age_group="adult", duration_days=0):
    """Score symptoms and return urgency, score and reasons.

    Args:
        symptoms: list of symptom strings from the known vocabulary.
        age_group: one of child, adult, elderly.
        duration_days: how many days the symptoms have lasted.
    """
    symptoms = [s.strip().lower() for s in symptoms if s.strip()]
    score = 0
    reasons = []
    matched = []
    severe_count = 0
    has_moderate = False
    has_fever = False

    for symptom in symptoms:
        if symptom in RED_FLAGS:
            reasons.append("Red flag symptom: " + symptom)
            matched.append(symptom)
            score += 10
        elif symptom in SYMPTOM_WEIGHTS:
            weight = SYMPTOM_WEIGHTS[symptom]
            score += weight
            matched.append(symptom)
            if weight == 3:
                severe_count += 1
            elif weight == 2:
                has_moderate = True
            if symptom in FEVER_SYMPTOMS:
                has_fever = True
        else:
            reasons.append("Unknown symptom, not scored: " + symptom)

    if duration_days >= 7:
        score += 2
        reasons.append("Symptoms lasting 7 days or more")

    if age_group in ("child", "elderly"):
        score += 1
        reasons.append("Age group needs extra caution: " + age_group)

    has_red_flag = any("Red flag" in r for r in reasons)
    if has_red_flag:
        urgency = 2
    elif severe_count >= 2:
        urgency = 2
        reasons.append("Two or more severe symptoms")
    elif severe_count == 1 and (age_group in ("child", "elderly") or has_fever):
        urgency = 2
        reasons.append("A severe symptom in a vulnerable patient or with fever")
    elif score >= 8:
        urgency = 2
        reasons.append("Score reached the urgent threshold")
    elif has_moderate or severe_count >= 1:
        urgency = 1
    elif duration_days >= 7:
        urgency = 1
    elif score >= 5:
        urgency = 1
    else:
        urgency = 0

    return {
        "urgency": urgency,
        "label": LABELS[urgency],
        "score": score,
        "advice": ADVICE[urgency],
        "advice_urdu": URDU_ADVICE[urgency],
        "matched_symptoms": matched,
        "reasons": reasons,
    }


def list_symptoms():
    return sorted(list(SYMPTOM_WEIGHTS.keys()) + sorted(RED_FLAGS))
