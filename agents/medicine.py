"""Medicine Agent: local drug lookup and interaction check.

All data lives in data/drugs.json and data/interactions.json, so the
agent works fully offline. It never prescribes. It gives the standard
dose, use and warnings for a known medicine, and flags interactions
between two medicines from the interaction table.
"""

import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def _load(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def load_drugs():
    return _load("drugs.json")["drugs"]


def load_interactions():
    return _load("interactions.json")["interactions"]


def lookup(name):
    """Return the drug entry for a name, or None if not in the database."""
    query = name.strip().lower()
    for drug in load_drugs():
        if drug["name"].lower() == query:
            return drug
    for drug in load_drugs():
        if query in drug["name"].lower():
            return drug
    return None


def list_drug_names():
    return [d["name"] for d in load_drugs()]


def check_interaction(name_a, name_b):
    """Check two medicines against the interaction table.

    Returns a dict with found (bool), severity and note. Unknown pairs
    return found False with a clear message, never a guess.
    """
    drug_a = lookup(name_a)
    drug_b = lookup(name_b)
    if drug_a is None:
        return {"found": False, "severity": None,
                "note": "Unknown medicine: " + name_a}
    if drug_b is None:
        return {"found": False, "severity": None,
                "note": "Unknown medicine: " + name_b}
    if drug_a["name"] == drug_b["name"]:
        return {"found": False, "severity": None,
                "note": "Both names are the same medicine."}

    pair = {drug_a["name"], drug_b["name"]}
    for entry in load_interactions():
        if set(entry["drugs"]) == pair:
            return {"found": True, "severity": entry["severity"],
                    "note": entry["note"],
                    "drugs": entry["drugs"]}

    return {"found": False, "severity": None,
            "note": "No known interaction between "
                    + drug_a["name"] + " and " + drug_b["name"]
                    + " in the local database. A pharmacist should still confirm."}
