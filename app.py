"""SehatAgent web app.

A Flask app with one chat page. The user writes a message in English
or Urdu, the Coordinator Agent routes it to the Triage, Medicine or
Education Agent, and the reply is shown with the agent that answered.
No API keys, no external calls, fully offline.
"""

import os

from flask import Flask, jsonify, render_template, request

from agents import education, medicine, triage
from agents.coordinator import Coordinator

app = Flask(__name__)
coordinator = Coordinator()

EXAMPLES = [
    {"label": "I have fever and a sore throat", "text": "I have fever 38-39C and sore throat with fever"},
    {"label": "Chest pain and sweating, need help now", "text": "chest pain with sweating and difficulty breathing"},
    {"label": "Can I take ibuprofen with aspirin?", "text": "Can I take ibuprofen with aspirin?"},
    {"label": "What is the dose of paracetamol?", "text": "What is the dose of paracetamol?"},
    {"label": "How do I protect myself from dengue?", "text": "How do I protect myself from dengue?"},
    {"label": "My child has diarrhoea", "text": "My child has diarrhoea, what should I do?"},
]


@app.route("/")
def index():
    return render_template(
        "index.html",
        examples=EXAMPLES,
        symptoms=triage.list_symptoms(),
        drugs=medicine.list_drug_names(),
        topics=education.list_topics(),
    )


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True, silent=True) or {}
    message = (data.get("message") or "").strip()
    age_group = data.get("age_group", "adult")
    try:
        duration_days = int(data.get("duration_days", 0))
    except (TypeError, ValueError):
        duration_days = 0
    if not message:
        return jsonify({"error": "Please write a message first."}), 400
    result = coordinator.handle(message, age_group, duration_days)
    result["state"] = coordinator.state()
    return jsonify(result)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "agents": ["triage", "medicine", "education", "coordinator"]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
