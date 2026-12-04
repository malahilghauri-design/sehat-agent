# SehatAgent

A multi-agent AI health assistant for Pakistan. Four agents work together
to give safe first-step health guidance in English and Urdu. SehatAgent is
not a doctor and never gives a diagnosis. It tells the user what to do next:
rest at home, see a doctor soon, or go to emergency now.

Built for the GDG Pakistan Devfest Buildathon, 2026.

## The problem

In rural and low-income areas of Pakistan, reaching a doctor takes time and
money. People search the internet for symptoms and get confusing or wrong
answers. They need safe first-step guidance in their own language, with a
clear answer to one question: how urgent is this, and what should I do now?

## The four agents

1. **Triage Agent** (`agents/triage.py`). Takes symptoms, age group and
   duration. Scores them with a transparent rule set: each symptom has a
   weight, red-flag symptoms force an urgent result, and long duration or
   very young or old age adds points. The result shows the score and the
   reasons, so the decision is fully explainable. Three urgency levels:
   self-care, see a doctor soon, urgent.
2. **Medicine Agent** (`agents/medicine.py`). Looks up medicines in a local
   database of 20 common medicines in Pakistan, with use, dose and warnings.
   Checks interactions between two medicines against a table of 14 known
   interactions. Never prescribes. Unknown medicines and unknown pairs are
   reported as unknown, never guessed.
3. **Health Education Agent** (`agents/education.py`). Answers common health
   questions in simple English and Urdu from a curated knowledge base of 15
   entries, each with a source. Retrieval is keyword scoring with stopword
   removal. If no entry matches well enough, it says so instead of guessing.
4. **Coordinator Agent** (`agents/coordinator.py`). Routes each user message
   to the right agent: medicine names go to the Medicine Agent, two medicines
   go to the interaction check, symptoms go to Triage, everything else goes
   to Education. It keeps conversation state and escalates to a human doctor
   when urgency is urgent, when an interaction is high severity, or when the
   Education Agent finds no answer.

## Measured results

Run with `python3 evaluate.py`. All numbers below are measured, not claimed.

| Agent | Test | Result |
| --- | --- | --- |
| Triage | 12 held-out cases (seed 42) | 12/12 correct, accuracy 1.000 |
| Triage | all 48 labelled cases | 48/48 correct, accuracy 1.000 |
| Medicine | lookup, 20 drugs | 20/20 correct, accuracy 1.000 |
| Medicine | interactions, 14 pairs checked both ways | 28/28 correct, accuracy 1.000 |
| Education | 20 questions (17 in scope, 3 off topic) | 20/20 correct, accuracy 1.000; answered 17/20, coverage 0.850 |
| Coordinator | routing, 12 messages | 12/12 correct, accuracy 1.000 |

Tests: 19/19 pass (`python3 -m pytest tests/ -q`).

A note on honesty: the triage dataset was labelled using the same documented
rules the model implements, so the 1.000 triage accuracy measures that the
implementation reproduces the rules on held-out cases. It is not a clinical
validation. The dataset comes from WHO and Red Cross first-aid guidance, not
from real patients. SehatAgent is a first-step guidance tool, not a medical
device.

## How to run

```bash
pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:5000. Write symptoms, a medicine name, or a health
question. Try the example buttons. Set `PORT` to use a different port.

## How to run the tests and evaluation

```bash
pip install -r requirements-dev.txt
python3 -m pytest tests/ -q
python3 evaluate.py
```

## Docker

```bash
docker build -t sehat-agent .
docker run -p 5000:5000 sehat-agent
```

## Data

- `data/triage_cases.json`: 48 labelled triage cases (symptoms, age group,
  duration, label).
- `data/drugs.json`: 20 medicines with use, dose and warnings.
- `data/interactions.json`: 14 medicine interaction pairs with severity.
- `data/knowledge_base.json`: 15 health education entries in English and
  Urdu, each with keywords and a source.

## Limitations

- The triage model is rule based, not learned from patient data. It cannot
  replace a doctor.
- The drug database covers 20 common medicines only. Always confirm a dose
  with a doctor or pharmacist.
- The knowledge base covers 15 topics. Off-topic questions are refused, not
  answered.
- The app stores no user data. Each conversation is kept in memory only
  while the server runs.
