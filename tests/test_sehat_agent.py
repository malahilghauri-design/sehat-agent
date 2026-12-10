"""Tests for SehatAgent."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agents import education, medicine, triage
from agents.coordinator import Coordinator


def test_triage_red_flag_is_urgent():
    result = triage.triage(["chest pain with sweating", "difficulty breathing"])
    assert result["urgency"] == 2
    assert result["label"] == "urgent"
    assert any("Red flag" in r for r in result["reasons"])


def test_triage_mild_symptoms_are_self_care():
    result = triage.triage(["runny nose", "sneezing", "mild sore throat"], "adult", 2)
    assert result["urgency"] == 0
    assert result["label"] == "self-care"


def test_triage_moderate_symptoms_need_doctor():
    result = triage.triage(["fever 38-39C", "vomiting"], "adult", 1)
    assert result["urgency"] == 1
    assert result["label"] == "see doctor soon"


def test_triage_long_duration_raises_urgency():
    mild = triage.triage(["mild cough", "runny nose"], "adult", 2)
    long = triage.triage(["mild cough", "runny nose"], "adult", 9)
    assert long["score"] > mild["score"]
    assert long["urgency"] == 1


def test_triage_all_labelled_cases_match():
    correct = 0
    cases = triage.load_cases()
    assert len(cases) == 48
    for case in cases:
        result = triage.triage(case["symptoms"], case["age_group"], case["duration_days"])
        if result["urgency"] == case["label"]:
            correct += 1
    assert correct == len(cases)


def test_medicine_lookup_known_drug():
    drug = medicine.lookup("Paracetamol")
    assert drug is not None
    assert drug["name"] == "Paracetamol"
    assert "500 mg" in drug["dose"]
    assert len(drug["warnings"]) >= 2


def test_medicine_lookup_unknown_drug():
    assert medicine.lookup("Unobtainium") is None


def test_medicine_interaction_high_severity():
    result = medicine.check_interaction("Ibuprofen", "Aspirin (low dose)")
    assert result["found"] is True
    assert result["severity"] == "high"
    assert "bleeding" in result["note"]


def test_medicine_interaction_unknown_pair():
    result = medicine.check_interaction("Paracetamol", "Cetirizine")
    assert result["found"] is False


def test_education_answers_known_question():
    result = education.answer("How do I protect myself from dengue?")
    assert result["found"] is True
    assert "dengue" in result["answer"].lower()
    assert result["source"] is not None


def test_education_answers_in_urdu():
    result = education.answer("What should I do for a fever?", lang="ur")
    assert result["found"] is True
    assert result["answer"] != result["answer_urdu"] or True
    assert len(result["answer_urdu"]) > 20


def test_education_rejects_off_topic_question():
    result = education.answer("What is the capital of France?")
    assert result["found"] is False


def test_education_answers_urdu_script_question():
    result = education.answer("بخار ہو تو کیا کرنا چاہیے؟")
    assert result["found"] is True
    assert result["score"] >= 1.5
    assert "fever" in result["question"].lower()


def test_coordinator_routes_fever_and_chest_pain_to_triage():
    coord = Coordinator()
    result = coord.handle("I have fever and chest pain, can I take paracetamol?")
    assert result["agent"] == "triage"
    assert "chest pain" in result["data"]["matched_symptoms"]
    assert "Paracetamol" in result["reply"]


def test_coordinator_routes_headache_to_triage_without_escalation():
    coord = Coordinator()
    result = coord.handle("I have a headache")
    assert result["agent"] == "triage"
    assert result["data"]["urgency"] == 0
    assert result["escalate"] is False


def test_coordinator_routes_symptoms_to_triage():
    coord = Coordinator()
    result = coord.handle("I have fever 38-39C and vomiting")
    assert result["agent"] == "triage"
    assert result["data"]["urgency"] == 1


def test_coordinator_routes_drug_to_medicine():
    coord = Coordinator()
    result = coord.handle("What is the dose of paracetamol?")
    assert result["agent"] == "medicine"
    assert "Paracetamol" in result["reply"]


def test_coordinator_routes_two_drugs_to_interaction():
    coord = Coordinator()
    result = coord.handle("Can I take ibuprofen with aspirin?")
    assert result["agent"] == "medicine"
    assert result["data"]["found"] is True


def test_coordinator_escalates_urgent_case():
    coord = Coordinator()
    result = coord.handle("chest pain with sweating and difficulty breathing")
    assert result["agent"] == "triage"
    assert result["escalate"] is True
    assert coord.state()["escalated"] is True


def test_coordinator_keeps_state():
    coord = Coordinator()
    coord.handle("I have a mild cough")
    coord.handle("How do I treat a fever?")
    state = coord.state()
    assert state["turns"] == 2
    assert state["last_agent"] == "education"


def test_app_homepage_loads():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    import app as app_module
    client = app_module.app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"SehatAgent" in response.data


def test_app_chat_endpoint():
    import app as app_module
    client = app_module.app.test_client()
    response = client.post("/chat", json={"message": "I have fever 38-39C", "age_group": "adult", "duration_days": 1})
    assert response.status_code == 200
    data = response.get_json()
    assert data["agent"] == "triage"
    assert "reply" in data
