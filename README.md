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

![Architecture](architecture.svg)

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
   removal. It matches English and Roman Urdu words and Urdu script words
   against the entry keywords, the English question and the Urdu question.
   If no entry matches well enough, it says so instead of guessing.
4. **Coordinator Agent** (`agents/coordinator.py`). Routes each user message
   to the right agent: symptoms go to Triage first, so a symptom such as
   chest pain is never hidden by a medicine name in the same message (any
   medicine information is added after the triage result); two medicines
   go to the interaction check, one medicine goes to the Medicine Agent,
   everything else goes to Education. Plain symptom words such as
   "headache" are mapped to the nearest known symptom. It keeps
   conversation state and escalates to a human doctor when urgency is
   urgent, when an interaction is high severity, or when the Education
   Agent finds no answer.

## Headline comparison

Question: do the full triage rules beat simpler scoring on the same
cases? Measured 12 December 2026 with
`python3 scripts/run_comparison.py`. The 48 cases in
`data/triage_cases.json` are authored labelled test cases, not
patient records. The held-out column is the seed 42 split of 12 cases
used by `evaluate.py`. Full data: `results/comparison.json`.
Figure: `results/comparison.png`.

| Condition | Accuracy, all 48 cases | Accuracy, held-out 12 cases |
| --- | --- | --- |
| B0 majority class | 20/48 = 0.417 | 5/12 = 0.417 |
| B1 score thresholds only | 38/48 = 0.792 | 10/12 = 0.833 |
| P1 shipped rule set | 48/48 = 1.000 | 12/12 = 1.000 |
| P2 shipped rules, no duration or age input | 45/48 = 0.938 | 11/12 = 0.917 |

Honest reading: the special rules add 10 correct cases over score
thresholds alone, and duration plus age inputs add 3. A perfect score
on authored cases shows the rules match their own test set. It does
not show clinical accuracy on real patients. Claims and evidence:
`docs/CLAIMS_LEDGER.md`. Reproduction steps: `REPRODUCIBILITY.md`.

## Measured results

Run with `python3 evaluate.py`. All numbers below are measured, not claimed.

| Agent | Test | Result |
| --- | --- | --- |
| Triage | 12 held-out cases (seed 42) | 12/12 correct, accuracy 1.000 |
| Triage | all 48 labelled cases | 48/48 correct, accuracy 1.000 |
| Medicine | lookup, 20 drugs | 20/20 correct, accuracy 1.000 |
| Medicine | interactions, 14 pairs checked both ways | 28/28 correct, accuracy 1.000 |
| Education | 22 questions (19 in scope, 3 off topic) | 22/22 correct, accuracy 1.000; answered 19/22, coverage 0.864 |
| Coordinator | routing, 14 messages | 14/14 correct, accuracy 1.000 |

Tests: 22/22 pass (`python3 -m pytest tests/ -q`).

![Evaluation](results/evaluation.png)

The figure is made from the measured file by `make_plots.py`
(`python3 make_plots.py` after `python3 evaluate.py`). Full numbers:
[`results/results.json`](results/results.json) and
[`results/results.csv`](results/results.csv).

A note on honesty: the triage dataset was labelled using the same documented
rules the model implements, so the 1.000 triage accuracy measures that the
implementation reproduces the rules on held-out cases. It is not a clinical
validation. The dataset comes from WHO and Red Cross first-aid guidance, not
from real patients. SehatAgent is a first-step guidance tool, not a medical
device.

Fixes measured 9 Dec 2026: Urdu script questions scored 0.0 before the
tokenizer fix and now score 2.71 for the fever question and are answered
correctly (2 Urdu script questions added to the evaluation set). A message
with fever, chest pain and paracetamol routed to Medicine before the routing
fix and now routes to Triage, with the paracetamol information added after
the triage result. "I have a headache" fell through to Education and
escalated before the fix, and now routes to Triage as self-care with no
escalation. The Urdu fix is measured on 2 Urdu script questions only, so
it shows the failure is fixed for those questions, not for Urdu in general.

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
python3 make_plots.py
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

## Sources

- Triage cases and health education entries: WHO and Red Cross first-aid
  guidance. WHO health topics: https://www.who.int/health-topics
- Medicine doses and warnings: general guidance based on standard drug
  leaflets and Pakistan National Formulary style summaries (see the
  `source` field in `data/drugs.json`).
- Medicine interactions: general guidance from standard drug interaction
  references (see the `source` field in `data/interactions.json`).
- Each knowledge base entry names its own source in
  `data/knowledge_base.json`.

## Repository structure

```
sehat-agent/
├── README.md                    # this file
├── ARCHITECTURE.md              # how the agents, data and app fit together
├── architecture.svg             # architecture diagram
├── CONTRIBUTING.md              # how to run, test, and propose a change
├── LICENSE                      # MIT License
├── app.py                       # Flask app (chat page, /chat route)
├── templates/index.html         # chat page
├── agents/
│   ├── triage.py                # Triage Agent (rule scoring)
│   ├── medicine.py              # Medicine Agent (lookup, interactions)
│   ├── education.py             # Health Education Agent (retrieval)
│   └── coordinator.py           # Coordinator Agent (routing, state)
├── data/
│   ├── triage_cases.json        # 48 labelled triage cases
│   ├── drugs.json               # 20 medicines
│   ├── interactions.json        # 14 interaction pairs
│   └── knowledge_base.json      # 15 education entries, English and Urdu
├── evaluate.py                  # measures every agent, writes results/
├── make_plots.py                # makes the README figure from results/
├── results/
│   ├── results.json             # measured evaluation numbers
│   ├── results.csv              # same numbers as a table
│   └── evaluation.png           # accuracy per agent (measured)
├── tests/
│   └── test_sehat_agent.py      # 22 tests for all four agents
├── requirements.txt             # pinned dependencies
├── requirements-dev.txt         # test dependency (pytest)
├── Dockerfile                   # container image for the app
└── .github/workflows/ci.yml     # GitHub Actions: install, test, evaluate
```

## License

MIT. See [LICENSE](LICENSE).
