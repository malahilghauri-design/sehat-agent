"""Coordinator Agent: routes a user message to the right agent.

Routing rules, in order:
1. Symptoms go to the Triage Agent first, because a symptom such as
   chest pain is safety critical and must not be hidden by a drug
   mention in the same message. Medicine information is appended
   after the triage result when a drug is also named.
2. Two medicine names go to the interaction check.
3. One medicine name goes to the Medicine Agent.
4. Anything else goes to the Education Agent.
5. If urgency is urgent, or the education agent finds nothing, the
   coordinator escalates to a human doctor.

The coordinator keeps the conversation state: the last urgency, the
last agent used, and whether escalation happened.
"""

import re

from . import education, medicine, triage


def _find_drugs(message):
    found = []
    lower = message.lower()
    for name in medicine.list_drug_names():
        base = name.split(" (")[0].lower()
        if base in lower:
            found.append(name)
    return found


def _find_symptoms(message):
    found = []
    lower = message.lower()
    for symptom in triage.list_symptoms():
        if symptom.lower() in lower:
            found.append(symptom)
    for word, symptom in triage.SYMPTOM_SYNONYMS.items():
        if word in lower and symptom not in found:
            found.append(symptom)
    return found


class Coordinator:
    def __init__(self):
        self.history = []
        self.last_urgency = None
        self.last_agent = None
        self.escalated = False

    def handle(self, message, age_group="adult", duration_days=0):
        """Route one user message and return a structured reply."""
        message = message.strip()
        if not message:
            return {"agent": "coordinator",
                    "reply": "Please write your symptoms, a medicine name, or a health question.",
                    "reply_urdu": "براہ کرم اپنی علامات، دوا کا نام یا صحت کا سوال لکھیں۔",
                    "escalate": False}

        drugs = _find_drugs(message)
        symptoms = _find_symptoms(message)
        self.escalated = False

        if symptoms:
            result = triage.triage(symptoms, age_group, duration_days)
            self.last_agent = "triage"
            self.last_urgency = result["urgency"]
            if result["urgency"] == 2:
                self.escalated = True
            reply = self._format_triage(result)
            if len(drugs) >= 2:
                interaction = medicine.check_interaction(drugs[0], drugs[1])
                if interaction["found"] and interaction["severity"] == "high":
                    self.escalated = True
                reply += "\n\n" + self._format_interaction(interaction)
            elif len(drugs) == 1:
                reply += "\n\n" + self._format_drug(medicine.lookup(drugs[0]))
            self._record(message, "triage", reply)
            return {"agent": "triage", "data": result, "reply": reply,
                    "escalate": self.escalated}

        if len(drugs) >= 2:
            result = medicine.check_interaction(drugs[0], drugs[1])
            self.last_agent = "medicine"
            if result["found"] and result["severity"] == "high":
                self.escalated = True
            reply = self._format_interaction(result)
            self._record(message, "medicine", reply)
            return {"agent": "medicine", "data": result, "reply": reply,
                    "escalate": self.escalated}

        if len(drugs) == 1:
            drug = medicine.lookup(drugs[0])
            self.last_agent = "medicine"
            reply = self._format_drug(drug)
            self._record(message, "medicine", reply)
            return {"agent": "medicine", "data": drug, "reply": reply,
                    "escalate": False}

        result = education.answer(message)
        self.last_agent = "education"
        if not result["found"]:
            self.escalated = True
        reply = result["answer"]
        if result["found"]:
            reply += "\nSource: " + result["source"]
        self._record(message, "education", reply)
        return {"agent": "education", "data": result, "reply": reply,
                "escalate": self.escalated}

    def _format_drug(self, drug):
        if drug is None:
            return "That medicine is not in my database yet. Ask a pharmacist."
        lines = [drug["name"] + " (" + drug["urdu_name"] + ")",
                 "Use: " + drug["use"],
                 "Dose: " + drug["dose"],
                 "Warnings:"]
        for warning in drug["warnings"]:
            lines.append("- " + warning)
        lines.append("This is information only, not a prescription.")
        return "\n".join(lines)

    def _format_interaction(self, result):
        if not result["found"]:
            return result["note"]
        return ("Interaction found (" + result["severity"] + "): "
                + result["note"]
                + " Ask a pharmacist before taking them together.")

    def _format_triage(self, result):
        lines = ["Urgency: " + result["label"] + " (score " + str(result["score"]) + ")",
                 result["advice"]]
        if result["reasons"]:
            lines.append("Why: " + "; ".join(result["reasons"]))
        if result["urgency"] == 2:
            lines.append("This needs a human doctor now. Please go to emergency.")
        return "\n".join(lines)

    def _record(self, message, agent, reply):
        self.history.append({"message": message, "agent": agent, "reply": reply})

    def state(self):
        return {"turns": len(self.history),
                "last_agent": self.last_agent,
                "last_urgency": self.last_urgency,
                "escalated": self.escalated}
